import json
from pathlib import Path


class FrameworkRepository:

    def __init__(self, base_path="storage"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)  #just to make sure the storage folder exists

    def _repository_path(self, framework_path):
        framework_name = Path(framework_path).stem
        return self.base_path / f"{framework_name}_repository.json" #storing the file name repository with .json extension

    def exists(self, framework_path):
        return self._repository_path(framework_path).exists()

    def save(self, framework_path, requirements):       #stores both source data and requirements

        repository_path = self._repository_path(framework_path)

        repository_data = {
            "source_document": Path(framework_path).name,
            "requirements": requirements
        }

        with open(repository_path, "w", encoding="utf-8") as file:
            json.dump(
                repository_data,
                file,
                indent=4,
                ensure_ascii=False          # unicode characters remain readable
            )

        print(f"\nFramework repository saved:")
        print(repository_path)

    def load(self, framework_path):

        repository_path = self._repository_path(framework_path)

        with open(repository_path, "r", encoding="utf-8") as file:
            repository_data = json.load(file)

        return repository_data["requirements"]