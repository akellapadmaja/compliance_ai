
from retrieval.vector_retriever import VectorRetriever


class RetrieverFactory:

    @staticmethod
    def get_retriever():

        retriever = VectorRetriever()

        return retriever