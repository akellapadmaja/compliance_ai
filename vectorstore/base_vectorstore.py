from abc import ABC, abstractmethod

class BaseVectorStore(ABC):

    @abstractmethod
    def add_documents(
        self, ids, chunks, embeddings, metadata):
        pass


    @abstractmethod
    def similarity_search(
        self,query_embedding, top_k):
        pass

