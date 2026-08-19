from prompts.prompt_builder import PromptBuilder
from llm.llm_factory import LLMFactory
from utils.json_parser import extract_json


class ComplianceAnalyzer:

    def __init__(self):

        self.llm = LLMFactory.get_llm()
        self.prompt_builder = PromptBuilder()

    def analyze(
            self,
            requirement: dict,
            evidence: list
    ) -> dict:
        """
        Analyze one requirement against retrieved evidence.
        """

        prompt = self.prompt_builder.build_compliance_prompt(
            requirement,
            evidence
        )

        response = self.llm.generate_response(prompt)

        try:
            result = extract_json(response)

        except ValueError:

            print("\nInvalid JSON received from LLM.")
            print("Attempting JSON repair...")

            repair_prompt = self._build_json_repair_prompt(response)

            repaired_response = self.llm.generate_response(
                repair_prompt
            )

            try:

                result = extract_json(repaired_response)

            except ValueError:

                print("JSON repair failed.")

                return {
                    "status": "Analysis Error",
                    "reason": "LLM returned invalid JSON after retry."
                }

        if isinstance(result, list):

            if len(result) == 0:
                result = {}

            else:
                result = result[0]

        return result

    def _build_json_repair_prompt(self, response: str) -> str:

        return f"""
The following response was intended to be valid JSON,
but it contains a JSON syntax error.

Repair ONLY the JSON syntax.

Rules:
1. Return ONLY valid JSON.
2. Do not add explanations.
3. Do not add markdown or code fences.
4. Do not change the meaning of the response.
5. Do not change the compliance status.
6. Do not change the reason.
7. Do not add or remove evidence.
8. Properly escape double quotes inside string values.
9. Remove invalid trailing commas if present.
10. Ensure all brackets and braces are correctly closed.

Invalid response:

{response}

Return ONLY the corrected JSON.
"""