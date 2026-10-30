
from bson import ObjectId
from fastapi import APIRouter, Depends

from app.database.connection import database
from app.routes.dependencies import require_admin

router = APIRouter(
    prefix="/api/players",
    tags=["Players"],
)

users_collection = database["users"]


@router.get("")
def list_players(admin: dict = Depends(require_admin)):
    players = users_collection.find(
        {"role": "player"},
        {"name": 1, "email": 1},
    ).sort("name", 1)

    return [
        {
            "id": str(player["_id"]),
            "name": player.get("name", ""),
            "email": player.get("email", ""),
        }
        for player in players
    ]
