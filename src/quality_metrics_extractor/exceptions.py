class ToolExecutionError(Exception):
    """Raised when an external tool exits with an error."""

    def __init__(self, tool: str, returncode: int, stderr: str) -> None:
        self.tool = tool
        self.returncode = returncode
        self.stderr = stderr
        super().__init__(f"{tool} failed (code {returncode}): {stderr.strip()[:300]}")