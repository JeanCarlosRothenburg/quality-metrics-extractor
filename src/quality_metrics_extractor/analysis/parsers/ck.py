from datetime import datetime
import os
from pathlib import Path

import pandas as pd

from quality_metrics_extractor.analysis.schema import COLUMNS

ID_COLUMNS = ["file", "class", "type"]


class CKParser:

    def parse(self, output_path: Path, repo_path: Path, commit: str, date: datetime) -> pd.DataFrame:
        df = pd.read_csv(output_path / "class.csv")
        df["file"] = df["file"].map(lambda f: Path(os.path.relpath(f, repo_path)).as_posix())
        long = (
            df.melt(
                id_vars=ID_COLUMNS,
                var_name="metric",
                value_name="value"
            )
            .rename(columns={"class": "entity"})
            .assign(commit=commit, date=pd.Timestamp(date).tz_convert("UTC"), tool="ck")
        )
        long["value"] = pd.to_numeric(long["value"], errors="coerce")
        return long[COLUMNS]