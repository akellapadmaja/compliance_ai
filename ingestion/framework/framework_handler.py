from ingestion.framework.clause_extractor import ClauseExtractor
from ingestion.framework.requirement_extractor import RequirementExtractor


class FrameworkHandler:

    def __init__(self):
        self.clause_extractor = ClauseExtractor()
        self.requirement_extractor = RequirementExtractor()

    def process(
        self,
        framework_text: str,
        return_clauses=False,
    ):
        """
        Process a framework document and extract compliance requirements.
        """

        clauses = self.clause_extractor.extract(
            framework_text
        )

        requirements = self.requirement_extractor.extract(
            clauses,
            framework_text
        )

        if return_clauses:
            return clauses, requirements

        return requirements