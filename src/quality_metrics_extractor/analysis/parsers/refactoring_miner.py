from datetime import datetime
import json
from pathlib import Path

import pandas as pd
from pandas import col

from quality_metrics_extractor.analysis.schema import COLUMNS


class RMinerParser:

    def parse(self, output_path: Path, dates: dict[str, datetime]) -> pd.DataFrame:
        data = json.loads(output_path.read_text())
        rows = [
            {
                "commit": c["sha1"],
                "date": pd.Timestamp(dates[c["sha1"]]).tz_convert("UTC") if c["sha1"] in dates else pd.NaT,
                "tool": "refactoring_miner",
                "entity": r["description"],
                "file": (r["rightSideLocations"] or r["leftSideLocations"] or [{}])[0].get("filePath"),
                "type": "refactoring",
                "metric": r["type"],
                "value": 1,
            }
            for c in data["commits"] for r in c["refactorings"]
        ]
        return pd.DataFrame(rows, columns=COLUMNS)