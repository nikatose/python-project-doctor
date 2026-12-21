"""Filesystem checks for common Python project setup issues."""

from __future__ import annotations

from dataclasses import dataclass
import os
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
IGNORED_TEST_DISCOVERY_DIRECTORIES = frozenset(
    {
        ".git",
        ".mypy_cache",
        ".nox",
        ".pytest_cache",
        ".ruff_cache",
        ".tox",
        ".venv",
        "__pycache__",
        "build",
        "dist",
        "env",
        "node_modules",
        "venv",
    }
)


def _has_discoverable_test_file(tests_dir: Path) -> bool:
    """Find test*.py files without descending into generated or environment folders."""
    for current_dir, directory_names, file_names in os.walk(tests_dir):
        directory_names[:] = [
            name
            for name in directory_names
            if name not in IGNORED_TEST_DISCOVERY_DIRECTORIES
        ]
        if any(name.startswith("test") and name.endswith(".py") for name in file_names):
            return True
    return False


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
                    if not valid_dynamic:
                        findings.append(
                            Diagnostic(
                                code="PYPROJECT006",
                                severity="error",
                                message="The [project] dynamic field must be an array of strings.",
                                recommendation=(
                                    "Set dynamic to an array of metadata field names, "
                                    "for example dynamic = [\"version\"]."
                                ),
                            )
                        )
                    version_is_dynamic = valid_dynamic and "version" in dynamic
                    version_is_valid = (
                        isinstance(version, str) and bool(version.strip())
                    )
                    if (
                        (version is not None and not version_is_valid)
                        or (version is not None and version_is_dynamic)
                    ):
                        findings.append(
                            Diagnostic(
                                code="PYPROJECT003",
                                severity="error",
                                message=(
                                    "The [project] version must be a non-empty "
                                    "string and must not also be listed as dynamic."
                                ),
                                recommendation=(
                                    "Use a non-empty version string, or remove the "
                                    "static version when declaring it as dynamic."
                                ),
                            )
                        )

                    dependencies = project.get("dependencies", [])
                    optional_dependencies = project.get("optional-dependencies", {})
                    dependency_fields_valid = (
                        isinstance(dependencies, list)
                        and all(
                            isinstance(item, str) and bool(item.strip())
                            for item in dependencies
                        )
                        and isinstance(optional_dependencies, dict)
                        and all(
                            isinstance(group, str)
                            and bool(group.strip())
                            and isinstance(requirements, list)
                            and all(
                                isinstance(item, str) and bool(item.strip())
                                for item in requirements
                            )
                            for group, requirements in optional_dependencies.items()
                        )
                    )
                    dependencies_are_dynamic = (
                        valid_dynamic
                        and (
                            ("dependencies" in dynamic and "dependencies" in project)
                            or (
                                "optional-dependencies" in dynamic
                                and "optional-dependencies" in project
                            )
                        )
                    )
                    if not dependency_fields_valid or dependencies_are_dynamic:
                        findings.append(
                            Diagnostic(
                                code="PYPROJECT004",
                                severity="error",
                                message=(
                                    "The [project] dependency declarations must use "
                                    "non-empty strings in arrays and named "
                                    "optional-dependency groups."
                                ),
                                recommendation=(
                                    "Use dependencies = [\"package>=1\"] and "
                                    "[project.optional-dependencies] groups containing "
                                    "arrays of requirement strings. Do not declare a "
                                    "field as both static and dynamic."
                                ),
                            )
                        )

                    requires_python = project.get("requires-python")
                    requires_python_is_valid = (
                        requires_python is None
                        or (
                            isinstance(requires_python, str)
                            and bool(requires_python.strip())
                        )
                    )
                    requires_python_is_dynamic = (
                        valid_dynamic
                        and "requires-python" in dynamic
                        and "requires-python" in project
                    )
                    if (
                        not requires_python_is_valid
                        or requires_python_is_dynamic
                    ):
                        findings.append(
                            Diagnostic(
                                code="PYPROJECT005",
                                severity="error",
                                message=(
                                    "The [project] requires-python field must be a "
                                    "non-empty string and must not also be listed as dynamic."
                                ),
                                recommendation=(
                                    "Set requires-python to a non-empty string such as "
                                    "\">=3.10\", or remove the static field when "
                                    "declaring it as dynamic."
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

    readme_paths = [
        root / name for name in ("README.md", "README.rst", "README")
        if (root / name).is_file()
    ]
    if not readme_paths:
        findings.append(
            Diagnostic(
                code="DOCS001",
                severity="warning",
                message="The project has no README file.",
                recommendation="Add a README with installation and usage instructions.",
            )
        )
    else:
        readme_contents = []
        readmes_readable = True
        for readme_path in readme_paths:
            try:
                readme_contents.append(readme_path.read_bytes())
            except OSError:
                readmes_readable = False
                break
        if readmes_readable and not any(content.strip() for content in readme_contents):
            findings.append(
                Diagnostic(
                    code="DOCS002",
                    severity="warning",
                    message="The project README file is empty or contains only whitespace.",
                    recommendation=(
                        "Add useful project information, such as its purpose, "
                        "installation steps, and basic usage."
                    ),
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
        except (OSError, UnicodeError) as exc:
            findings.append(
                Diagnostic(
                    code="GIT003",
                    severity="warning",
                    message=f"The .gitignore file could not be read: {exc}.",
                    recommendation=(
                        "Make sure .gitignore is readable and saved as UTF-8, "
                        "then run the check again."
                    ),
                )
            )
        else:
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
    elif not _has_discoverable_test_file(tests_dir):
        findings.append(
            Diagnostic(
                code="TESTS002",
                severity="warning",
                message="The tests directory contains no files matching test*.py.",
                recommendation="Add discoverable Python test files, for example test_example.py.",
            )
        )

    return findings
