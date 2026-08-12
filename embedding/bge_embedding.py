from config import Config
from sentence_transformers import SentenceTransformer

from embedding.base_embedding import BaseEmbedding


class BGEEmbedding(BaseEmbedding):

    def __init__(self):

        self.model = SentenceTransformer(
            Config.BGE_EMBEDDING_MODEL
        )

    def embed_documents(self, documents):

        return self.model.encode(
            documents,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

    def embed_query(self, query):

        return self.model.encode(
            query,
            convert_to_numpy=True,
            normalize_embeddings=True
        )