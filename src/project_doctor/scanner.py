"""Filesystem checks for common Python project setup issues."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10
    import tomli as tomllib


@dataclass(frozen=True)
class Diagnostic:
    """A single finding produced by the project scanner."""

    code: str
    severity: str
    message: str
    recommendation: str


DEPENDENCY_FILES = (
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    "Pipfile",
    "setup.py",
    "setup.cfg",
)
VENV_DIRECTORIES = (".venv", "venv", "env")


def scan_project(root: Path) -> list[Diagnostic]:
    """Inspect *root* and return actionable diagnostics.

    The scanner is read-only: it never creates, edits, or deletes project files.
    """
    root = Path(root).expanduser()

    if not root.exists():
        raise ValueError(f"Project path does not exist: {root}")
    if not root.is_dir():
        raise ValueError(f"Project path is not a directory: {root}")

    findings: list[Diagnostic] = []

    pyproject_path = root / "pyproject.toml"
    if pyproject_path.is_file():
        try:
            with pyproject_path.open("rb") as config_file:
                config = tomllib.load(config_file)
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            findings.append(
                Diagnostic(
                    code="PYPROJECT001",
                    severity="error",
                    message=f"The pyproject.toml file is not valid TOML: {exc}.",
                    recommendation=(
                        "Fix the TOML syntax in pyproject.toml and run the check again."
                    ),
                )
            )
        else:
            project = config.get("project")
            if project is not None:
                if not isinstance(project, dict):
                    findings.append(
                        Diagnostic(
                            code="PYPROJECT002",
                            severity="error",
                            message="The [project] metadata must be a TOML table.",
                            recommendation=(
                                "Replace the project value with a [project] table "
                                "containing valid PEP 621 metadata."
                            ),
                        )
                    )
                else:
                    name = project.get("name")
                    if not isinstance(name, str) or not name.strip():
                        findings.append(
                            Diagnostic(
                                code="PYPROJECT002",
                                severity="error",
                                message="The [project] table must define a non-empty string name.",
                                recommendation=(
                                    "Add a valid name = \"package-name\" entry to "
                                    "the [project] table."
                                ),
                            )
                        )

                    dynamic = project.get("dynamic", [])
                    version = project.get("version")
                    valid_dynamic = isinstance(dynamic, list) and all(
                        isinstance(field, str) for field in dynamic
                    )
                    version_is_dynamic = valid_dynamic and "version" in dynamic
                    version_is_valid = (
                        isinstance(version, str) and bool(version.strip())
                    )
                    if (
                        not valid_dynamic
                        or (version is None and not version_is_dynamic)
                        or (version is not None and not version_is_valid)
                        or (version is not None and version_is_dynamic)
                    ):
                        findings.append(
                            Diagnostic(
                                code="PYPROJECT003",
                                severity="error",
                                message=(
                                    "The [project] table must define a non-empty "
                                    "version string or declare version as dynamic, "
                                    "but not both."
                                ),
                                recommendation=(
                                    "Set version = \"0.1.0\" or include \"version\" "
                                    "in the dynamic array when a build backend "
                                    "provides it."
                                ),
                            )
                        )

    if not any((root / name).is_file() for name in DEPENDENCY_FILES):
        findings.append(
            Diagnostic(
                code="DEPENDENCIES001",
                severity="warning",
                message="No Python dependency or project configuration file was found.",
                recommendation=(
                    "Add a pyproject.toml or a requirements.txt file to document "
                    "the project's dependencies and setup."
                ),
            )
        )

    if not any((root / name).is_dir() for name in VENV_DIRECTORIES):
        findings.append(
            Diagnostic(
                code="ENVIRONMENT001",
                severity="info",
                message="No common virtual-environment directory was found.",
                recommendation=(
                    "If this project uses a virtual environment, create one locally "
                    "and keep it out of version control."
                ),
            )
        )

    if not any((root / name).is_file() for name in ("README.md", "README.rst", "README")):
        findings.append(
            Diagnostic(
                code="DOCS001",
                severity="warning",
                message="The project has no README file.",
                recommendation="Add a README with installation and usage instructions.",
            )
        )

    gitignore_path = root / ".gitignore"
    if not gitignore_path.is_file():
        findings.append(
            Diagnostic(
                code="GIT001",
                severity="warning",
                message="No .gitignore file was found.",
                recommendation=(
                    "Add a .gitignore that excludes virtual environments, bytecode, "
                    "test caches, and local secrets."
                ),
            )
        )
    else:
        try:
            gitignore_is_empty = not gitignore_path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeError):
            gitignore_is_empty = False

        if gitignore_is_empty:
            findings.append(
                Diagnostic(
                    code="GIT002",
                    severity="warning",
                    message="The .gitignore file is empty.",
                    recommendation=(
                        "Add ignore patterns for virtual environments, bytecode, "
                        "test caches, and local secrets."
                    ),
                )
            )

    tests_dir = root / "tests"
    if not tests_dir.is_dir():
        findings.append(
            Diagnostic(
                code="TESTS001",
                severity="warning",
                message="No tests directory was found.",
                recommendation="Add automated tests for the project's core behavior.",
            )
        )
    elif not any(tests_dir.rglob("test*.py")):
        findings.append(
            Diagnostic(
                code="TESTS002",
                severity="warning",
                message="The tests directory contains no files matching test*.py.",
                recommendation="Add discoverable Python test files, for example test_example.py.",
            )
        )

    return findings
