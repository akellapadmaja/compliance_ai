import json
from pathlib import Path
from datetime import datetime


class ComplianceCheckpoint:

    def __init__(self, base_dir="storage/checkpoints"):

        self.base_dir = Path(base_dir)

        self.base_dir.mkdir(
            parents=True,
            exist_ok=True
        )
        self.active_run_file = (
            self.base_dir / "active_run.json"
        )


    def _get_path(self, run_id: str):

        return self.base_dir / f"{run_id}.json"

    def create_run(self):

        run_id = (
        f"compliance_"
        f"{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        )

        with open(
        self.active_run_file,
        "w",
        encoding="utf-8"
        ) as file:

            json.dump(
            {"run_id": run_id},
            file,
            indent=2
            )

        return run_id
    def get_active_run(self):

        if not self.active_run_file.exists():
            return None

        with open(
            self.active_run_file,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        return data.get("run_id")


    def load(self, run_id: str):

        path = self._get_path(run_id)

        if not path.exists():
            return {}

        with open(
            path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    def save(
        self,
        run_id: str,
        data: dict
    ):

        path = self._get_path(run_id)

        temp_path = path.with_suffix(".tmp")

        with open(
            temp_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=2,
                ensure_ascii=False
            )

        temp_path.replace(path)