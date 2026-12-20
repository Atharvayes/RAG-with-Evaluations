
import re
import hashlib
import numpy as np

from src.embeddings.embedder import TextEmbedder


class SemanticChunker:

    def __init__(
        self,
        target_tokens=500,
        min_tokens=150,
        max_tokens=800,
        similarity_threshold=0.55
        ):

        self.target_tokens = target_tokens
        self.min_tokens = min_tokens
        self.max_tokens = max_tokens
        self.similarity_threshold = similarity_threshold

        self.embedder = TextEmbedder()

        import tiktoken

        self.tokenizer = tiktoken.get_encoding(
            "cl100k_base"
            )

    def count_tokens(self, text):

        return len(
            self.tokenizer.encode(text)
        )

    def split_into_sections(self, content):

        lines = content.splitlines()

        sections = []
        heading_stack = []
        current_lines = []

        def save_section():

            text = "\n".join(current_lines).strip()

            if text:

                sections.append({
                    "heading_path": list(heading_stack),
                    "content": text
                })

        for line in lines:

            match = re.match(
                r"^(#{1,6})\s+(.+)$",
                line
            )

            if match:

                save_section()
                current_lines.clear()

                level = len(match.group(1))
                heading = match.group(2).strip()

                heading_stack[:] = [
                    item for item in heading_stack
                    if item["level"] < level
                ]

                heading_stack.append({
                    "level": level,
                    "heading": heading
                })

            else:
                current_lines.append(line)

        save_section()

        return sections

    def split_into_paragraphs(self, text):

        paragraphs = re.split(
            r"\n\s*\n",
            text.strip()
        )

        return [
            p.strip()
            for p in paragraphs
            if p.strip()
        ]

    def split_large_paragraph(self, text):

        sentences = re.split(
            r"(?<=[.!?])\s+",
            text.strip()
        )

        pieces = []
        current = []

        for sentence in sentences:

            candidate = " ".join(
                current + [sentence]
            )

            if (
                self.count_tokens(candidate) > self.max_tokens
                and current
            ):

                pieces.append(" ".join(current))
                current = [sentence]

            else:
                current.append(sentence)

        if current:
            pieces.append(" ".join(current))

        return pieces

    def prepare_paragraphs(self, text):

        paragraphs = self.split_into_paragraphs(text)

        prepared = []

        for paragraph in paragraphs:

            if self.count_tokens(paragraph) > self.max_tokens:

                prepared.extend(
                    self.split_large_paragraph(paragraph)
                )

            else:
                prepared.append(paragraph)

        return prepared

    def cosine_similarity(self, vector_a, vector_b):

        return float(
            np.dot(vector_a, vector_b)
        )

    def build_section_chunks(
        self,
        paragraphs,
        heading_path,
        source,
        start_index
    ):

        if not paragraphs:
            return []

        # Generate embeddings for every paragraph.
        embeddings = self.embedder.generate_embeddings(
            paragraphs
        )

        chunks = []

        current_paragraphs = [paragraphs[0]]

        for i in range(1, len(paragraphs)):

            current_text = "\n\n".join(
                current_paragraphs
            )

            candidate = (
                current_text + "\n\n" + paragraphs[i]
            )

            current_tokens = self.count_tokens(
                current_text
            )

            candidate_tokens = self.count_tokens(
                candidate
            )

            similarity = self.cosine_similarity(
                embeddings[i - 1],
                embeddings[i]
            )

            # Decide whether to create a semantic boundary.
            semantic_boundary = (
                similarity < self.similarity_threshold
                and current_tokens >= self.min_tokens
            )

            size_boundary = (
                candidate_tokens > self.target_tokens
                and current_tokens >= self.min_tokens
            )

            hard_boundary = (
                candidate_tokens > self.max_tokens
            )

            if (
                semantic_boundary
                or size_boundary
                or hard_boundary
            ):

                chunks.append(
                    self.create_chunk(
                        current_text,
                        source,
                        heading_path,
                        start_index + len(chunks)
                    )
                )

                current_paragraphs = [
                    paragraphs[i]
                ]

            else:

                current_paragraphs.append(
                    paragraphs[i]
                )

        # Save remaining paragraphs.
        if current_paragraphs:

            final_text = "\n\n".join(
                current_paragraphs
            )

            chunks.append(
                self.create_chunk(
                    final_text,
                    source,
                    heading_path,
                    start_index + len(chunks)
                )
            )

        return chunks

    def create_chunk(
        self,
        text,
        source,
        heading_path,
        chunk_index
    ):

        heading_names = [
            item["heading"]
            for item in heading_path
        ]

        heading_context = " > ".join(
            heading_names
        )

        contextual_text = text

        if heading_context:

            contextual_text = (
                f"Document section: {heading_context}\n\n{text}"
            )

        chunk_id = hashlib.sha256(
            (
                f"{source}|{chunk_index}|{contextual_text}"
            ).encode("utf-8")
        ).hexdigest()

        return {

            "chunk_id": chunk_id,

            "source": source,

            "chunk_index": chunk_index,

            "heading_path": heading_names,

            "text": contextual_text,

            "token_count": self.count_tokens(
                contextual_text
            )
        }

    def chunk_document(self, document):

        sections = self.split_into_sections(
            document["content"]
        )

        all_chunks = []

        for section in sections:

            paragraphs = self.prepare_paragraphs(
                section["content"]
            )

            section_chunks = self.build_section_chunks(
                paragraphs=paragraphs,
                heading_path=section["heading_path"],
                source=document["source"],
                start_index=len(all_chunks)
            )

            all_chunks.extend(
                section_chunks
            )

        return all_chunks

    def chunk_all_documents(self, documents):

        all_chunks = []

        for document in documents:

            print(
                f"\nChunking: {document['source']}"
            )

            chunks = self.chunk_document(
                document
            )

            all_chunks.extend(chunks)

            print(
                f"Generated {len(chunks)} chunks"
            )

        return all_chunks
