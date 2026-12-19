import os
import re
import subprocess
from pathlib import Path

REMOTE_RE = re.compile(
    r"^(https://[\w.-]+/[\w.-]+/[\w.-]+?(\.git)?/?"
    r"|git@[\w.-]+:[\w.-]+/[\w.-]+?(\.git)?)$"
)


class RepositoryValidator:

    def is_valid(self, source: str) -> bool:
        """Validates whether the repository exists remotely or locally.

            Args:
                source: HTTPS URL, SSH URL or local path of the repository.

            Returns:
                bool"""
        if REMOTE_RE.match(source):
            try:
                return subprocess.run(
                    ["git", "ls-remote", "--heads", source],
                    capture_output=True,
                    env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
                    timeout=15,
                ).returncode == 0
            except subprocess.TimeoutExpired:
                return False
        return self.is_local(source)

    def is_local(self, path: str) -> bool:
        """Checks if the path contains a Git working tree.

            Args:
                path: local repository path.

            Returns:
                bool"""
        return (Path(path).expanduser() / ".git").exists()

    def commit_exists(self, path: Path, commit: str) -> bool:
        """Checks if the commit exists in the repository.

            Args:
                path: local repository path.
                commit: commit hash.

            Returns:
                bool"""
        if not commit or commit.startswith("-"):
            return False
        return subprocess.run(
            ["git", "-C", str(path), "cat-file", "-e", f"{commit}^{{commit}}"],
            capture_output=True,
        ).returncode == 0

    def is_ancestor(self, path: Path, start: str, end: str) -> bool:
        """Checks if the end commit comes after the start commit in the history.

            Args:
                path: local repository path.
                start: start commit hash.
                end: end commit hash.

            Returns:
                bool (False when both point to the same commit)"""
        if self._resolve(path, start) == self._resolve(path, end):
            return False
        return subprocess.run(
            ["git", "-C", str(path), "merge-base", "--is-ancestor", start, end],
            capture_output=True,
        ).returncode == 0

    def _resolve(self, path: Path, commit: str) -> str:
        """Returns the full hash of a commit."""
        return subprocess.run(
            ["git", "-C", str(path), "rev-parse", f"{commit}^{{commit}}"],
            capture_output=True,
            text=True,
        ).stdout.strip()
