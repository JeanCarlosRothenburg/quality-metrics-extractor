from pathlib import Path

from quality_metrics_extractor.analysis.runners.base import ToolRunner


class CKRunner(ToolRunner):

    name = "ck"

    def __init__(self, jar: Path) -> None:
        self.jar = jar

    def run(self, repo_path: Path, output_path: Path) -> None:
        output_path.mkdir(parents=True, exist_ok=True)
        for name in ("class.csv", "method.csv"):
            (output_path / name).unlink(missing_ok=True)
        self._run([
            "java", "-jar", str(self.jar),
            str(repo_path),
            "false",
            "0",
            "false",
            f"{output_path}/",
        ])