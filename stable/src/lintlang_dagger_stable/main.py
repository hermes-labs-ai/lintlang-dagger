"""LintLang module for stable Dagger 0.x clients."""

import dagger
from dagger import dag, function, object_type


@object_type
class Lintlang:
    """Run the released LintLang CLI in a Dagger container."""

    @function
    async def scan(
        self,
        source: dagger.Directory,
        path: str = "AGENTS.md",
        version: str = "0.10.0",
    ) -> str:
        """Return a JSON report for one path in the supplied source directory."""
        return await (
            dag.container()
            .from_("python:3.14-slim")
            .with_exec(
                [
                    "python",
                    "-m",
                    "pip",
                    "install",
                    "--disable-pip-version-check",
                    "--no-cache-dir",
                    f"lintlang=={version}",
                ]
            )
            .with_directory("/workspace", source)
            .with_workdir("/workspace")
            .with_exec(["lintlang", "scan", "--format", "json", "--", path])
            .stdout()
        )

    @function
    async def gate(
        self,
        source: dagger.Directory,
        path: str = "AGENTS.md",
        fail_on: str = "fail",
        version: str = "0.10.0",
    ) -> str:
        """Return the report and fail the call at the selected severity threshold."""
        return await (
            dag.container()
            .from_("python:3.14-slim")
            .with_exec(
                [
                    "python",
                    "-m",
                    "pip",
                    "install",
                    "--disable-pip-version-check",
                    "--no-cache-dir",
                    f"lintlang=={version}",
                ]
            )
            .with_directory("/workspace", source)
            .with_workdir("/workspace")
            .with_exec(
                [
                    "lintlang",
                    "scan",
                    "--format",
                    "json",
                    "--fail-on",
                    fail_on,
                    "--",
                    path,
                ]
            )
            .stdout()
        )
