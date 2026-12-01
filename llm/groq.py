import time
from groq import Groq
from config import Config


class GroqLLM:

    def __init__(self):
        self.client = Groq(api_key=Config.GROQ_API_KEY)
        self.model = "openai/gpt-oss-20b"

    def generate_response(self, prompt):

        max_retries = 3

        for attempt in range(max_retries):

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

                #return response.choices[0].message.content
                usage = response.usage

                print(
                    f"[TOKEN USAGE] "
                    f"Input: {usage.prompt_tokens} | "
                    f"Output: {usage.completion_tokens} | "
                    f"Total: {usage.total_tokens}"
                )

                return response.choices[0].message.content

            except Exception as e:

                if "rate_limit_exceeded" in str(e):

                    print(
                        f"Rate limit reached. "
                        f"Waiting 6 seconds... "
                        f"(Attempt {attempt + 1}/{max_retries})"
                    )

                    time.sleep(6)

                else:

                    raise RuntimeError(
                        f"Groq Error: {e}"
                    )

        raise RuntimeError(
            "Groq rate limit exceeded after multiple retries."
        )