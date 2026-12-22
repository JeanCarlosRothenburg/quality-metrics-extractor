import subprocess
from pathlib import Path

from git import Repo
from pydriller import Repository
from rich.console import Console
from rich.prompt import Confirm, Prompt

from quality_metrics_extractor.config import REPOSITORY_DIR
from quality_metrics_extractor.ui.progress import GitProgress, git_progress

from .validator import RepositoryValidator


class RepositoryPrompt:

    def __init__(self, console: Console, validator: RepositoryValidator | None = None) -> None:
        self.console = console
        self.validator = validator or RepositoryValidator()

    def ask(self) -> tuple[Path, str | None, str | None]:
        """Asks for the repository, clones it and asks for the commit range.

            Returns:
                local repository path, start commit and end commit
                (None, None when the whole history must be analyzed)"""
        source = self._ask_source()
        local_path = self._clone(source)
        start, end = self._ask_range(local_path)
        return local_path, start, end

    def _ask_source(self) -> str:
        """Asks for the repository
        
            Returns:
                URL or local path from repository"""
        self.console.print("\n[bold]GitHub repository to analyze:[/]")
        self.console.print("[dim](HTTPS, SSH or local path)[/]")

        while True:
            source = Prompt.ask("[cyan]?[/] Source", console=self.console).strip()
            with self.console.status("Verifying repository..."):
                valid = self.validator.is_valid(source)
            if valid:
                self.console.print("[green]✓[/] Found.")
                return source
            self.console.print("[red]✗[/] Repository not found! Try again.")

    def _clone(self, source: str) -> Path:
        """Clones the remote repository into REPOSITORY_DIR, or fetches it if already cloned."""
        if self.validator.is_local(source):
            return Path(source).expanduser().resolve()

        url = source.rstrip("/")
        name = url.rsplit("/", 1)[-1].rsplit(":", 1)[-1].removesuffix(".git")
        local_path = REPOSITORY_DIR / name

        if local_path.exists():
            with self.console.status("Updating repository..."):
                for args in (["fetch", "--all", "--tags"], ["checkout", "--quiet", "--detach", "origin/HEAD"]):
                    subprocess.run(
                        ["git", "-C", str(local_path), *args],
                        capture_output=True,
                        text=True,
                        check=True,
                    )
            self.console.print("[green]✓[/] Repository updated.")
        else:
            REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)
            with self.console.status("Cloning repository..."):
                next(Repository(url, clone_repo_to=str(REPOSITORY_DIR)).traverse_commits(), None)
            self.console.print("[green]✓[/] Repository cloned.")
        with git_progress(self.console) as progress:
            task = progress.add_task("Connecting", total=None)
            if local_path.exists():
                Repo(local_path).remotes.origin.fetch(tags=True, progress=GitProgress(progress, task))
                message = "Repository updated."
            else:
                REPOSITORY_DIR.mkdir(parents=True, exist_ok=True)
                Repo.clone_from(url, local_path, progress=GitProgress(progress, task))
                message = "Repository cloned."
                self.console.print(f"[green]✓[/] {message}")

        return local_path

    def _ask_range(self, path: Path) -> tuple[str | None, str | None]:
        if not Confirm.ask("[cyan]?[/] Analyze a specific commit range?", default=False, console=self.console):
            return None, None

        start = self._ask_commit("Start commit hash", path)
        while True:
            end = self._ask_commit("End commit hash", path)
            if self.validator.is_ancestor(path, start, end):
                return start, end
            self.console.print("[red]✗[/] The end commit must come after the start commit.")

    def _ask_commit(self, label: str, path: Path) -> str:
        while True:
            commit = Prompt.ask(f"[cyan]?[/] {label}", console=self.console).strip()
            if self.validator.commit_exists(path, commit):
                return commit
            self.console.print(f"[red]✗[/] Commit '{commit}' not found. Try again")
