from dishka.integrations.fastapi import DishkaRoute
from fastapi import APIRouter

from backend_fastapi.adapters.http.v1.routing import router as http_router


router = APIRouter(route_class=DishkaRoute)

router.include_router(http_router)
