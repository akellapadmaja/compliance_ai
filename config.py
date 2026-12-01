from dotenv import load_dotenv
import os

load_dotenv()

class Config:


    #GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

    LLM_PROVIDER = "groq"

    GROQ_API_KEY = os.getenv("GROQ_API_KEY")

    BGE_EMBEDDING_MODEL = "BAAI/bge-base-en-v1.5"

    VECTOR_DB_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "vectordb"
    )

    COLLECTION_NAME = "compliance_documents"

    EMBEDDING_PROVIDER = "bge"  

    TOP_K = 5

    DISTANCE_THRESHOLD = 0.80

    ORGANIZATION_SOURCE = "organization"

    FRAMEWORK_SOURCE = "framework"