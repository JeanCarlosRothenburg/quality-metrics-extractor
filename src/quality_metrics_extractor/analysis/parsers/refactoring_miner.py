from datetime import datetime
from pathlib import Path
import json
import pandas as pd

from quality_metrics_extractor.analysis.schema import COLUMNS


class RMinerParser:

    def parse(self, output_path: Path, dates: dict[str, datetime]) -> pd.DataFrame:
        data = json.loads(output_path.read_text())
        rows = [
            {
                "commit": c["sha1"],
                "date": pd.Timestamp(dates[c["sha1"]]).tz_convert("UTC"),
                "tool": "refactoring_miner",
                "entity": r.get("description"),
                "file": (r.get("rightSideLocations") or r.get("leftSideLocations") or [{}])[0].get("filePath"),
                "type": "refactoring",
                "metric": r.get("type"),
                "value": 1,
            }
            for c in data.get("commits", []) if c.get("sha1") in dates
            for r in c.get("refactorings", [])
        ]
        return pd.DataFrame(rows, columns=COLUMNS)