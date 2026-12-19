import subprocess
from pathlib import Path

<<<<<<< Updated upstream
class Main:

    def __init__(self):
        self.installer = installer or ToolInstaller()
        self.tools = dict[str, Path] = {}
        self.repository = None
        self.commit_range: tuple[str, str] | None = None
=======
from git.exc import GitCommandError
from rich.console import Console

from quality_metrics_extractor.repository.repository import RepositoryPrompt
from quality_metrics_extractor.tools.installer import ToolInstaller


class Main:

    def __init__(self) -> None:
        self.console = Console()
        self.tools: dict[str, Path] = {}
        self.repository: Path | None = None
        self.commit_range: tuple[str | None, str | None] = (None, None)
>>>>>>> Stashed changes

    def run(self) -> None:
        try:
            self.install_tools()
<<<<<<< Updated upstream
        except Exception as e:
            print(e)
=======
            self.select_repository()
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Cancelled.[/]")
        except (RuntimeError, OSError, subprocess.CalledProcessError, GitCommandError) as e:
            self.console.print(f"[red]✗[/] {e}")

    def install_tools(self) -> None:
        """Installs the metric extraction tools"""
        self.tools = ToolInstaller(self.console).ensure_all()

    def select_repository(self) -> None:
        """Asks for the repository and the commit range to analyze"""
        self.repository, *range_ = RepositoryPrompt(self.console).ask()
        self.commit_range = tuple(range_)


def main() -> None:
    Main().run()
>>>>>>> Stashed changes
