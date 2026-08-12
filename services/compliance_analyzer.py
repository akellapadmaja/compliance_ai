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

        result = extract_json(response)
       

        if isinstance(result, list):

            if len(result) == 0:
                result = {}

            else:
                result = result[0]

        return result