from pathlib import Path

from quality_metrics_extractor.analysis.runners.base import ToolRunner


class RMinerRunner(ToolRunner):

    name = "refactoring_miner"

    def __init__(self, lib_dir: Path) -> None:
        self.classpath = f'{lib_dir}/*'

    def run(self, repo_path: Path, start: str | None, end: str | None, output_path: Path) -> None:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.unlink(missing_ok=True)
        repo = str(repo_path)
        if start and end:
            mode = ["-bc", repo, start, end]
        else:
            mode = ["-a", repo]
        self._run([
            "java", "-cp", self.classpath, "org.refactoringminer.RefactoringMiner",
            *mode, "-json", str(output_path),
        ])