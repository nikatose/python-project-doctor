# Python Project Doctor

A small, read-only command-line tool that checks Python repositories for common setup and project-structure problems.

Python Project Doctor is designed to give developers a quick first-pass health check without requiring a hosted service or runtime dependencies.

## Features in v0.1.0

- Detects missing dependency or project configuration files.
- Checks for common local virtual-environment directories.
- Looks for a project README and `.gitignore`.
- Checks whether a `tests/` directory exists.
- Prints actionable findings in human-readable text or JSON.
- Supports strict mode for CI scripts.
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

Create a Markdown report suitable for an issue or pull request:

```bash
project-doctor . --format markdown
```

Use strict mode to return exit code `1` when warnings or errors are found:

```bash
project-doctor . --strict
```

Exit codes:

| Code | Meaning |
| --- | --- |
| `0` | Scan completed; strict-mode conditions were not triggered. |
| `1` | Strict mode found at least one warning or error. |
| `2` | The supplied path is missing or is not a directory. |

## Development

Run the test suite with the Python standard library:

```bash
python -m unittest discover -s tests -v
```

The GitHub Actions workflow tests Python 3.10–3.13.

## Current limitations

This is an early version. It checks a small set of common project conventions and does not install packages, execute project code, inspect network resources, or automatically change files. A missing local virtual environment is reported as informational because some projects intentionally use another environment manager or a centrally managed environment.

## Roadmap

- Parse `pyproject.toml` and validate declared Python version requirements.
- Detect dependency declaration inconsistencies.
- Add configurable checks and severity levels.
- Add richer JSON and Markdown reports.
- Introduce opt-in, reviewable fixes for safe issues.

## License

MIT
