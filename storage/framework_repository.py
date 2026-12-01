import json
from pathlib import Path


class FrameworkRepository:

    def __init__(self, base_path="storage/frameworks"):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)  #just to make sure the storage folder exists

    def _framework_id(self, name: str, version: str) -> str:
        safe_name = name.lower().replace(" ", "_")
        return f"{safe_name}_{version}"

    def _repository_path(self, name: str, version: str):
        framework_id = self._framework_id(name, version)
        return self.base_path / f"{framework_id}.json"

    def exists(self, name: str, version: str):
        return self._repository_path(name, version).exists()

    def save(
        self,
        name: str,
        version: str,
        source_document: str,
        requirements: list,
        status: str = "active"
    ):
        repository_path = self._repository_path(name, version)

        repository_data = {

            "framework_id": self._framework_id(name,version),

            "name": name,

            "version": version,

            "status": status,

            "source_document": Path(
                source_document
            ).name,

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

    def load(self, name: str, version: str):

        repository_path = self._repository_path(name, version)

        with open(repository_path, "r", encoding="utf-8") as file:
            repository_data = json.load(file)
        return repository_data

    def list_frameworks(self):

        frameworks = []

        for path in self.base_path.glob("*.json"):

            with open(
                path,
                "r",
                encoding="utf-8"
            ) as file:

                frameworks.append(
                    json.load(file)
                )

        return frameworks

    def list_active_frameworks(self):

        frameworks = self.list_frameworks()

        return [
            framework
            for framework in frameworks
            if framework.get("status") == "active"
        ]

    def disable(self, name: str, version: str):

        repository_path = self._repository_path(
            name,
            version
        )

        if not repository_path.exists():

            raise FileNotFoundError(
                f"Framework not found: "
                f"{name} {version}"
            )

        with open(
            repository_path,
            "r",
            encoding="utf-8"
        ) as file:

            repository_data = json.load(file)

        repository_data["status"] = "disabled"

        with open(
            repository_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                repository_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        print(
            f"\nFramework disabled: "
            f"{name} {version}"
        )

    def publish(
        self,
        name: str,
        version: str,
        source_document: str,
        requirements: list
    ):


        frameworks = self.list_frameworks()

        for framework in frameworks:

            if (
                framework.get("name") == name
                and framework.get("status") == "active"
            ):

                self.disable(
                    framework["name"],
                    framework["version"]
                )

        # Save the new version as active.

        self.save(
            name=name,
            version=version,
            source_document=source_document,
            requirements=requirements,
            status="active"
        )
