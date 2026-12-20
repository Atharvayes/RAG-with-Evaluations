
from src.retrieval.retriever import Retriever


def main():

    retriever = Retriever()

    queries = [
        "Who created the Three Elven Rings?",
        "What happened during the War of Wrath?",
        "What is the relationship between Morgoth and Sauron?",
        "Who possessed Narya?"
    ]

    for query in queries:

        print("\n" + "=" * 90)
        print(f"QUERY: {query}")
        print("=" * 90)

        results = retriever.retrieve(
            query=query,
            top_k=5
        )

        for index, result in enumerate(results, start=1):

            print(f"\nFINAL RESULT {index}")

            print(f"Chunk ID: {result['chunk_id']}")
            print(f"Source: {result['metadata']['source']}")
            print(f"Heading: {result['metadata']['heading_path']}")

            print(
                f"RRF Score: {result['rrf_score']:.6f}"
            )

            print(
                f"Reranker Score: {result['rerank_score']:.4f}"
            )

            print(
                f"Vector Rank: {result['vector_rank']}"
            )

            print(
                f"BM25 Rank: {result['bm25_rank']}"
            )

            print("\nRetrieved text:")
            print(result["text"][:700])

            print("-" * 90)


if __name__ == "__main__":
    main()
