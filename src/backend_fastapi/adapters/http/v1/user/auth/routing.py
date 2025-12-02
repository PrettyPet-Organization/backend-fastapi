from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter

from backend_fastapi.adapters.http.v1.user.auth.handlers.routing import (
    router as user_auth_router,
)


router = APIRouter(route_class=DishkaRoute)

router.include_router(user_auth_router, prefix="/auth", tags=["auth"])
