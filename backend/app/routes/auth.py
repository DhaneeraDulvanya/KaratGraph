from fastapi import APIRouter, HTTPException, status
from pymongo.errors import DuplicateKeyError

from app.database.connection import database
from app.models.user import UserCreate
from app.services.auth_service import hash_password

from pydantic import BaseModel, EmailStr
from app.services.auth_service import (
    verify_password,
    create_access_token,
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)

users_collection = database["users"]

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

# Login Endpoint
@router.post("/login")
def login(user_data: LoginRequest):
    # Find the account using its email
    user = database["users"].find_one({
        "email": user_data.email
    })

    # Reject unknown accounts or incorrect passwords
    if not user or not verify_password(
        user_data.password,
        user["password"],
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Use the MongoDB ID as the token subject
    access_token = create_access_token({
        "sub": str(user["_id"]),
        "role": user.get("role", "player"),
    })

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "name": user.get("name", ""),
            "email": user["email"],
            "role": user.get("role", "player"),
        },
    }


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