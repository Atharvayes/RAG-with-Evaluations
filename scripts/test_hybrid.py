
from src.retrieval.retriever import Retriever


def main():

    retriever = Retriever()

    queries = [
        "Who created the Three Elven Rings?",
        "What happened during the War of Wrath?",
        "What are the powers of Gandalf?",
        "What is the relationship between Morgoth and Sauron?",
        "Who possessed Narya, Nenya and Vilya?"
    ]

    for query in queries:

        print("\n" + "=" * 80)
        print(f"QUERY: {query}")
        print("=" * 80)

        results = retriever.retrieve(
            query=query,
            top_k=5
        )

        for index, result in enumerate(results, start=1):

            print(f"\nRESULT {index}")
            print(f"Chunk ID: {result['chunk_id']}")
            print(f"Source: {result['metadata']['source']}")
            print(f"Heading: {result['metadata']['heading_path']}")
            print(f"RRF Score: {result['rrf_score']:.6f}")
            print(f"Vector Rank: {result['vector_rank']}")
            print(f"BM25 Rank: {result['bm25_rank']}")

            if "similarity" in result:
                print(f"Vector Similarity: {result['similarity']:.4f}")

            print("\nRetrieved text:")
            print(result["text"][:700])
            print("-" * 80)


if __name__ == "__main__":
    main()
