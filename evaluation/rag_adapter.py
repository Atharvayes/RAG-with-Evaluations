
import time

from src.rag_pipeline import RAGPipeline


class RAGEvaluationAdapter:

    def __init__(self):

        self.rag = RAGPipeline(
            retrieval_top_k=10,
            max_context_tokens=5000
        )

    @staticmethod
    def extract_chunks(chunks):

        extracted = []

        for chunk in chunks:

            metadata = chunk.get("metadata", {})

            extracted.append({
                "chunk_id": chunk.get("chunk_id"),
                "text": chunk.get("text", ""),
                "source": metadata.get(
                    "source", "Unknown"
                ),
                "heading": metadata.get(
                    "heading_path", "General"
                ),
                "similarity": chunk.get("similarity"),
                "rerank_score": chunk.get("rerank_score")
            })

        return extracted

    def query(self, question):

        start_time = time.perf_counter()

        result = self.rag.ask(
            query=question,
            conversation_history=None
        )

        latency = time.perf_counter() - start_time

        retrieved_chunks = self.extract_chunks(
            result.get("retrieved_chunks", [])
        )

        selected_chunks = self.extract_chunks(
            result.get("selected_chunks", [])
        )

        return {
            "question": question,

            "answer": result["answer"],

            "retrieved_chunks": retrieved_chunks,

            "selected_chunks": selected_chunks,

            # Only context actually passed to the LLM
            "retrieved_context": [
                chunk["text"]
                for chunk in selected_chunks
            ],

            "selected_context": result.get(
                "augmented_context", ""
            ),

            "citations": result.get("citations", []),

            "latency": round(latency, 4),

            "context_tokens": result.get(
                "context_tokens", 0
            ),

            "usage": result.get("usage")
        }
