# Diagnostic reference

Python Project Doctor reports findings with stable diagnostic codes. Each finding includes a severity, a short explanation, and a recommended next step.

## Project configuration

| Code | Severity | Meaning |
| --- | --- | --- |
| `DEPENDENCIES001` | warning | No recognized Python dependency or project configuration file was found. |
| `PYPROJECT001` | error | The existing `pyproject.toml` could not be parsed as valid TOML. |
| `PYPROJECT002` | error | The PEP 621 `[project]` table is missing a non-empty string name or is not a TOML table. |
| `PYPROJECT003` | error | The PEP 621 version is not a non-empty string, or is declared both statically and dynamically. |
| `PYPROJECT004` | error | The PEP 621 dependency or optional-dependency declarations have an invalid type or conflict with `dynamic`. |
| `PYPROJECT005` | error | The PEP 621 `requires-python` field is not a non-empty string or conflicts with `dynamic`. |\n| `PYPROJECT006` | error | The PEP 621 `dynamic` field is not an array of strings. |\n| `PYPROJECT006` | error | The PEP 621 `dynamic` field is not an array of strings. |

The PEP 621 checks run only when a `[project]` table is present. Tool-only `pyproject.toml` files and legacy projects without this table are not required to define PEP 621 metadata. A version may be supplied statically or declared in the `dynamic` array. These checks validate basic field types and declaration shape, not the full PEP 621 metadata rules. The project name and version are checked for non-empty string values, but their complete naming and PEP 440 version syntax are not validated. Dependency and optional-dependency entries are checked as non-empty strings in arrays, but their PEP 508 requirement syntax is not parsed. When present, `requires-python` must be a non-empty string; its PEP 440 version-specifier syntax is not validated.

## Local environment

| Code | Severity | Meaning |
| --- | --- | --- |
| `ENVIRONMENT001` | info | No `.venv`, `venv`, or `env` directory was found. This is informational because a project may use another environment manager. |

## Documentation and Git

| Code | Severity | Meaning |
| --- | --- | --- |
| `DOCS001` | warning | No supported README filename was found. |
| `DOCS002` | warning | A supported README file exists but is empty or contains only whitespace. |
| `GIT001` | warning | No `.gitignore` file was found. |
| `GIT002` | warning | A `.gitignore` file exists but is empty or contains only whitespace. |
| `GIT003` | warning | The `.gitignore` file could not be read as UTF-8 or because of a filesystem error. |

## Tests

| Code | Severity | Meaning |
| --- | --- | --- |
| `TESTS001` | warning | No `tests/` directory was found. |
| `TESTS002` | warning | The `tests/` directory contains no files matching `test*.py`. |

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Scan completed without a finding meeting the selected failure threshold. |
| `1` | A finding met the threshold selected by `--fail-on`, or `--strict` found a warning or error. |
| `2` | The supplied path is invalid, report output could not be written, or CLI arguments are invalid. |

The scanner is read-only. It does not install dependencies, execute code from the inspected project, access the network, or modify project files.
