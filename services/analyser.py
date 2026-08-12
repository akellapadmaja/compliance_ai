from llm.llm_factory import LLMFactory
from prompts.prompt_builder import PromptBuilder
from retrieval.retriever import Retriever


class DocumentAnalyser:

    def __init__(self, retriever: Retriever):
        self.retriever = retriever
        self.prompt_builder = PromptBuilder()
        self.llm = LLMFactory.get_llm()

    def analyze(self, question: str) -> str:

        chunks = self.retriever.retrieve(question)

        prompt = self.prompt_builder.build_prompt(
            question=question,
            chunks=chunks
        )

        answer = self.llm.generate(prompt)

        return answer