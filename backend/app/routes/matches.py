
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException, status

from app.database.connection import database
from app.models.match import MatchCreate, MatchUpdate
from app.routes.dependencies import get_current_user, require_admin


router = APIRouter(
    prefix="/api/matches",
    tags=["Matches"],
)

matches_collection = database["matches"]
tournaments_collection = database["tournaments"]
users_collection = database["users"]


# --------------------------------------------------
# Helper Functions
# --------------------------------------------------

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

    if match.get("created_by") is not None:
        match["created_by"] = str(match["created_by"])

    return match


def validate_tournament(tournament_id: str) -> ObjectId:
    tournament_oid = to_object_id(tournament_id, "tournament ID")

    if not tournaments_collection.find_one({"_id": tournament_oid}):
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
            competitor_id,
            "competitor ID",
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


def validate_event_rules(
    discipline: str,
    gender: str,
    event_format: str,
    competitor_ids: list[str],
    duration_minutes: int | None,
):
    if gender not in {"Male", "Female"}:
        raise HTTPException(
            status_code=400,
            detail="Gender must be Male or Female",
        )

    if len(competitor_ids) != len(set(competitor_ids)):
        raise HTTPException(
            status_code=400,
            detail="Duplicate competitors are not allowed",
        )

    if discipline == "Kumite":
        if event_format != "Individual":
            raise HTTPException(
                status_code=400,
                detail="Kumite must use Individual format",
            )

        if len(competitor_ids) != 2:
            raise HTTPException(
                status_code=400,
                detail="Kumite requires exactly 2 competitors",
            )

        if duration_minutes is None:
            raise HTTPException(
                status_code=400,
                detail="Kumite requires a duration",
            )

    elif discipline == "Kata":
        if event_format not in {"Individual", "Team"}:
            raise HTTPException(
                status_code=400,
                detail="Invalid Kata event format",
            )

        expected_count = 1 if event_format == "Individual" else 4

        if len(competitor_ids) != expected_count:
            raise HTTPException(
                status_code=400,
                detail=(
                    f"{event_format} Kata requires exactly "
                    f"{expected_count} player(s)"
                ),
            )

        if duration_minutes is not None:
            raise HTTPException(
                status_code=400,
                detail="Kata must not have a match duration",
            )

    else:
        raise HTTPException(
            status_code=400,
            detail="Invalid discipline",
        )


# --------------------------------------------------
# Create Match
# POST /api/matches
# --------------------------------------------------

@router.post("", status_code=status.HTTP_201_CREATED)
def create_match(
    match: MatchCreate,
    admin: dict = Depends(require_admin),
):
    tournament_oid = validate_tournament(match.tournament_id)

    validate_event_rules(
        match.discipline,
        match.gender,
        match.event_format,
        match.competitor_ids,
        match.duration_minutes,
    )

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


# --------------------------------------------------
# List Matches
# GET /api/matches
# Optional query: ?tournament_id=...
# --------------------------------------------------

@router.get("")
def list_matches(
    tournament_id: str | None = None,
    current_user: dict = Depends(get_current_user),
):
    query = {}

    if tournament_id:
        query["tournament_id"] = to_object_id(
            tournament_id,
            "tournament ID",
        )

    matches = matches_collection.find(query).sort(
        [
            ("tournament_id", 1),
            ("match_number", 1),
        ]
    )

    return [serialize_match(match) for match in matches]


# --------------------------------------------------
# Get One Match
# GET /api/matches/{match_id}
# --------------------------------------------------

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


# --------------------------------------------------
# Update Match
# PUT /api/matches/{match_id}
# --------------------------------------------------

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

    # Keep explicitly supplied None values so a duration can be
    # cleared when changing a Kumite event to Kata.
    update_data = updates.model_dump(
        mode="json",
        exclude_unset=True,
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided",
        )

    # Validate the final combined event, not only changed fields.
    final_discipline = update_data.get(
        "discipline",
        existing["discipline"],
    )

    final_gender = update_data.get(
        "gender",
        existing["gender"],
    )

    final_format = update_data.get(
        "event_format",
        existing.get("event_format", "Individual"),
    )

    final_competitors = update_data.get(
        "competitor_ids",
        existing["competitor_ids"],
    )

    final_duration = update_data.get(
        "duration_minutes",
        existing.get("duration_minutes"),
    )

    validate_event_rules(
        final_discipline,
        final_gender,
        final_format,
        final_competitors,
        final_duration,
    )

    validate_competitors(final_competitors)

    final_number = update_data.get(
        "match_number",
        existing["match_number"],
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

    # A changed event invalidates its previously generated slot.
    scheduling_fields = {
        "discipline",
        "gender",
        "event_format",
        "competitor_ids",
    }

    if scheduling_fields.intersection(update_data):
        update_data["schedule_slot"] = None
        update_data["schedule_generated_at"] = None

    matches_collection.update_one(
        {"_id": match_oid},
        {"$set": update_data},
    )

    updated = matches_collection.find_one({"_id": match_oid})

    return serialize_match(updated)


# --------------------------------------------------
# Delete Match
# DELETE /api/matches/{match_id}
# --------------------------------------------------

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
