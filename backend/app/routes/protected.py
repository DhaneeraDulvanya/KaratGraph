
from fastapi import APIRouter, Depends

from app.routes.dependencies import (
    get_current_user,
    require_admin,
)

router = APIRouter(
    prefix="/api",
    tags=["Protected Routes"],
)


@router.get("/me")
def get_my_profile(
    current_user: dict = Depends(get_current_user),
):
    return {
        "message": "Authenticated successfully",
        "user": current_user,
    }


@router.get("/admin/dashboard")
def admin_dashboard(
    current_user: dict = Depends(require_admin),
):
    return {
        "message": "Welcome to the admin dashboard",
        "admin": current_user,
    }
