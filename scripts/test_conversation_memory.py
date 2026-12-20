
from src.memory.conversation_store import ConversationStore


def main():

    memory = ConversationStore(
        db_path="data/test_conversations.db"
    )

    print("\nCreating conversation...")

    conversation_id = memory.create_conversation()

    print("Conversation ID:", conversation_id)

    memory.add_message(
        conversation_id,
        "user",
        "Tell me about the Rings of Power."
    )

    memory.add_message(
        conversation_id,
        "assistant",
        "The Rings of Power were created during the Second Age."
    )

    memory.add_message(
        conversation_id,
        "user",
        "Who created the Three Elven Rings?"
    )

    print("\n========== CONVERSATION HISTORY ==========")

    history = memory.get_history(conversation_id)

    for message in history:

        print(f"\n{message['role'].upper()}:")
        print(message["content"])

    print("\n========== CONVERSATIONS ==========")

    conversations = memory.list_conversations()

    for conversation in conversations:

        print(
            conversation["id"],
            conversation["title"]
        )


if __name__ == "__main__":
    main()
