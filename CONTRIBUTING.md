# Contributing to Python Requirements Updater

Thank you for considering a contribution! This document explains the development setup, the code style this project
follows, and the checklist every pull request must pass.

## Development Setup

1. Fork and clone the repository.
2. Use Python 3.8 or newer (3.8 is the minimum for `importlib.metadata`, used by the export and audit scripts).
3. Install the single runtime dependency:

```bash
pip install requests
```

4. Verify your environment by running the smoke test suite:

```bash
python agents/RunSmokeTests.py
```

All 43 checks must pass before and after your changes. The suite is offline-safe: it asserts outcomes that hold with or
without network access, so it runs reliably on any machine.

## Code Style (Required)

This project follows a strict, unusual-but-deliberate formatting convention. Every existing script obeys it, and
contributions must too:

1. **Names**: `camelCase` for variables and parameters; `CamelCase` for functions, classes, file names, constants, and
   dictionary keys.
2. **Conditionals**: every `if`/`elif` statement wraps its condition in parentheses — `if (something is None):`.
3. **Comments**: a descriptive comment sits above each logical executable statement or block, and **every comment ends
   with a period**.
4. **Strings**: double quotes (`"like this"`) everywhere except inside docstrings.
5. **Indentation**: two spaces per level.
6. **Self-containment**: scripts must not import each other. Shared helpers (line parsing, name normalization) are
   intentionally duplicated so any single file can be dropped into a user's project.
7. **Graceful degradation**: new failure modes (missing files, malformed input, network errors) must preserve input data
   and print a friendly message or return a sentinel (`None`/`False`) — never crash mid-write.

## Script Layout

Follow the layout used by every toolkit script:

```python
# Import the <purpose> module for <reason>.
import os

# Define the constant for the <purpose>.
SomeConstantName = "value"


# Define the function to <single responsibility>.
def DoOneThing(parameterName=None):
  # Fall back to the default when no argument was provided.
  if (parameterName is None):
    parameterName = SomeConstantName
  # ... implementation with one comment per logical block.


# Execute the main function when the script is run directly.
if __name__ == "__main__":
  # Run the tool with its default configuration.
  DoOneThing()
```

## Testing Your Changes

- Add or extend checks in `agents/RunSmokeTests.py` for any new behavior. The suite runs each script as a subprocess
  inside an isolated temporary sandbox, so tests cannot touch your real files.
- Keep assertions deterministic both offline and online: assert properties that hold in either case (for example, "the
  line still has a valid pin"), not specific remote version numbers.
- Run the full suite one final time before submitting; it exits non-zero on any failure.

## Pull Request Checklist

- [ ] `python agents/RunSmokeTests.py` passes all checks on my machine.
- [ ] New/changed behavior is covered by new or updated smoke checks.
- [ ] Code follows the style rules above (names, parentheses, comment periods, double quotes).
- [ ] Failure paths degrade gracefully and never destroy user data.
- [ ] `README.md`, `CHANGELOG.md` (under the appropriate Added/Changed/Fixed/Housekeeping heading), and
  `ARCHITECTURE.md` are updated when behavior changes.
- [ ] No secrets, tokens, or credentials are committed (`.env` files are git-ignored).

## Reporting Issues

- Include your Python version, operating system, and the exact command you ran.
- Paste the full console output and, when relevant, the `requirements.txt` lines involved.
- For security issues, do **not** open a public issue — follow [SECURITY.md](SECURITY.md) instead.

## Changelog Hygiene

When updating [CHANGELOG.md](CHANGELOG.md), keep entries deduplicated and correctly categorized: a feature appears once,
in the single most accurate category (`Added` for net-new capabilities, `Changed` for modified behavior, `Fixed` for bug
fixes, `Housekeeping` for internal refactors), version numbers and dates stay consistent with `CITATION.cff`, and
related fixes are consolidated into one entry with sub-bullets rather than scattered fragments.
