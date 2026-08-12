from document.reader import DocumentReader
from document.cleaner import DocumentCleaner
from chunking.chunk_manager import ChunkManager
from services.analyser import DocumentAnalyser
import json
#from config import GEMINI_API_KEY

reader = DocumentReader()
cleaner = DocumentCleaner()
chunk_manager = ChunkManager()
analyser = DocumentAnalyser()

try:
    text = reader.read(r"C:\Users\imakh\Downloads\Circular 207 Retail Gold Loan Processing Charges.pdf")

    clean_text = cleaner.clean(text)

    chunks = chunk_manager.create_chunks(clean_text)

    print(f"Total Chunks: {len(chunks)}")

    while True:

        user_request = input("\nAsk your question (type 'exit' to quit): ")

        if user_request.lower() == "exit":
            print("Exiting Document Analyzer...")
            break

        response = analyser.analyze(chunks, user_request)

        print("\nResponse:\n")
        print(json.dumps(response,indent =4))

except Exception as e:

    print(f"Application Error: {e}")

