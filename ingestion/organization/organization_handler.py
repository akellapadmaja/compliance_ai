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

    def process(self, file_paths: list, document_names: list = None, document_ids: list =None):
        """
        Process one or more organization documents
        and store them in ChromaDB.
        """
        #print(">>> NEW ORGANIZATION HANDLER LOADED <<<")

        if document_names is None:
            document_names = [
                os.path.basename(path)
                for path in file_paths
            ]

        for index, (file_path, original_name) in enumerate(
            zip(file_paths, document_names)
        ):
            document_id = (
                document_ids[index]
                if document_ids is not None
                else None
            )

            #print(f"\nProcessing : {os.path.basename(file_path)}")

            text = self.reader.read(file_path)

            clean_text = self.cleaner.clean(text)

            chunks = self.chunk_manager.create_chunks(clean_text)

            #print(f"Chunks Created : {len(chunks)}")

            document_name = original_name

            ids = []
            texts = []
            metadata = []

            for chunk in chunks:

                ids.append(
                    f"document_{document_id}_chunk_{chunk['chunk_id']}"
                )

                texts.append(chunk["text"])

                metadata.append({

                    "document_id": document_id,
                    "document_name": document_name,
                    "chunk_id": chunk["chunk_id"],
                    "source": Config.ORGANIZATION_SOURCE,
                    "source_reference": chunk["text"][:200]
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
            #print(f"{document_name} indexed successfully.")
