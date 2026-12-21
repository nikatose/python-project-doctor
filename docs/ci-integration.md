# CI integration

Python Project Doctor can be used as a read-only check in a GitHub Actions workflow. It does not install dependencies for the inspected project or execute its code.

## Basic check

Add a step after checking out the repository and installing Python:

```yaml
- name: Install Python Project Doctor
  run: python -m pip install .

- name: Check project conventions
  run: project-doctor . --fail-on warning
```

The command returns:

- `0` when no finding reaches the selected severity threshold.
- `1` when at least one finding reaches the threshold.
- `2` when the project path is invalid or the CLI arguments are invalid.

Use `--fail-on error` to fail only on errors, or `--fail-on info` to fail on any finding. The existing `--strict` option is equivalent to `--fail-on warning`.

## Save a SARIF report as an artifact

SARIF output can be generated and stored with the workflow run:

```yaml
- name: Generate project diagnostics
  run: project-doctor . --format sarif > project-doctor.sarif

- name: Upload SARIF report artifact
  uses: actions/upload-artifact@v4
  with:
    name: project-doctor-sarif
    path: project-doctor.sarif
```

This keeps report generation separate from the policy check, so the SARIF file is still available even if a later threshold check fails.

## Optional code-scanning upload

If GitHub code scanning is enabled for the repository and the workflow has permission to upload security events, the SARIF file can also be sent to GitHub:

```yaml
permissions:
  contents: read
  security-events: write

steps:
  - name: Upload SARIF to GitHub code scanning
    uses: github/codeql-action/upload-sarif@v3
    with:
      sarif_file: project-doctor.sarif
```

Availability of code-scanning upload depends on the repository's GitHub plan and settings. Saving the SARIF file as a workflow artifact does not require this integration.

## Choosing an output format

- Use `text` for local terminal output.
- Use `json` or `json-summary` when another script needs structured data.
- Use `markdown` for a report that people can read in an issue or pull request.
- Use `sarif` for code-scanning workflows and SARIF-compatible tools.

All report formats inspect the same diagnostics. The selected output format does not change the scanner's read-only behavior.
