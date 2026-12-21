# Contributing

Thanks for helping improve Python Project Doctor.

## Development setup

The project supports Python 3.10 and newer. Clone the repository, create and
activate a virtual environment, then install the package in editable mode:

```bash
python -m pip install -e .
```

## Run the tests

The test suite uses Python's standard-library `unittest` module:

```bash
python -m unittest discover -s tests -v
```

Before opening a pull request, also check that the command-line entry point
starts correctly:

```bash
project-doctor --version
```

GitHub Actions runs the test suite on Python 3.10, 3.11, 3.12, and 3.13.

## Pull request guidelines

- Keep changes focused and explain the problem they solve.
- Add or update tests when changing behavior.
- Preserve the scanner's read-only behavior: it must not modify the inspected project.
- Do not add runtime dependencies without a clear need.
- Update the README when user-facing behavior or command-line options change.

A pull request should include a brief summary, the reason for the change, and
the test command(s) that were run.
