
from src.embeddings.embedder import TextEmbedder
from src.vectorstore.chroma_store import ChromaVectorStore

from src.retrieval.context_builder import ContextBuilder
from src.retrieval.bm25_retriever import BM25Retriever
from src.retrieval.hybrid_retriever import HybridRetriever
from src.retrieval.reranker import Reranker


class Retriever:

    def __init__(
        self,
        persist_directory="chroma_db",
        collection_name="tolkien_knowledge",
        chunks_path="data/chunks/semantic_chunks.jsonl",
        min_similarity=None,
        reranker_model="cross-encoder/ms-marco-MiniLM-L-6-v2"
    ):

        print("Initializing retrieval pipeline...")

        self.embedder = TextEmbedder()

        self.vector_store = ChromaVectorStore(
            persist_directory=persist_directory,
            collection_name=collection_name
        )

        self.bm25_retriever = BM25Retriever(
            chunks_path=chunks_path
        )

        self.hybrid_retriever = HybridRetriever()

        self.reranker = Reranker(
            model_name=reranker_model
        )

        self.context_builder = ContextBuilder()

        self.min_similarity = min_similarity

        print("Retrieval pipeline initialized.")

    def retrieve(self, query, top_k=5, where=None):

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        # STEP 1: Generate query embedding.
        query_embedding = self.embedder.generate_single_embedding(
            query.strip()
        )

        # STEP 2: Vector retrieval.
        vector_results = self.vector_store.similarity_search(
            query_embedding=query_embedding,
            top_k=max(top_k * 4, 20),
            where=where
        )

        if self.min_similarity is not None:
            vector_results = [
                result for result in vector_results
                if result["similarity"] >= self.min_similarity
            ]

        # STEP 3: BM25 retrieval.
        bm25_results = self.bm25_retriever.retrieve(
            query=query,
            top_k=max(top_k * 4, 20)
        )

        # STEP 4: Hybrid score fusion.
        hybrid_results = self.hybrid_retriever.fuse(
            vector_results=vector_results,
            bm25_results=bm25_results,
            top_k=max(top_k * 4, 20)
        )

        # STEP 5: Cross-encoder reranking.
        final_results = self.reranker.rerank(
            query=query,
            retrieved_chunks=hybrid_results,
            top_k=top_k
        )

        return final_results

    def retrieve_with_context(self, query, top_k=5, where=None):

        results = self.retrieve(
            query=query,
            top_k=top_k,
            where=where
        )

        assembled = self.context_builder.build(results)

        return {
            "query": query,
            "context": assembled["context"],
            "citations": assembled["citations"],
            "retrieved_chunks": results
        }
