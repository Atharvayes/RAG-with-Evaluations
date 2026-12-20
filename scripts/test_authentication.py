
from src.security.authentication import AuthenticationService

auth = AuthenticationService(
    db_path="data/test_auth.db"
)

# Register a test account
user = auth.register_user(
    username="test_user",
    email="test@example.com",
    password="SecureTestPassword123!"
)

print("Registered:", user.username)
print("User ID:", user.id)

# Authenticate
authenticated_user = auth.authenticate_user(
    email="test@example.com",
    password="SecureTestPassword123!"
)

assert authenticated_user is not None
assert authenticated_user.id == user.id

print("Login successful.")

# Invalid password
invalid_user = auth.authenticate_user(
    email="test@example.com",
    password="WrongPassword123!"
)

assert invalid_user is None

print("Invalid password rejected.")

# Retrieve user
retrieved_user = auth.get_user_by_id(user.id)

assert retrieved_user is not None
assert retrieved_user.email == "test@example.com"

print("User retrieval successful.")
