from config import Config


class EmbeddingFactory:

    _embedding = None

    @staticmethod
    def get_embedding():

        if EmbeddingFactory._embedding is not None:
            return EmbeddingFactory._embedding

        if Config.EMBEDDING_PROVIDER == "bge":
            from embedding.bge_embedding import BGEEmbedding
            EmbeddingFactory._embedding = BGEEmbedding()

        elif Config.EMBEDDING_PROVIDER == "gemini":
            from embedding.gemini_embedding import GeminiEmbedding
            EmbeddingFactory._embedding = GeminiEmbedding()

        else:
            raise ValueError("Unsupported embedding provider")

        return EmbeddingFactory._embedding