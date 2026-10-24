
from datetime import date
from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.database.connection import database
from app.models.tournament import (
    TournamentCreate,
    TournamentUpdate,
)
from app.routes.dependencies import require_admin

router = APIRouter(
    prefix="/api/tournaments",
    tags=["Tournaments"],
)

tournaments_collection = database["tournaments"]


def serialize_tournament(tournament: dict) -> dict:
    """Convert MongoDB values into JSON-friendly values."""
    tournament["id"] = str(tournament.pop("_id"))
    return tournament


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
)
def create_tournament(
    tournament: TournamentCreate,
    admin: dict = Depends(require_admin),
):
    if tournament.end_date < tournament.start_date:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date",
        )

    tournament_data = tournament.model_dump(mode="json")
    tournament_data["created_by"] = admin["id"]
    tournament_data["status"] = "upcoming"

    result = tournaments_collection.insert_one(
        tournament_data
    )

    saved_tournament = tournaments_collection.find_one(
        {"_id": result.inserted_id}
    )

    return serialize_tournament(saved_tournament)


@router.get("")
def list_tournaments():
    tournaments = tournaments_collection.find().sort(
        "start_date", 1
    )

    return [
        serialize_tournament(item)
        for item in tournaments
    ]


@router.get("/{tournament_id}")
def get_tournament(tournament_id: str):
    if not ObjectId.is_valid(tournament_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid tournament ID",
        )

    tournament = tournaments_collection.find_one(
        {"_id": ObjectId(tournament_id)}
    )

    if not tournament:
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    return serialize_tournament(tournament)


@router.put("/{tournament_id}")
def update_tournament(
    tournament_id: str,
    updates: TournamentUpdate,
    admin: dict = Depends(require_admin),
):
    if not ObjectId.is_valid(tournament_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid tournament ID",
        )

    existing = tournaments_collection.find_one(
        {"_id": ObjectId(tournament_id)}
    )

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    update_data = updates.model_dump(
        mode="json",
        exclude_unset=True,
        exclude_none=True,
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided",
        )

    final_start = update_data.get(
        "start_date", existing["start_date"]
    )
    final_end = update_data.get(
        "end_date", existing["end_date"]
    )

    if final_end < final_start:
        raise HTTPException(
            status_code=400,
            detail="End date cannot be before start date",
        )

    tournaments_collection.update_one(
        {"_id": ObjectId(tournament_id)},
        {"$set": update_data},
    )

    updated = tournaments_collection.find_one(
        {"_id": ObjectId(tournament_id)}
    )

    return serialize_tournament(updated)


@router.delete("/{tournament_id}")
def delete_tournament(
    tournament_id: str,
    admin: dict = Depends(require_admin),
):
    if not ObjectId.is_valid(tournament_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid tournament ID",
        )

    result = tournaments_collection.delete_one(
        {"_id": ObjectId(tournament_id)}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    return {
        "message": "Tournament deleted successfully",
        "tournament_id": tournament_id,
    }
