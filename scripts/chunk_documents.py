
import json

from src.chunking.semantic_chunker import SemanticChunker


def main():

    with open(
        "data/processed/documents.json",
        "r",
        encoding="utf-8"
    ) as file:

        documents = json.load(file)

    chunker = SemanticChunker(
        target_tokens=500,
        min_tokens=150,
        max_tokens=800,
        similarity_threshold=0.55
    )

    chunks = chunker.chunk_all_documents(
        documents
    )

    output_path = "data/chunks/semantic_chunks.jsonl"

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        for chunk in chunks:

            file.write(
                json.dumps(
                    chunk,
                    ensure_ascii=False
                ) + "\n"
            )

    print("\n========== SEMANTIC CHUNKING SUMMARY ==========")

    print(f"Documents: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")

    if chunks:

        token_counts = [
            chunk["token_count"]
            for chunk in chunks
        ]

        print(
            f"Average tokens: {sum(token_counts) / len(token_counts):.2f}"
        )

        print(
            f"Minimum tokens: {min(token_counts)}"
        )

        print(
            f"Maximum tokens: {max(token_counts)}"
        )

    print("\nSemantic chunking completed.")


if __name__ == "__main__":
    main()
