import asyncio
import logging

from app.services.email import send_email

logger = logging.getLogger("prettypet.mailer")


def queue_email(to: str, subject: str, body: str) -> None:
    """Enqueue an email via Celery; fall back to a local async send.

    This keeps request handlers decoupled from broker availability during
    local development.
    """
    try:
        from app.tasks.email_tasks import send_email_task

        send_email_task.delay(to, subject, body)
        return
    except Exception as exc:  # noqa: BLE001
        logger.info("Celery unavailable (%s); sending email inline", exc)

    try:
        loop = asyncio.get_running_loop()
        loop.create_task(send_email(to=to, subject=subject, body=body))
    except RuntimeError:
        asyncio.run(send_email(to=to, subject=subject, body=body))
