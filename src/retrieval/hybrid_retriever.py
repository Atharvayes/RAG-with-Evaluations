
class HybridRetriever:

    def __init__(self, vector_weight=1.0, bm25_weight=1.0, rrf_k=60):

        self.vector_weight = vector_weight
        self.bm25_weight = bm25_weight
        self.rrf_k = rrf_k

    def fuse(self, vector_results, bm25_results, top_k=5):

        fused = {}

        # Add vector-search rankings.
        for rank, result in enumerate(vector_results, start=1):

            chunk_id = result["chunk_id"]

            if chunk_id not in fused:
                fused[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                    "vector_rank": None,
                    "bm25_rank": None
                }

            fused[chunk_id]["rrf_score"] += (
                self.vector_weight / (self.rrf_k + rank)
            )

            fused[chunk_id]["vector_rank"] = rank

        # Add BM25 rankings.
        for rank, result in enumerate(bm25_results, start=1):

            chunk_id = result["chunk_id"]

            if chunk_id not in fused:
                fused[chunk_id] = {
                    **result,
                    "rrf_score": 0.0,
                    "vector_rank": None,
                    "bm25_rank": None
                }

            fused[chunk_id]["rrf_score"] += (
                self.bm25_weight / (self.rrf_k + rank)
            )

            fused[chunk_id]["bm25_rank"] = rank

        ranked_results = sorted(
            fused.values(),
            key=lambda item: item["rrf_score"],
            reverse=True
        )

        return ranked_results[:top_k]
