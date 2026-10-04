from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database.connection import database


app = FastAPI(
    title="KaratGraph API",
    description="Graph-based Karate Tournament Management System",
    version="1.0.0"
)


# ==============================
# CORS
# ==============================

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


# ==============================
# Root Endpoint
# ==============================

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

# ==============================
# Database Test
# ==============================

@app.get("/api/database-test")
def database_test():

    try:

        database.command("ping")

        return {
            "status": "success",
            "message": "MongoDB connection successful"
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }