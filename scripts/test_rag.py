
from src.retrieval.retriever import Retriever
from src.augmentation.augmentation_pipeline import AugmentationPipeline
from src.generation.llm_client import GroqLLMClient


class RAGPipeline:

    def __init__(self):
        print("\n[INIT] Loading RAG components...")

        self.retriever = Retriever()
        self.augmenter = AugmentationPipeline()
        self.llm = GroqLLMClient()

        print("[INIT] RAG pipeline ready.")

    def ask(self, query, conversation_history=None):

        print("\n[RETRIEVAL] Searching knowledge base...")

        retrieved_chunks = self.retriever.retrieve(
            query=query,
            top_k=5
        )

        if not retrieved_chunks:
            return {
                "answer": "I could not find relevant information in the knowledge base.",
                "citations": []
            }

        print(f"[RETRIEVAL] Retrieved {len(retrieved_chunks)} chunks.")

        print("\n[AUGMENTATION] Building context and prompts...")

        augmented = self.augmenter.augment(
            query=query,
            retrieved_chunks=retrieved_chunks,
            conversation_history=conversation_history or []
        )

        print(
            f"[AUGMENTATION] Context tokens: "
            f"{augmented['context_tokens']}"
        )

        print("\n[GENERATION] Calling Groq LLM...")

        result = self.llm.generate(
            system_prompt=augmented["system_prompt"],
            user_prompt=augmented["user_prompt"],
            temperature=0.2,
            max_tokens=2048
        )

        return {
            "answer": result["answer"],
            "citations": augmented["citations"],
            "model": result.get("model"),
            "usage": result.get("usage"),
            "retrieved_chunks": retrieved_chunks
        }


def main():

    rag = RAGPipeline()

    print("\n" + "=" * 60)
    print("             MIDDLE-EARTH RAG CHATBOT")
    print("=" * 60)
    print("Ask questions about Tolkien's world.")
    print("Type 'exit' to quit.")
    
    conversation_history = []

    while True:

        query = input("\nYou: ").strip()

        if query.lower() in ["exit", "quit"]:
            print("\nExiting chatbot.")
            break

        if not query:
            continue

        try:
            result = rag.ask(
                query=query,
                conversation_history=conversation_history
            )

            print("\n" + "=" * 60)
            print("ANSWER")
            print("=" * 60)

            print(result["answer"])

            print("\n" + "-" * 60)
            print("CITATIONS")
            print("-" * 60)

            for citation in result["citations"]:
                print(citation)

            print("\n" + "-" * 60)
            print("MODEL:", result["model"])
            print("USAGE:", result["usage"])

            conversation_history.append({
                "role": "user",
                "content": query
            })

            conversation_history.append({
                "role": "assistant",
                "content": result["answer"]
            })

        except Exception as e:
            print(f"\n[ERROR] {type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
