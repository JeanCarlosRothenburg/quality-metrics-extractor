from pathlib import Path
import json
import urllib.request
import hashlib
import shutil
from rich import print
from rich.console import Console

PACKAGE_DIR = Path(__file__).resolve().parents[1]
ROOT_DIR = Path(__file__).resolve().parents[3]
CONFIG = json.loads((PACKAGE_DIR / "tools.json").read_text())
TOOLS_DIR = ROOT_DIR / ".tools"

class ToolInstaller:
    def ensure_all(self) -> dict[str, Path]:
        paths = {}
        for name, tool in CONFIG["tools"].items():
            folder = TOOLS_DIR / name / tool["version"]
            path = folder / (tool.get("jar") or tool["classpath"].removesuffix("/*")).format(**tool)
            if not path.exists():
                self.install(tool, folder)
            paths[name] = path
        return paths

    def install(self, tool: dict, folder: Path) -> None:
        print(f"[bold cyan]Installing {tool["name"]} {tool["version"]}[/]")
        url = tool["url"].format(**tool)
        file = folder/url.rsplit("/", 1)[-1]
        folder.mkdir(parents=True, exist_ok=True)
        console = Console()
        with console.status(f"Downloading {tool['name']}..."):
            urllib.request.urlretrieve(url, file)

        if hashlib.sha256(file.read_bytes()).hexdigest() != tool["sha256"]:
            file.unlink()
            raise RuntimeError(f"[bold red]✗ Checksum verification failed: {file.name}[/]")

        if tool["type"] != "jar":
            shutil.unpack_archive(file, folder)
            file.unlink()
        print(f"[green]✓  {tool['name']} succefully installed[/]")