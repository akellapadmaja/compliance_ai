import chromadb

from config import Config
from vectorstore.base_vectorstore import BaseVectorStore


class ChromaStore(BaseVectorStore):

    def __init__(self):

        self.client = chromadb.PersistentClient(
            path=Config.VECTOR_DB_PATH
        )

        self.collection = self.client.get_or_create_collection(
            name=Config.COLLECTION_NAME
        )


    def add_documents(
            self,
            ids,
            chunks,
            embeddings,
            metadata
    ):

        print(f"Storing {len(chunks)} chunks...")

        try:

            self.collection.add(
                ids=ids,
                documents=chunks,
                embeddings=embeddings.tolist(),
                metadatas=metadata
            )

            print("Indexing completed.")

        except Exception as e:

            print(f"Chroma Error: {e}")

    def similarity_search(
            self,
            query_embedding,
            top_k=Config.TOP_K
    ):

        results = self.collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=top_k
        )

        return results