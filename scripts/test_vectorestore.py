
from src.vectorstore.chroma_store import ChromaVectorStore


def main():

    store = ChromaVectorStore(
        persist_directory="chroma_db",
        collection_name="tolkien_knowledge"
    )

    count = store.get_collection_count()

    print("\n========== PERSISTENCE TEST ==========")

    print(f"Stored chunks: {count}")

    if count == 0:
        raise RuntimeError(
            "ChromaDB collection is empty."
        )

    print("Persistence test passed.")


if __name__ == "__main__":
    main()
