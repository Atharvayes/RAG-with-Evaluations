
import numpy as np

from sentence_transformers import SentenceTransformer


class TextEmbedder:

    def __init__(
        self,
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    ):

        print(f"Loading embedding model: {model_name}")

        self.model = SentenceTransformer(model_name)

        self.dimension = self.model.get_sentence_embedding_dimension()

        print("Embedding model loaded successfully.")
        print(f"Embedding dimension: {self.dimension}")

    def generate_embeddings(
        self,
        texts,
        batch_size=32
    ):
        """
        Convert a list of texts into embedding vectors.
        """

        if not texts:
            return np.empty(
                (0, self.dimension),
                dtype=np.float32
            )

        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=True,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        embeddings = np.asarray(
            embeddings,
            dtype=np.float32
        )

        return embeddings

    def generate_single_embedding(self, text):
        """
        Generate an embedding for a single text.
        """

        embedding = self.model.encode(
            text,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return np.asarray(
            embedding,
            dtype=np.float32
        )

    def validate_embeddings(self, embeddings):
        """
        Validate embedding dimensions and numerical values.
        """

        if embeddings.ndim != 2:
            raise ValueError(
                "Embeddings must be a 2D matrix."
            )

        if embeddings.shape[1] != self.dimension:
            raise ValueError(
                f"Expected dimension {self.dimension}, "
                f"got {embeddings.shape[1]}"
            )

        if not np.isfinite(embeddings).all():
            raise ValueError(
                "Embeddings contain invalid numerical values."
            )

        return True
