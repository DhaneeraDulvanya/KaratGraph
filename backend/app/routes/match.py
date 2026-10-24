
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, status

from app.database.connection import database
from app.models.match import MatchCreate, MatchUpdate
from app.routes.dependencies import require_admin, get_current_user

router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"],
)

matches_collection = database["matches"]
tournaments_collection = database["tournaments"]
users_collection = database["users"]


def to_object_id(value: str, field_name: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid {field_name}",
        )


def serialize_match(match: dict) -> dict:
    match["id"] = str(match.pop("_id"))
    match["tournament_id"] = str(match["tournament_id"])
    return match


def validate_tournament(tournament_id: str) -> ObjectId:
    tournament_oid = to_object_id(
        tournament_id, "tournament ID"
    )

    if not tournaments_collection.find_one(
        {"_id": tournament_oid}
    ):
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    return tournament_oid


def validate_competitors(competitor_ids: list[str]) -> list[str]:
    if len(competitor_ids) != len(set(competitor_ids)):
        raise HTTPException(
            status_code=400,
            detail="A competitor cannot appear twice in one match",
        )

    for competitor_id in competitor_ids:
        competitor_oid = to_object_id(
            competitor_id, "competitor ID"
        )
        competitor = users_collection.find_one(
            {"_id": competitor_oid}
        )

        if not competitor or competitor.get("role") != "player":
            raise HTTPException(
                status_code=404,
                detail=f"Player not found: {competitor_id}",
            )

    return competitor_ids


@router.post("", status_code=status.HTTP_201_CREATED)
def create_match(
    match: MatchCreate,
    admin: dict = Depends(require_admin),
):
    tournament_oid = validate_tournament(match.tournament_id)
    validate_competitors(match.competitor_ids)

    existing_match = matches_collection.find_one({
        "tournament_id": tournament_oid,
        "match_number": match.match_number,
    })

    if existing_match:
        raise HTTPException(
            status_code=409,
            detail="Match number already exists in this tournament",
        )

    match_data = match.model_dump(
        mode="json",
        exclude={"tournament_id"},
    )
    match_data["tournament_id"] = tournament_oid
    match_data["created_by"] = admin["id"]

    result = matches_collection.insert_one(match_data)
    saved_match = matches_collection.find_one(
        {"_id": result.inserted_id}
    )

    return serialize_match(saved_match)


@router.get("")
def list_matches(
    tournament_id: str | None = None,
    current_user: dict = Depends(get_current_user),
):
    query = {}

    if tournament_id:
        query["tournament_id"] = to_object_id(
            tournament_id, "tournament ID"
        )

    matches = matches_collection.find(query).sort(
        [("tournament_id", 1), ("match_number", 1)]
    )

    return [serialize_match(match) for match in matches]


@router.get("/{match_id}")
def get_match(
    match_id: str,
    current_user: dict = Depends(get_current_user),
):
    match_oid = to_object_id(match_id, "match ID")
    match = matches_collection.find_one({"_id": match_oid})

    if not match:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    return serialize_match(match)


@router.put("/{match_id}")
def update_match(
    match_id: str,
    updates: MatchUpdate,
    admin: dict = Depends(require_admin),
):
    match_oid = to_object_id(match_id, "match ID")
    existing = matches_collection.find_one({"_id": match_oid})

    if not existing:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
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

    final_competitors = update_data.get(
        "competitor_ids", existing["competitor_ids"]
    )
    validate_competitors(final_competitors)

    final_number = update_data.get(
        "match_number", existing["match_number"]
    )

    duplicate = matches_collection.find_one({
        "_id": {"$ne": match_oid},
        "tournament_id": existing["tournament_id"],
        "match_number": final_number,
    })

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Match number already exists in this tournament",
        )

    matches_collection.update_one(
        {"_id": match_oid},
        {"$set": update_data},
    )

    updated = matches_collection.find_one({"_id": match_oid})
    return serialize_match(updated)


@router.delete("/{match_id}")
def delete_match(
    match_id: str,
    admin: dict = Depends(require_admin),
):
    match_oid = to_object_id(match_id, "match ID")

    result = matches_collection.delete_one(
        {"_id": match_oid}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Match not found",
        )

    return {
        "message": "Match deleted successfully",
        "match_id": match_id,
    }
