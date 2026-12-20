
import chromadb
import numpy as np


class ChromaVectorStore:

    def __init__(
        self,
        persist_directory="chroma_db",
        collection_name="tolkien_knowledge"
    ):

        self.client = chromadb.PersistentClient(
            path=persist_directory
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={
                "description": "Tolkien Middle-earth knowledge base",
                "hnsw:space": "cosine"
            }
        )

        print("ChromaDB initialized.")
        print(f"Collection: {collection_name}")

    def add_documents(
        self,
        chunks,
        embeddings,
        batch_size=100
    ):
        """
        Insert chunks and their corresponding embeddings.
        Existing IDs are updated using upsert.
        """

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Chunk count and embedding count do not match."
            )

        if not chunks:
            print("No chunks to insert.")
            return

        for start in range(0, len(chunks), batch_size):

            end = start + batch_size

            batch_chunks = chunks[start:end]
            batch_embeddings = embeddings[start:end]

            ids = [
                chunk["chunk_id"]
                for chunk in batch_chunks
            ]

            documents = [
                chunk["text"]
                for chunk in batch_chunks
            ]

            vectors = np.asarray(
                batch_embeddings,
                dtype=np.float32
            ).tolist()

            metadatas = []

            for chunk in batch_chunks:

                metadatas.append({

                    "source": chunk["source"],

                    "chunk_index": int(
                        chunk["chunk_index"]
                    ),

                    "heading_path": " > ".join(
                        chunk["heading_path"]
                    ),

                    "token_count": int(
                        chunk["token_count"]
                    )
                })

            self.collection.upsert(

                ids=ids,

                documents=documents,

                embeddings=vectors,

                metadatas=metadatas
            )

            print(
                f"Inserted/updated chunks {start} to "
                f"{min(end, len(chunks))}"
            )

        print("Vector indexing completed.")

    def get_collection_count(self):

        return self.collection.count()

    def get_by_id(self, chunk_id):

        return self.collection.get(
            ids=[chunk_id],
            include=[
                "documents",
                "metadatas",
                "embeddings"
            ]
        )

    def get_all_metadata(self):

        return self.collection.get(
            include=["metadatas"]
        )

    def delete_collection(self):

        self.client.delete_collection(
            self.collection.name
        )

        print("Collection deleted.")


    
    def similarity_search(
        self,
        query_embedding,
        top_k=5,
        where=None
    ):
        """
        Retrieve the most similar chunks from ChromaDB.
        """

        results = self.collection.query(

            query_embeddings=[
                query_embedding.tolist()
                if hasattr(query_embedding, "tolist")
                else query_embedding
            ],

            n_results=top_k,

            where=where,

            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        retrieved_chunks = []

        ids = results["ids"][0]
        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for chunk_id, document, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances
        ):

            # ChromaDB cosine distance:
            # Similarity = 1 - distance.
            similarity = 1.0 - float(distance)

            retrieved_chunks.append({

                "chunk_id": chunk_id,

                "text": document,

                "metadata": metadata,

                "distance": float(distance),

                "similarity": similarity
            })

        return retrieved_chunks

