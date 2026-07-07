import asyncio

from app.services.email import send_email
from app.tasks.celery_app import celery_app


@celery_app.task(name="app.tasks.email_tasks.send_email_task")
def send_email_task(to: str, subject: str, body: str) -> None:
    asyncio.run(send_email(to=to, subject=subject, body=body))
