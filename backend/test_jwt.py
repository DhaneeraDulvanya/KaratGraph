
from app.services.auth_service import (
    create_access_token,
    decode_access_token,
)

# Create a test token
token = create_access_token({
    "sub": "test-player-id",
    "role": "player",
})

print("Token created:", bool(token))

# Decode the token
payload = decode_access_token(token)

print("Token valid:", payload is not None)
print("User ID:", payload.get("sub") if payload else None)
print("Role:", payload.get("role") if payload else None)

# Test an invalid token
invalid_payload = decode_access_token("invalid-token")

print("Invalid token rejected:", invalid_payload is None)
