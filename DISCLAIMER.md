# Disclaimer

**Last updated: 2026-11-30.** This disclaimer governs your use of the Python Requirements Updater toolkit. By using any
script in this repository you accept the terms below. It supplements, and does not replace, the [MIT License](LICENSE).

## No Warranty

The software is provided "as is", without warranty of any kind, express or implied, including but not limited to the
warranties of merchantability, fitness for a particular purpose, and non-infringement. The author and copyright holders
make no representation that the software will be error-free, uninterrupted, secure, or suitable for any particular
purpose.

## Limitation of Liability

To the maximum extent permitted by applicable law, in no event shall the author or copyright holders be liable for any
claim, damages, or other liability — including direct, indirect, incidental, special, exemplary, or consequential
damages, loss of data, loss of profits, or business interruption — arising from, out of, or in connection with the
software or its use, even if advised of the possibility of such damages. You use the toolkit entirely at your own risk.

## Usage Terms

- **Dependency updates can break your environment.** The updater rewrites version pins in `requirements.txt`. Newer
  package versions may change APIs, drop support for your Python version, alter default behavior, or introduce
  incompatibilities with other dependencies. A newer version number is not a guarantee of compatibility.
- **Always test before adopting changes.** Review changes with `python CompareRequirements.py`, keep fragile packages on
  the exclusion list, and validate updates in an isolated environment (virtual environment, container, or staging
  system) before deploying anywhere that matters.
- **Backups are local and single-generation.** The updater writes `requirements.txt.backup` and the rollback writes
  `requirements.txt.pre-rollback`. Each run overwrites the previous generation of those files. They are a convenience,
  not a version-control system — commit your `requirements.txt` to version control.
- **The tool does not install anything.** No script in this toolkit installs, upgrades, or removes packages from your
  environment. Only you (via `pip install -r requirements.txt` or similar) can do that, and you remain responsible for
  what you install.

## Data Privacy

- The four utility scripts (`ExportInstalledPackages.py`, `AuditRequirements.py`, `CompareRequirements.py`,
  `RollbackRequirements.py`) perform **no network activity at all**.
- `UpdateRequirements.py` sends read-only HTTPS `GET` requests to the public PyPI JSON API
  (`https://pypi.org/pypi/<package>/json`). The only data transmitted is the package name being queried, as part of the
  request URL. No personal data, telemetry, usage statistics, or file contents are collected, transmitted, or shared.
- Package snapshots are written only to your local `Exports/` directory. If you commit or share those files, you are
  responsible for the information they contain (package lists can reveal details of your environment).

## AI-Generated Code Notice

Parts of this toolkit (including documentation and utility scripts added in version 1.1.0) were produced with the
assistance of AI coding tools and were subsequently reviewed and tested by the author (see `agents/RunSmokeTests.py` for
the automated checks). AI-generated code may contain errors, oversights, or edge cases not covered by the test suite.
You are encouraged to review the code yourself — every script is deliberately short, dependency-light, and readable —
and not to assume fitness for any critical purpose without independent verification.

## Domain-Specific Warnings

- **Machine-learning and GPU stacks**: packages such as `torch`, `tensorflow`, `keras`, and `numpy` frequently require
  matched versions, specific CUDA builds (e.g., `+cu128` local version tags), and compatible drivers. The default
  exclusion list protects the most common ones; extend it for your stack. The updater's PyPI lookups do not understand
  custom-index or local-version builds and may otherwise strip such tags.
- **Reproducible builds**: automatically moving every pin to the absolute latest version trades reproducibility for
  freshness. If you need reproducibility, keep pins under version control and treat updater output as a proposal, not an
  obligation.
- **Private and custom indexes**: the updater queries the public PyPI API only. Packages resolved from
  `--extra-index-url` sources or private mirrors may be unknown to PyPI; such lines are preserved untouched, which the
  audit and comparison tools can help you verify.

## External Services

The toolkit depends on the availability and correctness of the public PyPI JSON API. Outages, rate limiting, or stale
metadata on PyPI's side can affect updater results. Network failures leave your `requirements.txt` unchanged but may
mean an update run is incomplete; re-run the updater when connectivity is restored and verify with
`python AuditRequirements.py`.

## Contact

Questions about this disclaimer can be directed to [hmbala01@louisville.edu](mailto:hmbala01@louisville.edu).
