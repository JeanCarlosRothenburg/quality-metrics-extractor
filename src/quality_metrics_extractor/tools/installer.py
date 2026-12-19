import hashlib
import json
import re
import shutil
import subprocess
import urllib.request
from pathlib import Path

from rich.console import Console

from quality_metrics_extractor.config import PACKAGE_DIR, TOOLS_DIR
from quality_metrics_extractor.ui.progress import download_progress

CONFIG = json.loads((PACKAGE_DIR / "tools.json").read_text())


class ToolInstaller:

    def __init__(self, console: Console) -> None:
        self.console = console

    def ensure_all(self) -> dict[str, Path]:
        """Checks Java and installs the missing tools.

            Returns:
                dict with the tool name and its jar/classpath path"""
        self.check_java()
        paths = {}
        for name, tool in CONFIG["tools"].items():
            folder = TOOLS_DIR / name / tool["version"]
            path = folder / (tool.get("jar") or tool["classpath"].removesuffix("/*")).format(**tool)
            if not path.exists():
                self.install(tool, folder)
            paths[name] = path
        return paths

    def check_java(self) -> None:
        """Checks if Java is installed with at least the version in tools.json"""
        min_version = CONFIG["java_min_version"]
        try:
            result = subprocess.run(["java", "-version"], capture_output=True, text=True)
        except FileNotFoundError as err:
            raise RuntimeError(f"Java {min_version}+ not found in PATH.") from err

        match = re.search(r'version "(\d+)(?:\.(\d+))?', result.stderr)
        if not match:
            raise RuntimeError("Could not detect the Java version.")

        major = int(match.group(1))
        if major == 1 and match.group(2):  # old format, e.g. "1.8.0"
            major = int(match.group(2))
        if major < min_version:
            raise RuntimeError(f"Java {min_version}+ is required (found {major}).")

    def install(self, tool: dict, folder: Path) -> None:
        """Installs the tools for metric extraction"""
        self.console.print(f"[bold cyan]Installing {tool['name']} {tool['version']}[/]")
        url = tool["url"].format(**tool)
        file = folder / url.rsplit("/", 1)[-1]
        partial = file.with_name(file.name + ".part")
        folder.mkdir(parents=True, exist_ok=True)

        with download_progress(self.console) as progress:
            task = progress.add_task(f"Downloading {tool['name']}", total=None)
            urllib.request.urlretrieve(
                url, partial,
                reporthook=lambda b, bs, total: progress.update(
                task, total=total if total > 0 else None, completed=b * bs),
            )

        if hashlib.sha256(partial.read_bytes()).hexdigest() != tool["sha256"]:
            partial.unlink()
            raise RuntimeError(f"Checksum verification failed: {file.name}")
        partial.rename(file)

        if tool["type"] != "jar":
            shutil.unpack_archive(file, folder)
            file.unlink()
        self.console.print(f"[green]✓[/] {tool['name']} successfully installed")
