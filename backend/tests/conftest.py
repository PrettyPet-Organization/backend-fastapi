import asyncio

import pytest
import pytest_asyncio
from app.core.database import get_db
from app.main import app
from app.models import Base
from app.models.enums import PlatformRoleName
from app.models.user import PlatformRole, Skill
from app.services.awards import ensure_award_catalog
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture
async def db_session():
    engine = create_async_engine(
        "sqlite+aiosqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_maker = async_sessionmaker(
        bind=engine, class_=AsyncSession, expire_on_commit=False
    )

    async with session_maker() as session:
        for role in PlatformRoleName:
            session.add(PlatformRole(name=role))
        session.add_all([Skill(name="Python"), Skill(name="Vue")])
        await ensure_award_catalog(session)
        await session.commit()

    yield session_maker

    await engine.dispose()


@pytest_asyncio.fixture
async def client(db_session, monkeypatch):
    session_maker = db_session

    async def override_get_db():
        async with session_maker() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db

    # Avoid external services (Celery/Redis/SMTP) during tests.
    monkeypatch.setattr("app.services.mailer.queue_email", lambda *a, **k: None)
    monkeypatch.setattr("app.api.v1.auth.queue_email", lambda *a, **k: None)
    monkeypatch.setattr(
        "app.services.application_service.queue_email", lambda *a, **k: None
    )
    monkeypatch.setattr(
        "app.services.project_service.queue_email", lambda *a, **k: None
    )

    async def _noop_publish(*args, **kwargs):
        return None

    monkeypatch.setattr("app.api.v1.chat.chat_manager.publish", _noop_publish)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()
