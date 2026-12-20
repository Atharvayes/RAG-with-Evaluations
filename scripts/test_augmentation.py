
from src.retrieval.retriever import Retriever
from src.augmentation.augmentation_pipeline import AugmentationPipeline


def main():

    # Initialize retrieval.
    retriever = Retriever()

    # Initialize augmentation.
    augmenter = AugmentationPipeline(
        max_context_tokens=5000
    )

    query = "Who created the Three Elven Rings and why?"

    conversation_history = [
        {
            "role": "user",
            "content": "Tell me about the Rings of Power."
        },
        {
            "role": "assistant",
            "content": "The Rings of Power were created during the Second Age."
        }
    ]

    # Step 1: Retrieve relevant chunks.
    retrieved_chunks = retriever.retrieve(
        query=query,
        top_k=10
    )

    # Step 2: Augment retrieved information.
    result = augmenter.augment(
        query=query,
        retrieved_chunks=retrieved_chunks,
        conversation_history=conversation_history
    )

    print("\n" + "=" * 80)
    print("SYSTEM PROMPT")
    print("=" * 80)
    print(result["system_prompt"])

    print("\n" + "=" * 80)
    print("USER PROMPT")
    print("=" * 80)
    print(result["user_prompt"])

    print("\n" + "=" * 80)
    print("CITATION REGISTRY")
    print("=" * 80)

    for citation in result["citations"]:
        print(citation)

    print("\n" + "=" * 80)
    print("AUGMENTATION SUMMARY")
    print("=" * 80)

    print(f"Retrieved chunks: {len(retrieved_chunks)}")
    print(f"Selected chunks: {len(result['selected_chunks'])}")
    print(f"Context tokens: {result['context_tokens']}")


if __name__ == "__main__":
    main()
