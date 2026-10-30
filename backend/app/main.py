from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi import HTTPException, status
from pymongo.errors import PyMongoError

from app.database.connection import database

from app.routes.auth import router as auth_router
from app.routes.protected import router as protected_router
from app.routes.tournaments import router as tournaments_router
from app.routes.matches import router as matches_router
from app.routes.conflict_graph import router as conflict_graph_router
from app.routes.scheduling import router as scheduling_router
from app.routes.players import router as players_router
from app.routes.player import router as player_router

app = FastAPI(
    title="KaratGraph API",
    description="Graph-based Karate Tournament Management System",
    version="1.0.0"
)


# CORS

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]


app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes

app.include_router(auth_router)
app.include_router(protected_router)
app.include_router(tournaments_router)
app.include_router(matches_router)
app.include_router(conflict_graph_router)
app.include_router(scheduling_router)
app.include_router(players_router)
app.include_router(player_router)

# Root Endpoint

@app.get("/")
def root():
    return {
        "message": "Welcome to KaratGraph API"
    }


# Health Check

@app.get("/api/health")
def health_check():
    return {
        "status": "KaratGraph API is running"
    }


# Database Test

@app.get("/api/database-test")
def database_test():
    try:
        database.command("ping")
        return {
            "status": "success",
            "message": "MongoDB connection successful"
        }
    except PyMongoError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="MongoDB connection failed",
        ) from error