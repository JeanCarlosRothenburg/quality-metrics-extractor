from pathlib import Path
import subprocess

from quality_metrics_extractor.exceptions import ToolExecutionError


class CommitCheckout:

    def __init__(self, repo_path: Path, commit: str) -> None:
        self.repo_path = repo_path
        self.commit = commit
        self._original: str | None = None

    def _git(self, *args: str, check: bool = True) -> str:
        try:
            return subprocess.run(
                ["git", "-C", str(self.repo_path), *args],
                capture_output=True, text=True, check=check,
            ).stdout.strip()
        except subprocess.CalledProcessError as err:
            raise ToolExecutionError("git", err.returncode, err.stderr) from err

    def __enter__(self) -> "CommitCheckout":
        branch = self._git("symbolic-ref", "--quiet", "--short", "HEAD", check=False)
        self._original = branch or self._git("rev-parse", "HEAD")
        self._git("checkout", "--quiet", "--detach", self.commit)
        return self

    def __exit__(self, exc_type, *_) -> None:
        if not self._original:
            return
        try:
            self._git("checkout", "--quiet", self._original)
        except ToolExecutionError:
            if exc_type is None:
                raise