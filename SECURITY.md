# Security Policy

This document describes the security properties of the Python Requirements Updater toolkit and how to report
vulnerabilities.

## Supported Versions

| Version | Supported           |
|---------|---------------------|
| 1.1.0   | Yes                 |
| 1.0.0   | No (please upgrade) |

## Reporting a Vulnerability

Please do **not** open a public GitHub issue for security problems.

1. Use GitHub's **private vulnerability reporting** on the repository (Security tab → "Report a vulnerability"), or
2. Email the maintainer directly at [hmbala01@louisville.edu](mailto:hmbala01@louisville.edu) with the subject
   `Security: Python-Requirements-Updater`.

Please include a description of the issue, reproduction steps, and your assessment of impact. You will receive an
acknowledgment within a reasonable timeframe, and fixes for confirmed vulnerabilities will be listed
in [CHANGELOG.md](CHANGELOG.md) with credit to the reporter unless anonymity is requested.

## Security Properties of This Toolkit

- **No code execution from remote data.** The toolkit never `eval`s, `exec`s, or dynamically imports anything based on
  network responses. PyPI responses are parsed as JSON, and only the `info.version` string is written back into
  `requirements.txt`.
- **TLS-protected network calls.** The updater talks only to `https://pypi.org/pypi/<package>/json` over HTTPS, with a
  30-second timeout per request. The other four scripts make no network calls at all.
- **No telemetry or data collection.** Nothing is sent anywhere except read-only GET requests to the public PyPI API.
  The scripts do not collect, transmit, or store personal data. Package snapshots are written only to your local
  `Exports/` folder.
- **No secrets handling.** The toolkit reads and writes plain `requirements.txt` files. It never reads environment
  variables, credentials, or `.env` files.
- **Destructive operations are guarded.** Before overwriting `requirements.txt`, the updater writes
  `requirements.txt.backup`; before the rollback overwrites it again, it writes `requirements.txt.pre-rollback`. Every
  failure path (missing files, network errors, API errors, malformed lines) preserves the original file content.
- **Standard-library first.** The four utility scripts use only the Python standard library. The single third-party
  dependency (`requests`) is pinned in installation instructions and should be installed from trusted indexes.

## Supply-Chain Considerations for Users

This toolkit intentionally updates version pins; the responsibility for reviewing what gets installed remains with you:

- Review the changes after every run: `python CompareRequirements.py` shows exactly which pins moved.
- Keep fragile packages (CUDA builds, deep-learning frameworks) in the updater's exclusion list so specialized builds
  are never silently replaced.
- Snapshot your environment before major changes: `python ExportInstalledPackages.py`.
- Install updates in an isolated or staging environment first; see [DISCLAIMER.md](DISCLAIMER.md) for the limits of
  liability.
- Prefer HTTPS package indexes and verify any custom `--extra-index-url` entries you rely on; the updater queries the
  public PyPI API only.

## Scope

In scope: the five Python scripts in this repository, the smoke test runner in `agents/`, and the documentation. Out of
scope: vulnerabilities in Python itself, in the `requests` library, or in PyPI infrastructure — report those to the
respective upstream projects.
