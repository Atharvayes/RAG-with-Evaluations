
from src.rag_pipeline import RAGPipeline


def main():

    rag = RAGPipeline(
        retrieval_top_k=10,
        max_context_tokens=5000
    )

    conversation_history = []

    while True:

        query = input("\nYou: ").strip()

        if query.lower() in ["exit", "quit"]:
            break

        try:

            result = rag.ask(
                query=query,
                conversation_history=conversation_history
            )

            print("\n========== ANSWER ==========")
            print(result["answer"])

            print("\n========== CITATIONS ==========")

            for citation in result["citations"]:

                print(
                    f"{citation['citation_id']} "
                    f"{citation['source']} | "
                    f"{citation['heading']}"
                )

            print("\n========== TOKEN USAGE ==========")
            print(result["usage"])

            conversation_history.append({
                "role": "user",
                "content": query
            })

            conversation_history.append({
                "role": "assistant",
                "content": result["answer"]
            })

        except Exception as error:

            print(f"\n[RAG ERROR] {error}")


if __name__ == "__main__":
    main()
