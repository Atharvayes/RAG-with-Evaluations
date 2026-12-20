
from src.retrieval.retriever import Retriever


def main():

    retriever = Retriever()

    query = "Who created the One Ring and what was its purpose?"

    result = retriever.retrieve_with_context(
        query=query,
        top_k=5
    )

    print("\n" + "=" * 70)
    print("USER QUERY")
    print("=" * 70)
    print(result["query"])

    print("\n" + "=" * 70)
    print("ASSEMBLED CONTEXT")
    print("=" * 70)
    print(result["context"])

    print("\n" + "=" * 70)
    print("CITATION REGISTRY")
    print("=" * 70)

    for citation in result["citations"]:
        print(
            f"\n{citation['citation_id']}"
            f"\nSource: {citation['source']}"
            f"\nHeading: {citation['heading']}"
            f"\nChunk ID: {citation['chunk_id']}"
            f"\nSimilarity: {citation['similarity']:.4f}"
        )


if __name__ == "__main__":
    main()
