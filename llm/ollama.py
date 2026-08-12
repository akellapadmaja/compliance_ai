import ollama

class OllamaLLM:
    def __init__(self):
        self.model = "qwen2.5:3b"

    def generate_response(self,prompt):

        try:
            response = ollama.chat(
                model=self.model,
                messages = [
                        {
                            "role" : "user",
                            "content" : prompt
                        }
                ]
            )

            return response["message"]["content"]
        
        except Exception as e:
            raise RuntimeError(f"Ollama Error: {e}")