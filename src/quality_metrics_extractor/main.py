from pathlib import Path

from quality_metrics_extractor.tools.installer import ToolInstaller

class Main:

    def __init__(self):
        self.tools: dict[str, Path] = {}
        self.repository = None
        self.commit_range: tuple[str, str] | None = None

    def run(self) -> None:
        try:
            self.install_tools()
        except Exception as e:
            print(e)

    def install_tools(self):
        """Installs the metric extraction tools"""
        ToolInstaller().ensure_all()

def main() -> None:
    Main().run()