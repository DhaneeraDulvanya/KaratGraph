
from datetime import datetime, timezone

import networkx as nx
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException

from app.database.connection import database
from app.routes.dependencies import get_current_user, require_admin


router = APIRouter(
    prefix="/api/tournaments",
    tags=["Automatic Scheduling"],
)

tournaments_collection = database["tournaments"]
matches_collection = database["matches"]


def parse_tournament_id(value: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid tournament ID",
        )


def load_tournament_matches(tournament_oid: ObjectId):
    return list(
        matches_collection.find(
            {"tournament_id": tournament_oid}
        ).sort("match_number", 1)
    )


def build_conflict_graph(matches: list[dict]) -> nx.Graph:
    graph = nx.Graph()

    # One vertex per event.
    for match in matches:
        match_id = str(match["_id"])

        graph.add_node(
            match_id,
            match_number=match["match_number"],
            discipline=match["discipline"],
            gender=match.get("gender", "Unknown"),
            event_format=match.get("event_format", "Individual"),
            category=match.get("category", ""),
            competitor_ids=[
                str(player_id)
                for player_id in match.get("competitor_ids", [])
            ],
            duration_minutes=match.get("duration_minutes"),
            status=match.get("status", "scheduled"),
        )

    # An edge connects events sharing at least one competitor.
    for first_id, second_id in __import__(
        "itertools"
    ).combinations(graph.nodes, 2):
        first_players = set(
            graph.nodes[first_id]["competitor_ids"]
        )
        second_players = set(
            graph.nodes[second_id]["competitor_ids"]
        )

        shared_players = first_players & second_players

        if shared_players:
            graph.add_edge(
                first_id,
                second_id,
                shared_competitor_ids=sorted(shared_players),
            )

    return graph


def serialize_schedule(match: dict) -> dict:
    match["id"] = str(match.pop("_id"))
    match["tournament_id"] = str(match["tournament_id"])
    return match


@router.post("/{tournament_id}/generate-schedule")
def generate_schedule(
    tournament_id: str,
    admin: dict = Depends(require_admin),
):
    tournament_oid = parse_tournament_id(tournament_id)

    tournament = tournaments_collection.find_one(
        {"_id": tournament_oid}
    )

    if not tournament:
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    matches = load_tournament_matches(tournament_oid)

    if not matches:
        raise HTTPException(
            status_code=400,
            detail="Add matches to this tournament before scheduling",
        )

    graph = build_conflict_graph(matches)

    # Greedy graph colouring: larger-degree vertices first.
    colours = nx.coloring.greedy_color(
        graph,
        strategy="largest_first",
    )

    # Convert zero-based colours to human-friendly slot numbers.
    schedule_slots = {
        match_id: colour + 1
        for match_id, colour in colours.items()
    }

    generated_at = datetime.now(timezone.utc).isoformat()

    # Save the proposed slot assignment to each match.
    for match in matches:
        match_id = str(match["_id"])

        matches_collection.update_one(
            {"_id": match["_id"]},
            {
                "$set": {
                    "schedule_slot": schedule_slots[match_id],
                    "schedule_generated_at": generated_at,
                }
            },
        )

    scheduled_events = []

    for match in matches:
        match_id = str(match["_id"])
        scheduled_events.append({
            "match_id": match_id,
            "match_number": match["match_number"],
            "discipline": match["discipline"],
            "gender": match.get("gender", "Unknown"),
            "event_format": match.get("event_format", "Individual"),
            "category": match.get("category", ""),
            "schedule_slot": schedule_slots[match_id],
            "duration_minutes": match.get("duration_minutes"),
            "competitor_ids": [
                str(player_id)
                for player_id in match.get("competitor_ids", [])
            ],
        })

    # Verify that no edge connects two events in the same slot.
    conflicts_found = [
        {
            "match_id_1": first_id,
            "match_id_2": second_id,
        }
        for first_id, second_id in graph.edges
        if schedule_slots[first_id] == schedule_slots[second_id]
    ]

    return {
        "message": "Schedule generated successfully",
        "tournament": {
            "id": str(tournament["_id"]),
            "name": tournament["name"],
        },
        "algorithm": "greedy_largest_first",
        "generated_at": generated_at,
        "statistics": {
            "total_events": graph.number_of_nodes(),
            "total_conflicts": graph.number_of_edges(),
            "total_time_slots": (
                max(schedule_slots.values(), default=0)
            ),
            "conflicts_found": len(conflicts_found),
        },
        "scheduled_events": sorted(
            scheduled_events,
            key=lambda event: (
                event["schedule_slot"],
                event["match_number"],
            ),
        ),
        "validation": {
            "valid": len(conflicts_found) == 0,
            "conflicts": conflicts_found,
        },
    }


@router.get("/{tournament_id}/schedule")
def get_schedule(
    tournament_id: str,
    current_user: dict = Depends(get_current_user),
):
    tournament_oid = parse_tournament_id(tournament_id)

    tournament = tournaments_collection.find_one(
        {"_id": tournament_oid}
    )

    if not tournament:
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    matches = load_tournament_matches(tournament_oid)

    scheduled_matches = [
        match for match in matches
        if match.get("schedule_slot") is not None
    ]

    scheduled_matches.sort(
        key=lambda match: (
            match["schedule_slot"],
            match["match_number"],
        )
    )

    return {
        "tournament": {
            "id": str(tournament["_id"]),
            "name": tournament["name"],
        },
        "total_scheduled_events": len(scheduled_matches),
        "events": [
            serialize_schedule(match)
            for match in scheduled_matches
        ],
    }
