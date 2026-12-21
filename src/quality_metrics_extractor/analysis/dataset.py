from pathlib import Path

import pandas as pd

from quality_metrics_extractor.analysis.schema import CATEGORY_COLUMNS


class Dataset:

    def __init__(self) -> None:
        self._frames: list[pd.DataFrame] = []

    def add(self, frame: pd.DataFrame) -> None:
        self._frames.append(frame)

    def save(self, path: Path) -> Path | None:
        if not self._frames:
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        df = pd.concat(self._frames, ignore_index=True)
        df = df.astype({column: "category" for column in CATEGORY_COLUMNS})
        df.to_parquet(path, index=False)
        return path