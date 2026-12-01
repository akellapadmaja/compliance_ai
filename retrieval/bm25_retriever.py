from config import Config
from storage.bm25_store import BM25Store


class BM25Retriever:

    def __init__(self):

        self.bm25_store = BM25Store()

    def retrieve(
            self,
            query,
            top_k=None,
            source=Config.ORGANIZATION_SOURCE,
            document_ids=None
    ):

        if top_k is None:
            top_k = Config.TOP_K

        return self.bm25_store.keyword_search(
            query,
            top_k,
            source,
            document_ids
        )