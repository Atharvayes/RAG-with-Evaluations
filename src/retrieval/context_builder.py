
class ContextBuilder:

    def build(self, retrieved_chunks):
        context_parts = []
        citations = []

        for index, chunk in enumerate(retrieved_chunks, start=1):
            metadata = chunk["metadata"]

            source = metadata.get("source", "Unknown source")
            heading = metadata.get("heading_path", "General")
            similarity = chunk.get("similarity", 0.0)

            citation_id = f"[{index}]"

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
                "similarity": similarity
            })

        context = "\n\n---\n\n".join(context_parts)

        return {
            "context": context,
            "citations": citations
        }
