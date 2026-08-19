
from retrieval.hybrid_retriever import HybridRetriever


class RetrieverFactory:

    @staticmethod
    def get_retriever():

        retriever = HybridRetriever()

        return retriever