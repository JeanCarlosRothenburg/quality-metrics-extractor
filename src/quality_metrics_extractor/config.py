from pathlib import Path

PACKAGE_DIR = Path(__file__).resolve().parent
ROOT_DIR = Path.cwd()
CACHE_DIR = ROOT_DIR / ".qme"
TOOLS_DIR = CACHE_DIR / "tools"
REPOSITORY_DIR = CACHE_DIR / "repo"
RESULTS_DIR = CACHE_DIR / "results"