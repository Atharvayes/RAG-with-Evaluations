
import json
import numpy as np

from src.embeddings.embedder import TextEmbedder


def load_chunks(path):

    chunks = []

    with open(path, "r", encoding="utf-8") as file:

        for line in file:

            if line.strip():
                chunks.append(json.loads(line))

    return chunks


def main():

    print("\n========== EMBEDDING PIPELINE ==========\n")

    # Load the latest semantic chunks.
    chunks = load_chunks(
        "data/chunks/semantic_chunks.jsonl"
    )

    if not chunks:
        raise ValueError("No chunks found.")

    print(f"Loaded chunks: {len(chunks)}")

    # Extract text.
    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    # Initialize embedding model.
    embedder = TextEmbedder()

    # Generate embeddings.
    embeddings = embedder.generate_embeddings(
        texts,
        batch_size=32
    )

    # Validate dimensions and numerical values.
    embedder.validate_embeddings(
        embeddings
    )

    # Save vectors.
    np.save(
        "data/processed/chunk_embeddings.npy",
        embeddings
    )

    # Save metadata in exactly the same order.
    embedding_records = [
        {
            "chunk_id": chunk["chunk_id"],
            "source": chunk["source"],
            "chunk_index": chunk["chunk_index"]
        }
        for chunk in chunks
    ]

    with open(
        "data/processed/embedding_metadata.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            embedding_records,
            file,
            indent=4
        )

    print("\n========== EMBEDDING SUMMARY ==========")

    print(f"Number of chunks: {len(chunks)}")
    print(f"Embedding shape: {embeddings.shape}")
    print(f"Embedding dimension: {embeddings.shape[1]}")

    print("\nEmbeddings regenerated successfully.")


if __name__ == "__main__":
    main()
