# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-11-30

### Added

- **Requirements toolkit expansion**: four new self-contained scripts that complete the dependency-management lifecycle.
    - `ExportInstalledPackages.py`: gathers every package installed in the current environment and exports a sorted,
      deduplicated, timestamped snapshot (`Exports/InstalledPackages_YYYY-MM-DD_HHMMSS.txt`) with a metadata header
      (generation time, Python version, package count).
    - `AuditRequirements.py`: read-only drift report that compares the installed environment against `requirements.txt`
      and classifies every entry as matched, mismatched, unpinned, missing, or extra.
    - `CompareRequirements.py`: structured diff between two requirements files (defaults to `requirements.txt` vs
      `requirements.txt.backup`) reporting changed pins, only-in-first, only-in-second, and unchanged entries.
    - `RollbackRequirements.py`: one-command restore of `requirements.txt` from the updater's backup, guarded by a
      `requirements.txt.pre-rollback` safety copy so the rollback itself is reversible.
- **Documentation suite**: `SECURITY.md`, `ARCHITECTURE.md`, `ATTRIBUTION.md`, `CONTRIBUTING.md`, `DISCLAIMER.md`,
  `NOTICE`, `COPYRIGHT`, and `CITATION.cff` were added, and `README.md` was comprehensively rewritten to document the
  full toolkit.
- **Smoke test suite**: `agents/RunSmokeTests.py` runs 43 offline-safe checks that exercise all five scripts (including
  in-process exclusion behavior and missing-file edge cases) in isolated temporary sandboxes; `agents/` is tracked via
  `.gitkeep` per the project's agent-workspace convention.

### Changed

- **BREAKING**: `Script.py` was renamed to `UpdateRequirements.py` to describe its purpose and match the toolkit naming
  convention.
    - Command line: `python Script.py` becomes `python UpdateRequirements.py`.
    - Programmatic imports: `from Script import CheckAndUpdateRequirements` becomes
      `from UpdateRequirements import CheckAndUpdateRequirements`.
- The updater now skips the PyPI lookup entirely for lines that cannot be updated — blank lines, comments, pip options
  such as `--extra-index-url`, unpinned entries, and entries without an exact `==` pin — producing identical output
  files with significantly fewer network requests.
- HTTP requests to the PyPI JSON API now send a descriptive `User-Agent` header identifying the tool, as expected of
  well-behaved API consumers.

### Fixed

- PyPI requests now time out after 30 seconds instead of hanging indefinitely on stalled connections; the affected
  requirement line is preserved untouched, matching the updater's graceful-degradation behavior for all other network
  failures.

### Housekeeping

- The exclusion list is normalized once per run instead of once per requirement line (minor performance cleanup with no
  observable behavior change).
- `.gitignore` now also excludes IDE folders (`.idea/`, `.vscode/`), virtual environments (`.venv/`, `venv/`, `env/`),
  environment secret files (`.env`, `.env.*`), Python test caches, and the toolkit's runtime artifacts (`Exports/`,
  `requirements.txt.pre-rollback`).

## [1.0.0] - 2026-05-22

### Added

- Initial release: `Script.py` scans `requirements.txt`, queries the official PyPI JSON API for the latest version of
  each exactly pinned package, rewrites outdated pins, respects a configurable case-insensitive exclusion list, and
  writes a `requirements.txt.backup` copy of the original file before any change.
- Graceful degradation for every failure mode: network errors and unexpected API responses leave the affected
  requirement line untouched.
- Example `requirements.txt` demonstrating real-world usage with pinned, unpinned, wildcard, and custom-index entries.
- `README.md` with quick start, customization guide, FAQ, and troubleshooting table, and an MIT `LICENSE`.
