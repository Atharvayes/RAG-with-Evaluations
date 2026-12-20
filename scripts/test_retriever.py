
from src.retrieval.retriever import Retriever


def main():

    retriever = Retriever()

    queries = [

        "Who created the One Ring?",

        "What are the powers of Gandalf?",

        "What happened during the War of Wrath?",

        "Who is Morgoth?",

        "What are the different races of Middle-earth?"

    ]

    for query in queries:

        print("\n" + "=" * 70)
        print(f"QUERY: {query}")
        print("=" * 70)

        results = retriever.retrieve(
            query=query,
            top_k=3
        )

        for index, result in enumerate(results, start=1):

            print(f"\nRESULT {index}")

            print(
                f"Source: {result['metadata']['source']}"
            )

            print(
                f"Heading: {result['metadata']['heading_path']}"
            )

            print(
                f"Similarity: {result['similarity']:.4f}"
            )

            print("\nRetrieved text:")

            print(result["text"])

            print("-" * 70)


if __name__ == "__main__":
    main()
