from pathlib import Path
import subprocess

from quality_metrics_extractor.exceptions import ToolExecutionError


class ToolRunner:

    name: str

    def _run(self, args: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
        try:
            return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True)
        except subprocess.CalledProcessError as err:
            raise ToolExecutionError(self.name, err.returncode, err.stderr.strip() or err.stdout) from err