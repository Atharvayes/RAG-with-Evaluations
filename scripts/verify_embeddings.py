
import json
import numpy as np


def main():

    with open(
        "data/chunks/semantic_chunks.jsonl",
        "r",
        encoding="utf-8"
    ) as file:

        chunks = [
            json.loads(line)
            for line in file
            if line.strip()
        ]

    with open(
        "data/processed/embedding_metadata.json",
        "r",
        encoding="utf-8"
    ) as file:

        metadata = json.load(file)

    embeddings = np.load(
        "data/processed/chunk_embeddings.npy"
    )

    assert len(chunks) == len(metadata), \
        "Chunk and metadata counts do not match."

    assert len(chunks) == embeddings.shape[0], \
        "Chunk and embedding counts do not match."

    assert embeddings.shape[1] == 384, \
        "Incorrect embedding dimension."

    for chunk, record in zip(chunks, metadata):

        assert chunk["chunk_id"] == record["chunk_id"], \
            "Chunk ID mismatch."

    print("All embedding validations passed.")
    print(f"Chunks: {len(chunks)}")
    print(f"Embedding shape: {embeddings.shape}")


if __name__ == "__main__":
    main()
