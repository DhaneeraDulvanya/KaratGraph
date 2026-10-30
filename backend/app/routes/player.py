
from fastapi import APIRouter, Depends, HTTPException
from app.database.connection import database
from app.routes.dependencies import get_current_user
from bson import ObjectId

router = APIRouter(prefix="/api/player", tags=["Player"])

matches_collection = database["matches"]


def get_player_id(current_user: dict) -> str:
    """Get the authenticated user's MongoDB ID."""
    user_id = current_user.get("_id") or current_user.get("id")

    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Unable to identify the authenticated user."
        )

    return str(user_id)


def serialize_match(match: dict) -> dict:
    """Convert a MongoDB match document into a JSON-safe response."""
    return {
        "id": str(match["_id"]),
        "tournament_id": match.get("tournament_id"),
        "match_number": match.get("match_number"),
        "discipline": match.get("discipline"),
        "gender": match.get("gender"),
        "event_format": match.get("event_format", "Individual"),
        "category": match.get("category"),
        "competitor_ids": match.get("competitor_ids", []),
        "duration_minutes": match.get("duration_minutes"),
        "status": match.get("status", "scheduled"),
        "schedule_slot": match.get("schedule_slot"),
    }


def ensure_player(current_user: dict):
    if current_user.get("role") != "player":
        raise HTTPException(
            status_code=403,
            detail="This endpoint is available only to players."
        )


@router.get("/my-matches")
def get_my_matches(current_user: dict = Depends(get_current_user)):
    """Return only matches involving the authenticated player."""
    ensure_player(current_user)
    player_id = get_player_id(current_user)

    matches = matches_collection.find(
        {"competitor_ids": player_id}
    ).sort(
        [("tournament_id", 1), ("match_number", 1)]
    )

    return [serialize_match(match) for match in matches]


@router.get("/tournaments/{tournament_id}/my-schedule")
def get_my_tournament_schedule(
    tournament_id: str,
    current_user: dict = Depends(get_current_user),
):
    """Return only the authenticated player's matches in one tournament."""
    ensure_player(current_user)
    player_id = get_player_id(current_user)

    if not ObjectId.is_valid(tournament_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid tournament ID."
        )

    matches = list(
        matches_collection.find(
            {
                "tournament_id": tournament_id,
                "competitor_ids": player_id,
            }
        ).sort("match_number", 1)
    )

    tournament = database["tournaments"].find_one(
        {"_id": ObjectId(tournament_id)}
    )

    return {
        "tournament": {
            "id": tournament_id,
            "name": tournament.get("name", "Tournament") if tournament else "Tournament",
        },
        "total_events": len(matches),
        "events": [serialize_match(match) for match in matches],
    }
