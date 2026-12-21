from pathlib import Path

from quality_metrics_extractor.analysis.runners.base import ToolRunner


class RMinerRunner(ToolRunner):

    name = "refactoring_miner"

    def __init__(self, home: Path) -> None:
        self.classpath = f'{home / "lib"}/*'

    def run(self, repo_path: Path, start: str | None, end: str | None, output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        self._run([
            "java", "-cp", self.classpath, "org.refactoringminer.RefactoringMiner",
            "-bc", str(repo_path), start, end, "-json", str(output_path),
        ])