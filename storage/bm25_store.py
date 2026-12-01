import os
import pickle
import re

from rank_bm25 import BM25Okapi


class BM25Store:

    def __init__(self, storage_path="storage/bm25_index.pkl"):

        self.storage_path = storage_path

        self.bm25 = None
        self.ids = []
        self.documents = []
        self.metadatas = []

        self._load()

    def add_documents(
            self,
            ids,
            documents,
            metadatas):

        existing = {
        chunk_id: index
        for index, chunk_id in enumerate(self.ids)
        }

        for chunk_id, document, metadata in zip(
            ids,
            documents,
            metadatas
        ):

            if chunk_id in existing:

                index = existing[chunk_id]

                self.documents[index] = document
                self.metadatas[index] = metadata

            else:

                self.ids.append(chunk_id)
                self.documents.append(document)
                self.metadatas.append(metadata)

        self._build_index()

        self._save()

    def keyword_search(
            self,
            query,
            top_k,
            source=None,
            document_ids=None):

        if self.bm25 is None:
            return []

        query_tokens = self._tokenize(query)

        if not query_tokens:
            return []

        scores = self.bm25.get_scores(query_tokens)

        ranked_indexes = sorted(
            range(len(scores)),
            key=lambda index: scores[index],
            reverse=True)

        results = []

        ranked_indexes = [
            index
            for index in ranked_indexes
            if scores[index] > 0
            and (
                source is None
                or self.metadatas[index].get("source") == source
            )
            and (
                document_ids is None
                or self.metadatas[index].get("document_id") in document_ids
            )
        ][:top_k]

        for index in ranked_indexes:

            results.append(
                {
                    "id": self.ids[index],
                    "text": self.documents[index],
                    "metadata": self.metadatas[index],
                    "score": scores[index]
                }
            )

        return results

    def _build_index(self):

        tokenized_documents = [
            self._tokenize(document)
            for document in self.documents
        ]

        if not tokenized_documents:
            self.bm25 = None
            return

        self.bm25 = BM25Okapi(
            tokenized_documents
        )

    def _save(self):

        directory = os.path.dirname(self.storage_path)

        if directory:
            os.makedirs(
                directory,
                exist_ok=True
            )

        with open(
            self.storage_path,
            "wb"
        ) as file:

            pickle.dump(
                {
                    "ids": self.ids,
                    "documents": self.documents,
                    "metadatas": self.metadatas,
                    "bm25": self.bm25
                },
                file
            )

    def _load(self):

        if not os.path.exists(
            self.storage_path
        ):
            return

        with open(
            self.storage_path,
            "rb"
        ) as file:

            data = pickle.load(file)

        self.ids = data["ids"]
        self.documents = data["documents"]
        self.metadatas = data["metadatas"]
        self.bm25 = data["bm25"]

    @staticmethod
    def _tokenize(text):

        return re.findall(
            r"[A-Za-z0-9]+(?:[._/-][A-Za-z0-9]+)*",
            text.lower()
        )