from prompts.prompt_builder import PromptBuilder
from llm.llm_factory import LLMFactory
from utils.json_parser import extract_json
from storage.checkpoint_store import CheckpointStore


class ComplianceAnalyzer:

    def __init__(self):

        self.llm = LLMFactory.get_llm()
        self.prompt_builder = PromptBuilder()
        self.checkpoint_store = CheckpointStore()

    def analyze(
            self,
            requirement: dict,
            evidence: list,
            run_id: str = "compliance_analysis",
            document_ids: list = None
    ) -> dict:   #analyze one requirement against retrieved evidence with checkpoint

        checkpoint = self.checkpoint_store.load(run_id)

        if checkpoint is None:
            checkpoint = {
                "run_id": run_id,
                "results": {}
            }

        else:
            if "results" not in checkpoint:
                checkpoint = {
                    "run_id": run_id,
                    "results": {}
                }

        results = checkpoint.get(
            "results",
            {}
        )
        requirement_key = (
            f"{requirement['clause_id']}::"
            f"{requirement['requirement']}"
        )

        if requirement_key in results:

            print(
                f"Skipping requirement "
                f"{requirement['clause_id']} "
                f"(already analyzed)."
            )

            return results[requirement_key]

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

        # Restore source metadata from retrieved evidence
        if result.get("matched_evidence"):

            for matched in result["matched_evidence"]:

                matched_source = None

                # First try document + chunk ID
                if matched.get("document") and matched.get("chunk_id"):

                    for source in evidence:

                        if (
                            matched.get("document")
                            == source["metadata"]["document_name"]
                            and
                            str(matched.get("chunk_id"))
                            == str(source["metadata"]["chunk_id"])
                        ):
                            matched_source = source
                            break

                # Fallback to document + exact text
                if matched_source is None:

                    for source in evidence:

                        if (
                            matched.get("document")
                            == source["metadata"]["document_name"]
                            and
                            matched.get("text", "").strip()
                            == source["text"].strip()
                        ):
                            matched_source = source
                            break

                if matched_source:

                    matched["chunk_id"] = (
                        matched_source["metadata"]["chunk_id"]
                    )

                    matched["source_reference"] = (
                        matched_source["metadata"].get(
                            "source_reference",
                            ""
                        )
                    )
                    break


        results[requirement_key] = result

        checkpoint["results"] = results

        self.checkpoint_store.save(
            run_id,
            checkpoint
        )

        print(
            f"Checkpoint saved for requirement "
            f"{requirement['clause_id']}."
        )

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