import json
from pathlib import Path
from typing import Dict, Any


class Exporter:
    """Handles exporting aggregated data to JSON."""

    @staticmethod
    def to_json(data: Dict[str, Any], path: str) -> None:
        """Export any dictionary to a standard JSON file."""
        p = Path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(data, indent=2))
