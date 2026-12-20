
import json
import re
from pathlib import Path

from rank_bm25 import BM25Okapi


class BM25Retriever:

    def __init__(
        self,
        chunks_path="data/chunks/semantic_chunks.jsonl"
    ):
        self.chunks = self._load_chunks(chunks_path)

        self.tokenized_corpus = [
            self._tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        self.bm25 = BM25Okapi(self.tokenized_corpus)

        print(f"BM25 index initialized: {len(self.chunks)} chunks")

    def _load_chunks(self, chunks_path):

        path = Path(chunks_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Chunk file not found: {path}"
            )

        chunks = []

        with path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    chunks.append(json.loads(line))

        return chunks

    def _tokenize(self, text):

        return re.findall(
            r"\b[a-z0-9]+\b",
            text.lower()
        )

    def retrieve(self, query, top_k=5):

        if not query or not query.strip():
            raise ValueError("Query cannot be empty.")

        query_tokens = self._tokenize(query)

        scores = self.bm25.get_scores(query_tokens)

        ranked_indices = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True
        )[:top_k]

        results = []

        for rank, index in enumerate(ranked_indices, start=1):

            chunk = self.chunks[index]

            results.append({
                "chunk_id": chunk["chunk_id"],
                "text": chunk["text"],
                "metadata": {
                    "source": chunk["source"],
                    "chunk_index": chunk["chunk_index"],
                    "heading_path": " > ".join(
                        chunk.get("heading_path", [])
                    ) if isinstance(
                        chunk.get("heading_path"), list
                    ) else chunk.get("heading_path", "")
                },
                "bm25_score": float(scores[index]),
                "rank": rank
            })

        return results
