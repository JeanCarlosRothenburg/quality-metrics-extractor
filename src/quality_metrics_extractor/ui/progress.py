from git import RemoteProgress
from rich.console import Console
from rich.progress import (BarColumn, DownloadColumn, Progress, TaskID,
                           TextColumn, TimeRemainingColumn, TransferSpeedColumn)

def download_progress(console: Console) -> Progress:
    """Progress bar for file downloads (size, speed, ETA)."""
    return Progress(
        TextColumn("[cyan]{task.description}"), BarColumn(), DownloadColumn(),
        TransferSpeedColumn(), TimeRemainingColumn(), console=console, transient=True,
    )

def git_progress(console: Console) -> Progress:
    """Progress bar for git clone/fetch stages."""
    return Progress(
        TextColumn("[cyan]{task.description}"), BarColumn(),
        TextColumn("{task.percentage:>3.0f}%"), console=console, transient=True,
    )

class GitProgress(RemoteProgress):
    """Forwards GitPython progress events to a rich task."""

    def __init__(self, progress: Progress, task: TaskID) -> None:
        super().__init__()
        self.progress, self.task = progress, task

    def update(self, op_code, cur_count, max_count=None, message="") -> None:
        stage = self._cur_line.split(":")[0].strip() if self._cur_line else "Working"
        self.progress.update(self.task, description=stage, completed=cur_count, total=max_count)