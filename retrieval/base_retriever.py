from abc import ABC, abstractmethod


class BaseRetriever(ABC):

    @abstractmethod
    def retrieve(self, query, top_k=None):
        """
        Retrieve the most relevant document chunks.
        """
        pass