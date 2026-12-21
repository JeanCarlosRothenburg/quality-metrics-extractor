from pathlib import Path

from pandas.errors import EmptyDataError
from pydriller import Repository, Commit
from rich.console import Console
from rich.progress import BarColumn, MofNCompleteColumn, Progress, TextColumn, TimeElapsedColumn

from quality_metrics_extractor.analysis.dataset import Dataset
from quality_metrics_extractor.analysis.parsers.ck import CKParser
from quality_metrics_extractor.analysis.parsers.refactoring_miner import RMinerParser
from quality_metrics_extractor.analysis.runners.ck import CKRunner
from quality_metrics_extractor.analysis.runners.rafactoring_miner import RMinerRunner
from quality_metrics_extractor.config import RESULTS_DIR
from quality_metrics_extractor.exceptions import ToolExecutionError
from quality_metrics_extractor.repository.checkout import CommitCheckout


class AnalysisPipeline:

    def __init__(
            self,
            console: Console,
            tools: dict[str, Path],
            repo_path: Path,
            start: str | None,
            end: str | None) -> None:
        self.console = console
        self.repo_path = repo_path
        self.start, self.end = start, end
        self.results_path = RESULTS_DIR / repo_path.name
        self.ck_runner = CKRunner(tools["ck"])
        self.ck_parser = CKParser()
        self.rminer_runner = RMinerRunner(tools["rminer"])
        self.rminer_parser = RMinerParser()
        self.dataset = Dataset()

    def _commits(self) -> list[Commit]:
        return list(Repository(
            str(self.repo_path),
            from_commit=self.start,
            to_commit=self.end,
            only_modifications_with_file_types=[".java"]
        ).traverse_commits())

    def run(self) -> Path | None:
        commits = self._commits()
        if not commits:
            self.console.print("[yellow]![/] No commits with Java changes.")
            return None
        try:
            self._analyze_commits(commits)
        finally:
            path = self._save(len(commits))
        return path

    def _analyze_commits(self, commits: list[Commit]) -> None:
        with Progress(
            TextColumn("[cyan]{task.description}"),
            BarColumn(),
            MofNCompleteColumn(),
            TimeElapsedColumn(),
            console=self.console, transient=True) as progress:
            task = progress.add_task("Analyzing commits", total=len(commits))
            for commit in commits:
                progress.update(task, description=f"Analyzing commit {commit.hash[:7]}")
                self._analyze(commit)
                progress.advance(task)

    def _analyze(self, commit: Commit) -> None:
        try:
            with CommitCheckout(self.repo_path, commit.hash):
                self._run_ck(commit)
        except (ToolExecutionError, OSError, EmptyDataError) as err:
            self.console.print(f"[yellow]![/] {commit.hash[:7]} skipped: {err}")

    def _run_ck(self, commit: Commit) -> None:
        out = self.results_path / "commits" / commit.hash / "ck"
        self.ck_runner.run(self.repo_path, out)
        self.dataset.add(self.ck_parser.parse(out, self.repo_path, commit.hash, commit.committer_date))

    def _save(self, total: int) -> Path | None:
        path = self.dataset.save(self.results_path / "dataset.parquet")
        if not path:
            return None
        self.console.print(f"[green]✓[/] {total} commits analyzed → {path}")
        return path
        