import hashlib
from prompts.prompt_builder import PromptBuilder
from llm.llm_factory import LLMFactory
from utils.json_parser import extract_json
from storage.checkpoint_store import CheckpointStore


class RequirementExtractor:

    def __init__(self):

        self.llm = LLMFactory.get_llm()
        self.prompt_builder = PromptBuilder()
        self.checkpoint_store = CheckpointStore()

        self.max_attempts = 3

    def load_saved_requirements(self,
    run_id: str = "framework_requirement_extraction") -> list:

        checkpoint = self.checkpoint_store.load(run_id)

        if checkpoint:
            return checkpoint.get("requirements", [])

        return []

    def _extract_single_clause(self, clause: dict) -> list:   #for extraction from a single framework clause

        prompt = self.prompt_builder.build_requirement_prompt(clause)

        for attempt in range(1, self.max_attempts + 1):

            try:

                print(
                    f"Attempt {attempt}/{self.max_attempts} "
                    f"for clause {clause['clause_id']}..."
                    )

                response = self.llm.generate_response(prompt)

                print("=" * 80)
                print("LLM RESPONSE")
                print("=" * 80)
                print(response)
                print("=" * 80)

                clause_requirements = extract_json(response)

                if isinstance(clause_requirements, dict):
                    clause_requirements = [clause_requirements]

                if not isinstance(clause_requirements, list):
                    raise ValueError("LLM response is not a JSON array.")

                for requirement in clause_requirements:

                    requirement["clause_id"] = clause["clause_id"]
                    requirement["clause_title"] = clause["title"]

                return clause_requirements

            except Exception as e:

                print(
                    f"\nResponse failed for clause "
                    f"{clause['clause_id']} "
                    f"(attempt {attempt}/{self.max_attempts})."
                )

                print(f"Reason: {e}")

                if attempt < self.max_attempts:

                    print("Retrying the same clause...")

                else:

                    print(
                        f"\n⚠ Response failed for clause "
                        f"{clause['clause_id']} after "
                        f"{self.max_attempts} attempts."
                        )

                    print("Retry required.")

                    return None

    def extract(self, clauses: list, framework_text: str) -> list:  # for requirement extraction from all framework clauses

        document_hash = hashlib.sha256 (
            framework_text.encode("utf-8")
        ).hexdigest()[:12]

        run_id = f"framework_requirement_extraction_{document_hash}"
        checkpoint = self.checkpoint_store.load(run_id)
        failed_clause_ids = []
        if checkpoint:

            requirements = checkpoint.get("requirements", [])

            completed_clause_ids = set(
                checkpoint.get("completed_clause_ids", [])
            )

            print(
                f"Resuming from checkpoint. "
                f"{len(completed_clause_ids)} clauses already completed."
            )
        else:
            requirements = []
            completed_clause_ids = set()

            print("Starting fresh requirement extraction.")

        for clause in clauses:

            clause_id = clause["clause_id"]

            if clause_id in completed_clause_ids:

                print(
                    f"Skipping clause {clause_id} "
                    f"(already completed)."
                )

                continue

            print(
                f"Processing clause {clause_id}..."
            )

            clause_requirements = self._extract_single_clause(
                clause
            )


            if clause_requirements is None:

                failed_clause_ids.append(clause_id)

                print(
                    f"Continuing with next clause. "
                    f"{clause_id} remains pending."
                )

                continue

            requirements.extend (clause_requirements)

            completed_clause_ids.add (clause_id)

            checkpoint = {
                "run_id": run_id,
                "completed_clause_ids": list(
                    completed_clause_ids
                ),
                "requirements": requirements
            }

            self.checkpoint_store.save(run_id, checkpoint)

            print(
                f"Checkpoint saved after clause "
                f"{clause_id}."
            )

        print("\n")     #Printing Final Summary
        print("=" * 80)
        print("REQUIREMENT EXTRACTION SUMMARY")
        print("=" * 80)

        print(
            f"Completed clauses : "
            f"{len(completed_clause_ids)}"
        )

        print(
            f"Failed clauses    : "
            f"{len(failed_clause_ids)}"
        )

        if failed_clause_ids:

            print("\nRetry required for:")

            for clause_id in failed_clause_ids:

                print(f"  - {clause_id}")

        else:

            print("\nAll clauses processed successfully.")

        print("=" * 80)

        return requirements
