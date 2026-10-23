from fastapi import APIRouter, HTTPException
from pymongo.errors import DuplicateKeyError

from app.database.connection import database
from app.models.user import UserCreate
from app.services.auth_service import hash_password


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


users_collection = database["users"]


@router.post("/register")
def register_user(user: UserCreate):

    # Check if email already exists
    existing_user = users_collection.find_one(
        {"email": user.email}
    )

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )


    # Hash password
    hashed_password = hash_password(
        user.password
    )


    # Create player account
    user_data = {
        "name": user.name,
        "email": user.email,
        "password": hashed_password,
        "role": "player"
    }


    try:

        result = users_collection.insert_one(
            user_data
        )

    except DuplicateKeyError:

        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )


    return {
        "message": "Player account created successfully",
        "user_id": str(result.inserted_id),
        "name": user.name,
        "email": user.email,
        "role": "player"
    }