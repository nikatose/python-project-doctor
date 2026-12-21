# Python Project Doctor

A small, read-only command-line tool that checks Python repositories for common setup and project-structure problems.

Python Project Doctor is designed to give developers a quick first-pass health check without requiring a hosted service or runtime dependencies.

## Features in v0.1.0

- Detects missing dependency or project configuration files.
- Checks for common local virtual-environment directories.
- Looks for a project README and `.gitignore`.
- Checks whether a `tests/` directory exists.
- Checks basic PEP 621 metadata field types and declaration shape; it does not fully validate PEP 440 or PEP 508 syntax.
- Prints actionable findings in text, JSON, JSON summary, Markdown, or SARIF.
- Saves reports to a file with `--output`.
- Supports configurable severity thresholds for CI scripts.
- Never modifies the inspected project unless an explicit report output path is supplied.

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

Choose an output format:

```bash
project-doctor . --format json
project-doctor . --format json-summary
project-doctor . --format markdown
project-doctor . --format sarif
```

Save a report instead of printing it:

```bash
project-doctor . --format json --output report.json
project-doctor . --format sarif --output project-doctor.sarif
```

The output directory must already exist. The report is written as UTF-8; the command does not create parent directories.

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
| `2` | The supplied path is invalid, report output failed, or CLI arguments are invalid. |

## Development

Run the test suite with the Python standard library:

```bash
python -m unittest discover -s tests -v
```

The GitHub Actions workflow tests Python 3.10–3.13 on Ubuntu and Windows.

## Current limitations

This is an early version. It checks a small set of common project conventions and does not install packages, execute project code, inspect network resources, or automatically fix findings. A missing local virtual environment is reported as informational because some projects intentionally use another environment manager or a centrally managed environment.

## License

MIT
