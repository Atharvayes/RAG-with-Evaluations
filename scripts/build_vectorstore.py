
import json
import numpy as np

from src.vectorstore.chroma_store import ChromaVectorStore


def load_chunks(path):

    chunks = []

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def main():

    print("\n========== CHROMADB INDEXING ==========\n")

    # 1. Load chunks.
    chunks = load_chunks(
        "data/chunks/semantic_chunks.jsonl"
    )

    # 2. Load embeddings.
    embeddings = np.load(
        "data/processed/chunk_embeddings.npy"
    )

    # 3. Load embedding metadata.
    with open(
        "data/processed/embedding_metadata.json",
        "r",
        encoding="utf-8"
    ) as file:

        embedding_metadata = json.load(file)

    # 4. Validate alignment.
    if len(chunks) != len(embeddings):
        raise ValueError(
            "Chunk and embedding counts do not match."
        )

    if len(chunks) != len(embedding_metadata):
        raise ValueError(
            "Chunk and metadata counts do not match."
        )

    for chunk, record in zip(chunks, embedding_metadata):

        if chunk["chunk_id"] != record["chunk_id"]:
            raise ValueError(
                "Chunk ID mismatch. Regenerate embeddings."
            )

    print(f"Chunks loaded: {len(chunks)}")
    print(f"Embeddings loaded: {embeddings.shape}")

    # 5. Initialize ChromaDB.
    vector_store = ChromaVectorStore(
        persist_directory="chroma_db",
        collection_name="tolkien_knowledge"
    )

    # 6. Insert documents.
    vector_store.add_documents(
        chunks=chunks,
        embeddings=embeddings,
        batch_size=100
    )

    # 7. Verify.
    count = vector_store.get_collection_count()

    print("\n========== INDEXING SUMMARY ==========")
    print(f"Expected chunks: {len(chunks)}")
    print(f"Stored chunks: {count}")

    if count != len(chunks):
        raise RuntimeError(
            "ChromaDB document count mismatch."
        )

    print("\nChromaDB indexing successful.")


if __name__ == "__main__":
    main()
