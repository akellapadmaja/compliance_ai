from abc import ABC, abstractmethod

class BaseEmbedding(ABC):
    
    @abstractmethod
    def embed_documents(self, documents):
        """ Generate embeddings for multiple document chunks"""
        pass

    @abstractmethod
    def embed_query(self,query):
        """ Generate embedding for a user query"""
        pass