#from llm.gemini import GeminiLLM
#from llm.ollama import OllamaLLM
from config import Config
from llm.groq import GroqLLM

class LLMFactory:

    @staticmethod
    def get_llm():

       if Config.LLM_PROVIDER == "groq":
           return GroqLLM()
       elif Config.LLM_PROVIDER == "gemini":
           return GeminiLLM()
       elif Config.LLM_PROVIDER == "ollama":
           return OllamaLLM()
       raise ValueError("Unsupported LLM  Provider")