import os

from document.reader import DocumentReader
from document.cleaner import DocumentCleaner
from chunking.chunk_manager import ChunkManager
from embedding.embedding_factory import EmbeddingFactory
from vectorstore.chroma_store import ChromaStore
from storage.bm25_store import BM25Store
from config import Config


class OrganizationHandler:

    def __init__(self):

        self.reader = DocumentReader()
        self.cleaner = DocumentCleaner()
        self.chunk_manager = ChunkManager()

        self.embedding = EmbeddingFactory.get_embedding()
        self.vector_store = ChromaStore()
        self.bm25_store = BM25Store()

    def process(self, file_paths: list):
        """
        Process one or more organization documents
        and store them in ChromaDB.
        """
        print(">>> NEW ORGANIZATION HANDLER LOADED <<<")
        
        for file_path in file_paths:

            print(f"\nProcessing : {os.path.basename(file_path)}")

            text = self.reader.read(file_path)

            clean_text = self.cleaner.clean(text)

            chunks = self.chunk_manager.create_chunks(clean_text)

            print(f"Chunks Created : {len(chunks)}")

            document_name = os.path.basename(file_path)

            ids = []
            texts = []
            metadata = []

            for chunk in chunks:

                ids.append(f"{document_name}_{chunk['chunk_id']}")

                texts.append(chunk["text"])

                metadata.append({

                    "document_name": document_name,
                    "chunk_id": chunk["chunk_id"],
                    "source": Config.ORGANIZATION_SOURCE

                })

            embeddings = self.embedding.embed_documents(texts)

            self.vector_store.add_documents(

                ids=ids,
                chunks=texts,
                embeddings=embeddings,
                metadata=metadata

            )

            self.bm25_store.add_documents(

                ids=ids,
                documents=texts,
                metadatas=metadata

            )
            print(f"{document_name} indexed successfully.")
