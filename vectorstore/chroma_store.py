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
            top_k=Config.TOP_K,
            source=None,
            document_ids=None
    ):
        query_kwargs = {
            "query_embeddings": [query_embedding.tolist()],
            "n_results": top_k
        }

        if source and document_ids:
            query_kwargs["where"] = {
                "$and": [
                    {
                        "source": source
                    },
                    {
                        "document_id": {
                            "$in": document_ids
                        }
                    }
                ]
            }

        elif source:
            query_kwargs["where"] = {
                "source": source
            }

        elif document_ids:
            query_kwargs["where"] = {
                "document_id": {
                    "$in": document_ids
                }
            }

        results = self.collection.query(**query_kwargs)

        return results