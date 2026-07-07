from fastapi import APIRouter

from app.api.v1 import (
    admin,
    applications,
    auth,
    awards,
    chat,
    monetization,
    news,
    notifications,
    projects,
    users,
)

api_router = APIRouter(prefix="/api/v1")

api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(projects.router)
api_router.include_router(applications.router)
api_router.include_router(chat.router)
api_router.include_router(awards.router)
api_router.include_router(news.router)
api_router.include_router(notifications.router)
api_router.include_router(monetization.router)
api_router.include_router(admin.router)
