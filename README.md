# Python Project Doctor

A small, read-only command-line tool that checks Python repositories for common setup and project-structure problems.

Python Project Doctor is designed to give developers a quick first-pass health check without requiring a hosted service or runtime dependencies.

## Features in v0.1.0

- Detects missing dependency or project configuration files.
- Checks for common local virtual-environment directories.
- Looks for a project README and `.gitignore`.
- Checks whether a `tests/` directory exists.
- Validates basic PEP 621 project metadata in `pyproject.toml`.
- Prints actionable findings in text, JSON, JSON summary, Markdown, or SARIF.
- Supports configurable severity thresholds for CI scripts.
- Never modifies the inspected project.

## Requirements

- Python 3.10 or newer.

## Installation

Install from a local clone:

```bash
python -m pip install .
```

## Usage

Run the checks in the current directory:

```bash
project-doctor
```

Inspect a different project:

```bash
project-doctor /path/to/project
```

Print machine-readable JSON:

```bash
project-doctor . --format json
```

Print a JSON summary with severity totals:

```bash
project-doctor . --format json-summary
```

Create a Markdown report suitable for an issue or pull request:

```bash
project-doctor . --format markdown
```

Create a SARIF 2.1.0 report for code-scanning integrations:

```bash
project-doctor . --format sarif
```

Choose which severity should make a CI command fail:

```bash
project-doctor . --fail-on error
project-doctor . --fail-on warning
project-doctor . --fail-on info
```

The existing `--strict` flag remains equivalent to `--fail-on warning`. The two options cannot be combined.

Exit codes:

| Code | Meaning |
| --- | --- |
| `0` | Scan completed; the selected failure threshold was not reached. |
| `1` | A finding met the selected failure threshold. |
| `2` | The supplied path is missing or is not a directory, or CLI arguments are invalid. |

## Development

Run the test suite with the Python standard library:

```bash
python -m unittest discover -s tests -v
```

The GitHub Actions workflow tests Python 3.10–3.13 on Ubuntu and Windows.

## Current limitations

This is an early version. It checks a small set of common project conventions and does not install packages, execute project code, inspect network resources, or automatically change files. A missing local virtual environment is reported as informational because some projects intentionally use another environment manager or a centrally managed environment.

## Roadmap

- Detect dependency declaration inconsistencies.
- Add configurable checks and severity levels.
- Introduce opt-in, reviewable fixes for safe issues.

## License

MIT
