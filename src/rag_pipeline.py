
from src.retrieval.retriever import Retriever
from src.augmentation.augmentation_pipeline import AugmentationPipeline
from src.generation.llm_client import GroqLLMClient


class RAGPipeline:

    def __init__(
        self,
        retrieval_top_k=10,
        max_context_tokens=5000
    ):

        print("[RAG] Initializing components...")

        self.retriever = Retriever()

        self.augmenter = AugmentationPipeline(
            max_context_tokens=max_context_tokens
        )

        self.llm = GroqLLMClient()

        self.retrieval_top_k = retrieval_top_k

        print("[RAG] Pipeline initialized successfully.")

    def ask(
        self,
        query,
        conversation_history=None
    ):

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        print("\n[RAG] Step 1: Retrieving documents...")

        retrieved_chunks = self.retriever.retrieve(
            query=query,
            top_k=self.retrieval_top_k
        )

        if not retrieved_chunks:
            return {
                "query": query,
                "answer": (
                    "I could not find relevant information "
                    "in the available knowledge base."
                ),
                "citations": [],
                "retrieved_chunks": [],
                "context_tokens": 0,
                "usage": None
            }

        print(
            f"[RAG] Retrieved {len(retrieved_chunks)} chunks."
        )

        print("\n[RAG] Step 2: Augmenting context...")

        augmented = self.augmenter.augment(
            query=query,
            retrieved_chunks=retrieved_chunks,
            conversation_history=conversation_history
        )

        print(
            f"[RAG] Context tokens: "
            f"{augmented['context_tokens']}"
        )

        if not augmented["selected_chunks"]:
            return {
                "query": query,
                "answer": (
                    "The retrieved information exceeded the "
                    "available context budget, so I could "
                    "not construct a reliable answer."
                ),
                "citations": [],
                "retrieved_chunks": retrieved_chunks,
                "context_tokens": 0,
                "usage": None
            }

        print("\n[RAG] Step 3: Generating answer...")

        generation = self.llm.generate(
            system_prompt=augmented["system_prompt"],
            user_prompt=augmented["user_prompt"],
            temperature=0.2,
            max_tokens=2048
        )

        print("[RAG] Answer generated successfully.")

        return {
            "query": query,
            "answer": generation["answer"],
            "citations": augmented["citations"],
            "retrieved_chunks": retrieved_chunks,
            "selected_chunks": augmented["selected_chunks"],
            "augmented_context": augmented["context"],
            "context_tokens": augmented["context_tokens"],
            "model": generation["model"],
            "usage": generation["usage"]
            }
