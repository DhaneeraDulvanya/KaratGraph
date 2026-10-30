
from fastapi import APIRouter, Depends

from app.database.connection import database
from app.routes.dependencies import (
    get_current_user,
    require_admin,
)

users_collection = database["users"]
tournaments_collection = database["tournaments"]
matches_collection = database["matches"]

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
        "statistics": {
            "total_tournaments": tournaments_collection.count_documents({}),
            "registered_players": users_collection.count_documents(
                {"role": "player"}
            ),
            "total_matches": matches_collection.count_documents({}),
            "scheduled_matches": matches_collection.count_documents(
                {"schedule_slot": {"$exists": True}}
            ),
        },
    }
