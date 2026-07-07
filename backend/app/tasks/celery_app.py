from celery import Celery
from celery.schedules import crontab

from app.core.config import settings

celery_app = Celery(
    "prettypet",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=["app.tasks.email_tasks", "app.tasks.project_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
)

celery_app.conf.beat_schedule = {
    "project-lifecycle-hourly": {
        "task": "app.tasks.project_tasks.process_project_lifecycle",
        "schedule": crontab(minute=0),  # every hour
    },
}
