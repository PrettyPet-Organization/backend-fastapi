from datetime import UTC, datetime, timedelta

import pytest


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def register(client, email, password="password123", **extra):
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": password, **extra},
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["access_token"]


@pytest.mark.asyncio
async def test_register_gives_bonus_and_profile(client):
    token = await register(client, "user1@example.com")
    me = await client.get("/api/v1/users/me", headers=auth_header(token))
    assert me.status_code == 200
    data = me.json()
    assert data["balance_stars"] == 3
    assert data["username"]
    assert any(a["code"] == "welcome" for a in data["awards"])

    completion = await client.get(
        "/api/v1/users/me/completion", headers=auth_header(token)
    )
    assert completion.status_code == 200
    body = completion.json()
    assert body["needs_attention"] is True
    assert body["message"]


@pytest.mark.asyncio
async def test_duplicate_email_rejected(client):
    await register(client, "dup@example.com")
    resp = await client.post(
        "/api/v1/auth/register",
        json={"email": "dup@example.com", "password": "password123"},
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_project_creation_and_application_flow(client):
    author = await register(client, "author@example.com")
    start = (datetime.now(UTC) + timedelta(days=5)).isoformat()

    create = await client.post(
        "/api/v1/projects",
        headers=auth_header(author),
        json={
            "title": "Тестовый проект",
            "description": "Описание",
            "project_type": "basic",
            "dev_format": "with_ai",
            "participants_min": 2,
            "participants_max": 5,
            "start_date": start,
            "role_slots": [{"role_name": "Backend", "needed_count": 2}],
        },
    )
    assert create.status_code == 201, create.text
    project = create.json()
    project_id = project["id"]
    assert project["status"] == "recruiting"

    # Creating a project costs 2 stars (3 - 2 = 1).
    me = (await client.get("/api/v1/users/me", headers=auth_header(author))).json()
    assert me["balance_stars"] == 1

    listing = await client.get("/api/v1/projects")
    assert listing.status_code == 200
    assert listing.json()["total"] >= 1

    # Applicant applies.
    applicant = await register(client, "applicant@example.com")
    apply = await client.post(
        f"/api/v1/projects/{project_id}/apply",
        headers=auth_header(applicant),
        json={"role_name": "Backend", "cover_letter": "Хочу участвовать"},
    )
    assert apply.status_code == 200, apply.text
    application = apply.json()
    assert application["status"] == "pending"
    assert application["conversation_id"]

    # Applicant charged 1 star (3 - 1 = 2).
    me_app = (
        await client.get("/api/v1/users/me", headers=auth_header(applicant))
    ).json()
    assert me_app["balance_stars"] == 2

    # Author sees the application and accepts it.
    apps = await client.get(
        f"/api/v1/projects/{project_id}/applications",
        headers=auth_header(author),
    )
    assert apps.status_code == 200
    app_id = apps.json()[0]["id"]

    accept = await client.post(
        f"/api/v1/applications/{app_id}/accept", headers=auth_header(author)
    )
    assert accept.status_code == 200
    assert accept.json()["status"] == "accepted"

    detail = (await client.get(f"/api/v1/projects/{project_id}")).json()
    assert detail["participants_count"] == 2

    # Chat works.
    conv_id = application["conversation_id"]
    msg = await client.post(
        f"/api/v1/conversations/{conv_id}/messages",
        headers=auth_header(applicant),
        json={"body": "Привет!"},
    )
    assert msg.status_code == 200, msg.text
    conv = await client.get(
        f"/api/v1/conversations/{conv_id}", headers=auth_header(author)
    )
    assert conv.status_code == 200
    assert any(m["body"] == "Привет!" for m in conv.json()["messages"])


@pytest.mark.asyncio
async def test_insufficient_stars_blocks_creation(client):
    token = await register(client, "poor@example.com")
    start = (datetime.now(UTC) + timedelta(days=3)).isoformat()
    # First creation costs 2 (balance 1 left); second should fail with 402.
    base = {
        "title": "Проект",
        "project_type": "basic",
        "dev_format": "without_ai",
        "participants_min": 2,
        "participants_max": 4,
        "start_date": start,
        "role_slots": [{"role_name": "Frontend", "needed_count": 1}],
    }
    first = await client.post(
        "/api/v1/projects", headers=auth_header(token), json=base
    )
    assert first.status_code == 201
    second = await client.post(
        "/api/v1/projects", headers=auth_header(token), json=base
    )
    assert second.status_code == 402


@pytest.mark.asyncio
async def test_billing_purchase(client):
    token = await register(client, "buyer@example.com")
    resp = await client.post(
        "/api/v1/billing/purchase", headers=auth_header(token), json={"amount": 5}
    )
    assert resp.status_code == 200
    assert resp.json()["balance_stars"] == 8


@pytest.mark.asyncio
async def test_start_date_validation(client):
    token = await register(client, "dates@example.com")
    too_far = (datetime.now(UTC) + timedelta(days=40)).isoformat()
    resp = await client.post(
        "/api/v1/projects",
        headers=auth_header(token),
        json={
            "title": "Поздний проект",
            "project_type": "basic",
            "dev_format": "with_ai",
            "participants_min": 2,
            "participants_max": 3,
            "start_date": too_far,
            "role_slots": [],
        },
    )
    assert resp.status_code == 400
