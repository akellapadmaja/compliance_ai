from config import Config

from embedding.embedding_factory import EmbeddingFactory
from vectorstore.vectorstore_factory import VectorStoreFactory
from retrieval.base_retriever import BaseRetriever


class VectorRetriever(BaseRetriever):

    def __init__(self):
        self.embedding = EmbeddingFactory.get_embedding()
        self.vector_store = VectorStoreFactory.get_vector_store()

    def retrieve(self, query, top_k=None, source=Config.ORGANIZATION_SOURCE, document_ids=None):

        if top_k is None:
            top_k = Config.TOP_K

        query_embedding = self.embedding.embed_query(query)

        results = self.vector_store.similarity_search(
            query_embedding,
            top_k,
            source,
            document_ids
        )

        evidence = []

        documents = results["documents"][0]
        metadatas = results["metadatas"][0]
        distances = results["distances"][0]

        for document, metadata, distance in zip(documents, metadatas, distances):

            print(f"{metadata['document_name']} --> Distance : {distance:.4f}")

            if distance > Config.DISTANCE_THRESHOLD:
                continue

            evidence.append(
            {
                "text": document,
                "metadata": metadata,
                "distance": distance
            }
        )

        return evidence