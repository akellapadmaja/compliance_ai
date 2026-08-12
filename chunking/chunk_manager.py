from langchain_text_splitters import RecursiveCharacterTextSplitter

class ChunkManager:

    def __init__(self):

        self.text_splitter = RecursiveCharacterTextSplitter (
            chunk_size = 300,
            chunk_overlap = 50
        )
        
    def create_chunks(self, text: str) -> list:

        raw_chunks = self.text_splitter.split_text(text)

        chunks = []

        for index, chunk in enumerate(raw_chunks, start=1):

            chunks.append({
            "chunk_id": index,
            "text": chunk
            })

        return chunks