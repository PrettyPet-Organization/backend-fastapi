from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter

from backend_fastapi.adapters.http.v1.user.routing import router as user_router


router = APIRouter(route_class=DishkaRoute)

router.include_router(user_router, prefix="/v1")
