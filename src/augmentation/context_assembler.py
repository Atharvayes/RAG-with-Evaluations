
import tiktoken


class ContextAssembler:

    def __init__(self, max_context_tokens=5000):

        self.max_context_tokens = max_context_tokens

        try:
            self.tokenizer = tiktoken.get_encoding(
                "cl100k_base"
            )
        except Exception:
            self.tokenizer = None

    def count_tokens(self, text):

        if self.tokenizer:
            return len(self.tokenizer.encode(text))

        # Fallback estimate if tokenizer is unavailable.
        return max(1, len(text.split()) * 4 // 3)

    def select_chunks(self, retrieved_chunks):

        selected_chunks = []
        seen_chunk_ids = set()
        used_tokens = 0

        for chunk in retrieved_chunks:

            chunk_id = chunk["chunk_id"]

            # Avoid duplicate chunks.
            if chunk_id in seen_chunk_ids:
                continue

            source = chunk["metadata"].get(
                "source", "Unknown source"
            )

            heading = chunk["metadata"].get(
                "heading_path", "General"
            )

            text = chunk["text"]

            formatted_chunk = (
                f"Source: {source}\n"
                f"Section: {heading}\n"
                f"Content:\n{text}"
            )

            chunk_tokens = self.count_tokens(
                formatted_chunk
            )

            # Stop when the next chunk exceeds the budget.
            if used_tokens + chunk_tokens > self.max_context_tokens:
                continue

            selected_chunks.append(chunk)

            seen_chunk_ids.add(chunk_id)
            used_tokens += chunk_tokens

        return selected_chunks, used_tokens

    def assemble(self, retrieved_chunks):

        selected_chunks, total_tokens = self.select_chunks(
            retrieved_chunks
        )

        context_parts = []
        citations = []

        for index, chunk in enumerate(
            selected_chunks,
            start=1
        ):

            citation_id = f"[{index}]"

            metadata = chunk["metadata"]

            source = metadata.get(
                "source", "Unknown source"
            )

            heading = metadata.get(
                "heading_path", "General"
            )

            context_parts.append(
                f"{citation_id}\n"
                f"Source: {source}\n"
                f"Section: {heading}\n"
                f"Content:\n{chunk['text']}"
            )

            citations.append({
                "citation_id": citation_id,
                "chunk_id": chunk["chunk_id"],
                "source": source,
                "heading": heading,
                "similarity": chunk.get("similarity"),
                "rerank_score": chunk.get("rerank_score")
            })

        context = "\n\n---\n\n".join(context_parts)

        return {
            "context": context,
            "citations": citations,
            "selected_chunks": selected_chunks,
            "context_tokens": total_tokens
        }
