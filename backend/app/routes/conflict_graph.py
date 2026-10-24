
from itertools import combinations

import networkx as nx
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import APIRouter, Depends, HTTPException

from app.database.connection import database
from app.routes.dependencies import get_current_user


router = APIRouter(
    prefix="/api/tournaments",
    tags=["Conflict Graph"],
)

tournaments_collection = database["tournaments"]
matches_collection = database["matches"]


def parse_object_id(value: str, field_name: str) -> ObjectId:
    try:
        return ObjectId(value)
    except (InvalidId, TypeError):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid {field_name}",
        )


@router.get("/{tournament_id}/conflict-graph")
def generate_conflict_graph(
    tournament_id: str,
    current_user: dict = Depends(get_current_user),
):
    tournament_oid = parse_object_id(
        tournament_id,
        "tournament ID",
    )

    tournament = tournaments_collection.find_one(
        {"_id": tournament_oid}
    )

    if not tournament:
        raise HTTPException(
            status_code=404,
            detail="Tournament not found",
        )

    matches = list(
        matches_collection.find(
            {"tournament_id": tournament_oid}
        ).sort("match_number", 1)
    )

    graph = nx.Graph()

    # Step 1: Create one vertex for each match/event.
    for match in matches:
        match_id = str(match["_id"])

        graph.add_node(
            match_id,
            match_number=match["match_number"],
            discipline=match["discipline"],
            gender=match.get("gender", "Unknown"),
            event_format=match.get("event_format", "Individual"),
            category=match["category"],
            competitor_ids=match["competitor_ids"],
            duration_minutes=match.get("duration_minutes"),
            status=match.get("status", "scheduled"),
        )

    # Step 2: Compare every pair of events.
    # Add an edge when they share at least one competitor.
    for first_id, second_id in combinations(graph.nodes, 2):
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

    # Step 3: Format the graph for the frontend.
    nodes = []

    for node_id, attributes in graph.nodes(data=True):
        nodes.append({
            "id": node_id,
            **attributes,
            "degree": graph.degree[node_id],
        })

    edges = []

    for first_id, second_id, attributes in graph.edges(data=True):
        edges.append({
            "source": first_id,
            "target": second_id,
            "shared_competitor_ids": attributes[
                "shared_competitor_ids"
            ],
        })

    return {
        "tournament": {
            "id": str(tournament["_id"]),
            "name": tournament["name"],
        },
        "graph": {
            "nodes": nodes,
            "edges": edges,
            "statistics": {
                "total_events": graph.number_of_nodes(),
                "total_conflicts": graph.number_of_edges(),
                "density": round(nx.density(graph), 4),
                "isolated_events": list(
                    nx.isolates(graph)
                ),
                "maximum_degree": max(
                    (degree for _, degree in graph.degree()),
                    default=0,
                ),
            },
        },
    }
