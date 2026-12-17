from pathlib import Path

class Main:

    def __init__(self):
        self.installer = installer or ToolInstaller()
        self.tools = dict[str, Path] = {}
        self.repository = None
        self.commit_range: tuple[str, str] | None = None

    def run(self) -> None:
        try:
            self.install_tools()
        except Exception as e:
            print(e)