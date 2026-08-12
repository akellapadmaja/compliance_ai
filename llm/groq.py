from groq import Groq
from config import Config


class GroqLLM:

    def __init__(self):
        self.client = Groq(api_key=Config.GROQ_API_KEY)
        self.model = "llama-3.1-8b-instant"

    def generate_response(self, prompt):

        try:

            response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
            )

            return response.choices[0].message.content

        except Exception as e:
            raise RuntimeError(f"Groq Error: {e}")


    """ def generate_response(self, prompt):

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )

            return response.choices[0].message.content

        except Exception as e:
            raise RuntimeError(f"Groq Error: {e}") """