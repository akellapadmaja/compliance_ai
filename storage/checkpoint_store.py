import json
from pathlib import Path


class CheckpointStore:

    def __init__(self, base_dir="storage/checkpoints"):

        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def _get_path(self, run_id: str):

        return self.base_dir / f"{run_id}.json"

    def load(self, run_id: str):

        path = self._get_path(run_id)

        if not path.exists():
            return None

        with open(path, "r", encoding="utf-8") as file:

            return json.load(file)

    def save(self, run_id: str, data: dict):

        path = self._get_path(run_id)

        temp_path = path.with_suffix(".tmp")

        with open(temp_path, "w", encoding="utf-8") as file:

            json.dump(data, file, indent=2, ensure_ascii=False)

        temp_path.replace(path)
