from dataclasses import dataclass
from pathlib import Path

from quality_metrics_extractor.analysis.runners.base import ToolRunner
from quality_metrics_extractor.exceptions import ToolExecutionError

@dataclass(frozen=True)
class BuildTool:
    name: str
    args: list[str]
    class_dir: str

MAVEN_ARGS = [
    "-q", "-B", "clean", "compile",
    "-Dmaven.test.skip=true", "-Dmaven.javadoc.skip=true",
    "-Drat.skip=true", "-Dcheckstyle.skip=true", "-Denforcer.skip=true",
]
GRADLE_ARGS = ["-q", "--no-daemon", "clean", "classes"]

MAVEN = BuildTool("maven", MAVEN_ARGS, "target/classes")
GRADLE = BuildTool("gradle", GRADLE_ARGS, "build/classes/java/main")

BUILD_FILES = [
    ("mvnw", MAVEN, ["sh", "mvnw"]),
    ("pom.xml", MAVEN, ["mvn"]),
    ("gradlew", GRADLE, ["sh", "gradlew"]),
    ("build.gradle", GRADLE, ["gradle"]),
    ("build.gradle.kts", GRADLE, ["gradle"]),
]


class Builder(ToolRunner):

    name = "build"

    def build(self, repo_path: Path) ->list[Path]:
        """Compiles the project and returns the folders with compiled classes.

        Returns an empty list when there is no Maven or Gradle build."""
        tool, command = self._detect(repo_path)
        if tool is None:
            return []
        self.name = tool.name
        self._run([*command, *tool.args], cwd=repo_path)
        return [
            path for path in repo_path.rglob(tool.class_dir)
            if path.is_dir() and next(path.rglob("*.class"), None)
            
        ]

    def _detect(self, repo_path: Path) -> tuple[BuildTool | None, list[str]] | None:
        for filename, tool, command in BUILD_FILES:
            if (repo_path / filename).exists():
                return tool, command
        return None, []

    def clean(self, repo_path: Path) -> None:
        """Removes the build output so CK does not read it in the next commit."""
        tool, command = self._detect(repo_path)
        if tool is None:
            return
        self.name = tool.name
        quiet = ["-q", "-B"] if tool is MAVEN else ["-q", "--no-daemon"]
        try:
            self._run([*command, *quiet, "clean"], cwd=repo_path)
        except ToolExecutionError:
            pass