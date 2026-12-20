
from src.security.authentication import AuthenticationService
from src.memory.conversation_store import ConversationStore


DB_PATH = "data/test_security.db"

auth = AuthenticationService(DB_PATH)
store = ConversationStore(DB_PATH)

# Create two independent users.
user_a = auth.register_user(
    "user_a",
    "usera@example.com",
    "SecurePassword123!"
)

user_b = auth.register_user(
    "user_b",
    "userb@example.com",
    "SecurePassword123!"
)

# Each user creates a conversation.
conversation_a = store.create_conversation(user_a.id)
conversation_b = store.create_conversation(user_b.id)

# Each user can access their own conversation.
assert store.get_conversation(
    user_a.id, conversation_a
) is not None

assert store.get_conversation(
    user_b.id, conversation_b
) is not None

# User B cannot access User A's conversation.
assert store.get_conversation(
    user_b.id, conversation_a
) is None

# User B cannot insert messages into User A's conversation.
try:
    store.add_message(
        user_b.id,
        conversation_a,
        "user",
        "Unauthorized message"
    )
    raise AssertionError("Unauthorized write was allowed.")

except PermissionError:
    print("Unauthorized write blocked.")

# User B cannot retrieve User A's history.
assert store.get_history(
    user_b.id, conversation_a
) == []

# User B cannot delete User A's conversation.
assert store.delete_conversation(
    user_b.id, conversation_a
) is False

# User A's conversation remains intact.
assert store.get_conversation(
    user_a.id, conversation_a
) is not None

print("All database isolation tests passed.")
