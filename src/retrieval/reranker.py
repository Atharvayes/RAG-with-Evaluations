
from sentence_transformers import CrossEncoder


class Reranker:

    def __init__(
        self,
        model_name="cross-encoder/ms-marco-MiniLM-L-6-v2",
        batch_size=16,
        max_length=512
    ):

        print(f"Loading reranker: {model_name}")

        self.model = CrossEncoder(
            model_name,
            max_length=max_length
        )

        self.batch_size = batch_size

        print("Reranker initialized.")

    def rerank(self, query, retrieved_chunks, top_k=5):

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        if not retrieved_chunks:
            return []

        # Construct query-passage pairs.
        pairs = [
            (query, chunk["text"])
            for chunk in retrieved_chunks
        ]

        # Score every candidate.
        scores = self.model.predict(
            pairs,
            batch_size=self.batch_size,
            show_progress_bar=False
        )

        # Attach scores to the original results.
        reranked_results = []

        for chunk, score in zip(retrieved_chunks, scores):

            reranked_results.append({
                **chunk,
                "rerank_score": float(score)
            })

        # Sort by cross-encoder score.
        reranked_results.sort(
            key=lambda item: item["rerank_score"],
            reverse=True
        )

        return reranked_results[:top_k]
