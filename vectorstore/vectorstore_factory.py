from vectorstore.chroma_store import ChromaStore

class VectorStoreFactory:

    @staticmethod
    def get_vector_store():
        return ChromaStore()