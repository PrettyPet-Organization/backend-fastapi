from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter

from backend_fastapi.adapters.http.v1.user.auth.handlers.login import (
    router as user_login_router,
)
from backend_fastapi.adapters.http.v1.user.auth.handlers.register import (
    router as user_register_router,
)


router = APIRouter(route_class=DishkaRoute)

router.include_router(user_login_router, prefix="/login")
router.include_router(user_register_router, prefix="/register")
