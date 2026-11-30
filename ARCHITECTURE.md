# Architecture

This document explains how the Python Requirements Updater toolkit is structured, how data flows through each script,
and which design decisions were made and why.

## Design Goals

1. **Self-contained scripts.** Every script is a single file with no imports from the other toolkit scripts. Any single
   file can be dropped into any project and run immediately. A small amount of shared logic (requirement-line parsing,
   PEP 503 name normalization) is intentionally duplicated per script to preserve this property.
2. **Standard-library first.** `ExportInstalledPackages.py`, `AuditRequirements.py`, `CompareRequirements.py`, and
   `RollbackRequirements.py` use only the standard library (`re`, `os`, `importlib.metadata`, `datetime`, `platform`).
   Only the updater needs the trusted, widely adopted `requests` library for its PyPI API calls.
3. **Graceful degradation everywhere.** Missing files, network failures, malformed lines, and unknown packages never
   abort a run and never destroy data. Every script either reports a friendly message or preserves the input untouched.
4. **Current-working-directory operation.** All paths are relative to where you run the script, matching the mental
   model of `pip freeze` and friends: `cd` into the project that owns the `requirements.txt`, then run the tool.

## Component Overview

```mermaid
graph TD
    subgraph ToolkitScripts
        U["UpdateRequirements.py<br/>(needs requests + internet)"]
        E["ExportInstalledPackages.py<br/>(stdlib, offline)"]
        A["AuditRequirements.py<br/>(stdlib, offline)"]
        C["CompareRequirements.py<br/>(stdlib, offline)"]
        RB["RollbackRequirements.py<br/>(stdlib, offline)"]
    end
    subgraph FileSystem
        R[("requirements.txt")]
        B[("requirements.txt.backup")]
        P[("requirements.txt.pre-rollback")]
        X[("Exports/InstalledPackages_TIMESTAMP.txt")]
    end
    PYPI[("PyPI JSON API<br/>pypi.org/pypi/&lt;pkg&gt;/json")]
    ENV[("Installed distributions<br/>importlib.metadata")]

    U -- "GET latest version" --> PYPI
    U -- "reads (original lines)" --> R
    U -- "writes backup before changes" --> B
    U -- "rewrites updated pins" --> R
    RB -- "reads backup" --> B
    RB -- "writes safety copy first" --> P
    RB -- "restores" --> R
    C -- "reads both files" --> R
    C -- "reads both files" --> B
    E -- "enumerates packages" --> ENV
    E -- "writes timestamped snapshot" --> X
    A -- "reads pins" --> R
    A -- "enumerates packages" --> ENV
```

## Module Responsibilities

| Script                       | Responsibility                                                                        | Writes                                              | Reads                                    |
|------------------------------|---------------------------------------------------------------------------------------|-----------------------------------------------------|------------------------------------------|
| `UpdateRequirements.py`      | Refresh exact `==` pins from PyPI, honoring a case-insensitive exclusion list         | `requirements.txt`, `requirements.txt.backup`       | `requirements.txt`, PyPI API             |
| `ExportInstalledPackages.py` | Snapshot the installed environment to an immutable, timestamped, sorted file          | `Exports/InstalledPackages_YYYY-MM-DD_HHMMSS.txt`   | `importlib.metadata`                     |
| `AuditRequirements.py`       | Classify every requirement as matched / mismatched / unpinned / missing / extra       | Nothing (console only)                              | `requirements.txt`, `importlib.metadata` |
| `CompareRequirements.py`     | Diff two requirements files into changed / only-in-first / only-in-second / unchanged | Nothing (console only)                              | Two requirements files                   |
| `RollbackRequirements.py`    | Restore `requirements.txt` from the updater's backup, guarded by a safety copy        | `requirements.txt`, `requirements.txt.pre-rollback` | `requirements.txt.backup`                |
| `agents/RunSmokeTests.py`    | Offline-safe integration tests for all five scripts in isolated temp sandboxes        | Temporary sandboxes (auto-cleaned)                  | All scripts                              |

## Key Algorithms and Decisions

### Requirement-line parsing (all scripts)

A line is classified by prefix first: blank lines, lines starting with `#` (comments), and lines starting with `-` (pip
options such as `--extra-index-url` or `-r`) are passed through untouched. Remaining lines are matched with
`^([a-zA-Z0-9._-]+)` to extract the package name, and `==\s*([^\s,;#]+)` to extract an exact pin when present. This is
deliberately conservative: anything the parser does not fully understand is preserved as-is.

### PEP 503 name normalization (new scripts)

Package names are normalized with `re.sub(r"[-_.]+", "-", name).lower()` before any comparison or dictionary lookup, so
`keras_tuner`, `keras-tuner`, and `Keras.Tuner` resolve to one identity. The original updater keeps its simpler
case-insensitive exclusion matching for backward compatibility; the newer scripts use full normalization because they
join data from two independent sources (file metadata and installed distributions).

### PyPI lookup strategy (updater)

Lookups are issued **only** for lines that pass every gate: not a comment/option, not excluded, and carrying an exact
`==` pin. This ordering means unpinned or protected entries never cost a network round-trip. Each request carries a
descriptive `User-Agent` header and a 30-second timeout; any exception or non-200 status preserves the original line.

### Timestamped, append-only exports

`ExportInstalledPackages.py` names snapshots `InstalledPackages_YYYY-MM-DD_HHMMSS.txt` inside `Exports/`. Two snapshots
taken seconds apart can never overwrite each other, the name is valid on Windows (no colons), and the leading header
comments (`# Generated:`, `# Python:`, `# Package count:`) are legal requirements-file comments, so a snapshot is
directly installable if renamed. Entries are deduplicated by normalized name and sorted case-insensitively to keep
successive snapshots diff-friendly.

### Reversible destructive operations

The updater writes `requirements.txt.backup` before rewriting `requirements.txt`. The rollback applies the same
principle to itself: before restoring, it writes `requirements.txt.pre-rollback` capturing the state it is about to
destroy. Net effect: any single toolkit action can be undone.

## Error-Handling Matrix

| Failure                                         | Behavior                                                                          |
|-------------------------------------------------|-----------------------------------------------------------------------------------|
| `requirements.txt` missing (updater)            | Python's `FileNotFoundError` propagates — the script's whole purpose is that file |
| Backup missing (rollback)                       | Friendly message with a hint to run the updater first; returns `False`            |
| Any file missing (audit, compare)               | Friendly message naming the file; returns `None`                                  |
| Network error / API error (updater)             | Original line preserved; run continues                                            |
| Malformed distribution metadata (export, audit) | The corrupted distribution is skipped; the run continues                          |
| Unparsable requirement line (all)               | Line preserved or ignored, never mangled                                          |

## Extension Points

- **Semantic-version-aware updates**: the pin-comparison in `UpdateRequirements.py`
  (`installedVersionString != latestAvailableVersion`) is the single place to add `packaging.version`-based
  compatibility checks.
- **Custom package indexes**: the endpoint construction `https://pypi.org/pypi/{package}/json` is a single
  constant-driven expression; pointing it at a private index mirror is a one-line change.
- **CI integration**: `AuditRequirements.py` and `CompareRequirements.py` return structured summary dictionaries (and
  print human-readable reports), so a wrapper can enforce policies (e.g., fail a build when `Missing` is non-empty).
  `agents/RunSmokeTests.py` already demonstrates the exit-code convention: zero means all checks passed.
