from prompts.prompt_builder import PromptBuilder
from llm.llm_factory import LLMFactory
from utils.json_parser import extract_json
import json


class RequirementExtractor:

    def __init__(self):

        self.llm = LLMFactory.get_llm()
        self.prompt_builder = PromptBuilder()

    def _extract_single_clause(self, clause: dict) -> list:
        """
        Extract requirements from a single framework clause.
        """

        prompt = self.prompt_builder.build_requirement_prompt(clause)

        response = self.llm.generate_response(prompt)

        print("=" * 80)
        print("LLM RESPONSE")
        print("=" * 80)
        print(response)
        print("=" * 80)

        clause_requirements = extract_json(response)

        if isinstance(clause_requirements, dict):
            clause_requirements = [clause_requirements]

        for requirement in clause_requirements:

            requirement["clause_id"] = clause["clause_id"]
            requirement["clause_title"] = clause["title"]

        return clause_requirements

    def extract(self, clauses: list) -> list:
        """
        Extract requirements from all framework clauses.
        """

        requirements = []

        for clause in clauses:

            clause_requirements = self._extract_single_clause(clause)

            requirements.extend(clause_requirements)

        return requirements