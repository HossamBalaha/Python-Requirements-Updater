# 🔄 Python Requirements Updater

> ✨ A zero-hassle toolkit of five focused scripts that update, audit, compare, roll back, and export your Python
> dependencies!

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![PyPI](https://img.shields.io/badge/PyPI-5%20scripts-orange)
![Version](https://img.shields.io/badge/Version-1.1.0-blueviolet)
![License](https://img.shields.io/badge/License-MIT-green)
![Dependencies](https://img.shields.io/badge/Dependencies-1%20required-yellow)
![Tests](https://img.shields.io/badge/Smoke%20tests-43%20checks-brightgreen)
![GitHub](https://img.shields.io/badge/GitHub-Open%20Source-blueviolet)

---

## 📚 Table of Contents

- [📦 The Toolbox](#-the-toolbox)
- [🛠️ What You Need](#️-what-you-need)
- [🚀 Quick Start](#-quick-start)
- [⚙️ How to Customize](#️-how-to-customize)
- [🔧 Function Reference](#-function-reference)
- [🗂️ Project Structure](#️-project-structure)
- [🔍 How It Works](#-how-it-works)
- [❓ Frequently Asked Questions](#-frequently-asked-questions)
- [🐛 Troubleshooting](#-troubleshooting)
- [🤝 Contributing](#-contributing)
- [⚖️ Legal](#️-legal)
- [👤 About the Author](#-about-the-author)

---

## 📦 The Toolbox

The project started as a single script that refreshes your `requirements.txt` from PyPI. It is now a small toolkit where
every script does one job well:

| Script                       | What It Does                                                                   | Needs Internet | Extra Dependencies |
|------------------------------|--------------------------------------------------------------------------------|----------------|--------------------|
| `UpdateRequirements.py`      | 🔄 Updates pinned packages in `requirements.txt` to their latest PyPI versions | ✅ Yes         | `requests`         |
| `ExportInstalledPackages.py` | 📸 Snapshots every installed package to a timestamped file in `Exports/`       | ❌ No          | None               |
| `AuditRequirements.py`       | 🔎 Compares your environment against `requirements.txt` (drift report)         | ❌ No          | None               |
| `CompareRequirements.py`     | 🆚 Diffs two requirements files (e.g., current vs backup)                      | ❌ No          | None               |
| `RollbackRequirements.py`    | ⏪ Restores `requirements.txt` from the backup the updater creates             | ❌ No          | None               |

> 💡 **Design promise**: every script is fully self-contained. Copy any single file into any project and it just works —
> no package installation, no imports between toolkit scripts. Only the updater needs the `requests` library.

---

## 🛠️ What You Need

| Requirement           | How to Check        | How to Install                                       | Needed By                    |
|-----------------------|---------------------|------------------------------------------------------|------------------------------|
| 🐍 Python 3.8+        | `python --version`  | [Download Python](https://www.python.org/downloads/) | All scripts (see note below) |
| 📦 `requests` library | `pip show requests` | `pip install requests`                               | Only `UpdateRequirements.py` |

> 🎓 **Version note**: `UpdateRequirements.py`, `CompareRequirements.py`, and `RollbackRequirements.py` also run on
> Python 3.6+. `ExportInstalledPackages.py` and `AuditRequirements.py` rely on the standard-library `importlib.metadata`
> module introduced in Python 3.8.

> 📁 **Location note**: all scripts read and write files relative to your current working directory. Open a terminal,
> `cd` into the folder that holds your `requirements.txt`, and run them from there.

---

## 🚀 Quick Start

### 1. Update Your Dependencies 🔄

```bash
python UpdateRequirements.py
```

You'll see output like this (real run against PyPI):

```text
Updated requests from 2.28.0 to 2.34.2.
Updated six from 1.0.0 to 1.17.0.
Updated idna from 2.0.0 to 3.20.
```

After the run:

- ✅ `requirements.txt` — now contains your updated pins
- 💾 `requirements.txt.backup` — your original file, saved automatically before any change

> 💡 **Tip**: the updater only touches lines with exact `==` pins. Comments, blank lines, pip options (like
> `--extra-index-url`), unpinned entries, excluded packages, and anything PyPI does not know are preserved untouched.

### 2. Snapshot Your Installed Packages 📸

```bash
python ExportInstalledPackages.py
```

```text
Gathered 430 installed packages.
Exported package snapshot to: Exports/InstalledPackages_2026-11-30_145730.txt
```

The timestamped snapshot is written to the `Exports/` folder (created automatically) and looks like this:

```text
# Installed packages snapshot exported by ExportInstalledPackages.py.
# Generated: 2026-11-30 14:57:30
# Python: 3.12.16
# Package count: 430

adjustText==1.4.0
affine==2.4.0
aiofiles==24.1.0
...
```

Entries are sorted alphabetically, deduplicated, and formatted in standard requirements syntax — so a snapshot can be
renamed to `requirements.txt` and installed directly, or diffed against a previous snapshot to see how an environment
drifted over time.

### 3. Audit Your Environment 🔎

```bash
python AuditRequirements.py
```

```text
Requirements audit report for: requirements.txt

[OK] Exact pins satisfied (1 packages)
  - requests==2.32.5
[MISMATCH] Installed versions differ from pins (1 packages)
  - six: pinned 99.99.99, installed 1.17.0
[UNPINNED] Requirements without exact pins (1 packages)
  - pip
[MISSING] Required but not installed (1 packages)
  - no-such-package-xyz
[EXTRA] Installed but not listed (427 packages)
  ...

Summary: 1 matched, 1 mismatched, 1 unpinned, 1 missing, 427 extra.
```

> 🔒 The audit is completely read-only — it never modifies `requirements.txt` or your environment. Run it before
> committing, deploying, or handing a project to a colleague to catch silent environment drift.

### 4. Compare Two Requirements Files 🆚

```bash
python CompareRequirements.py
```

By default it compares `requirements.txt` with `requirements.txt.backup` (the file the updater writes), which is exactly
what you want after an update — "what changed?":

```text
Requirements comparison report.
First file:  requirements.txt
Second file: requirements.txt.backup

[CHANGED] Version pins differ (25 packages)
  - opencv-contrib-python: 5.1.0.95 (requirements.txt) vs 4.13.0.92 (requirements.txt.backup)
  - matplotlib: 3.11.2 (requirements.txt) vs 3.10.9 (requirements.txt.backup)
  ...
[UNCHANGED] Identical pins (18 packages)
  ...
Summary: 18 unchanged, 25 changed, 0 only in first, 0 only in second.
```

### 5. Undo an Update ⏪

```bash
python RollbackRequirements.py
```

```text
Safety copy of the current file saved to: requirements.txt.pre-rollback
Restored 44 package entries from requirements.txt.backup to requirements.txt.
```

The rollback writes a safety copy (`requirements.txt.pre-rollback`) of the file it is about to overwrite, so even the
rollback itself is reversible.

---

## ⚙️ How to Customize

### 🚫 Exclude Packages You Don't Want to Update

Some packages (like machine learning libraries) can break your project if updated unexpectedly. Open
`UpdateRequirements.py` and edit the exclusion list at the bottom:

```python
# Inside UpdateRequirements.py, find this section:
packagesToExclude = [
  "keras", "pytorch", "tensorflow",
  "torch", "torchvision", "torchaudio", "tensorboard",
  "numpy"
]
```

✨ **Just add or remove package names** in the list above. The script will ignore them during updates.

### 🧩 Use the Functions in Your Own Code

Every script exposes one main function and stays importable. Here's how:

```python
# Refresh pins while protecting sensitive packages.
from UpdateRequirements import CheckAndUpdateRequirements

# Define which packages to skip.
myExclusions = ["flask", "django", "psycopg2"]

# Run the updater.
CheckAndUpdateRequirements(excludedPackagesList=myExclusions)
```

```python
# Snapshot the environment into a custom folder.
from ExportInstalledPackages import ExportInstalledPackages

# Export to "Snapshots" instead of the default "Exports".
ExportInstalledPackages(outputDirectory="Snapshots")
```

```python
# Compare two arbitrary requirements files.
from CompareRequirements import CompareRequirements

# Produce a structured diff summary dictionary.
comparisonSummary = CompareRequirements(
  firstFilePath="requirements.txt",
  secondFilePath="requirements.txt.backup"
)
```

See the [Function Reference](#-function-reference) below for every signature.

---

## 🔧 Function Reference

| Function                     | File                         | Parameters                                         | Returns                                                |
|------------------------------|------------------------------|----------------------------------------------------|--------------------------------------------------------|
| `CheckAndUpdateRequirements` | `UpdateRequirements.py`      | `excludedPackagesList=None`                        | `None` (writes files)                                  |
| `ExportInstalledPackages`    | `ExportInstalledPackages.py` | `outputDirectory=None`                             | Path of the timestamped snapshot file                  |
| `AuditRequirements`          | `AuditRequirements.py`       | `requirementsFilePath=None`                        | Summary dictionary, or `None` when the file is missing |
| `CompareRequirements`        | `CompareRequirements.py`     | `firstFilePath=None`, `secondFilePath=None`        | Summary dictionary, or `None` when a file is missing   |
| `RollbackRequirements`       | `RollbackRequirements.py`    | `requirementsFilePath=None`, `backupFilePath=None` | `True` on success, `False` when the backup is missing  |

> 💡 **Tip**: all parameters fall back to sensible defaults (`requirements.txt`, `requirements.txt.backup`, `Exports`),
> which is exactly what the scripts use when you run them directly. Package names are compared case-insensitively and
> normalized per [PEP 503](https://peps.python.org/pep-0503/), so `PyPDF2`, `pypdf2`, and `py_pdf2` all refer to the
> same
> package.

---

## 🗂️ Project Structure

```text
Python-Requirements-Updater/
├── UpdateRequirements.py       # 🔄 Refresh exact pins from PyPI (creates .backup)
├── ExportInstalledPackages.py  # 📸 Snapshot installed packages to Exports/
├── AuditRequirements.py        # 🔎 Read-only environment drift report
├── CompareRequirements.py      # 🆚 Diff two requirements files
├── RollbackRequirements.py     # ⏪ Restore requirements.txt from .backup
├── agents/                     # 🧪 Agent and developer helper scripts
│   ├── .gitkeep
│   └── RunSmokeTests.py        #    Offline-safe smoke test suite (43 checks)
├── requirements.txt            # 📄 Example requirements file operated on by the tools
├── requirements.txt.backup     # 💾 Example backup produced by the updater
├── README.md                   # 👈 You are here
├── ARCHITECTURE.md             # 🏛️ Design decisions and data flow
├── CHANGELOG.md                # 📜 Release history
├── CONTRIBUTING.md             # 🤝 How to contribute (incl. code style rules)
├── SECURITY.md                 # 🔐 Security policy and reporting
├── ATTRIBUTION.md              # 🙏 Credits for the project and its dependencies
├── CITATION.cff                # 📖 Citation File Format metadata
├── DISCLAIMER.md               # ⚠️ Legal disclaimer (please read)
├── NOTICE                      # 📢 Third-party notices
├── COPYRIGHT                   # ©️ Copyright statement
└── LICENSE                     # ⚖️ MIT License
```

---

## 🔍 How It Works

### The Updater (Simple Version)

```mermaid
graph TD
    A[📄 Read requirements.txt] --> B{Blank, comment, or pip option?}
B -->|Yes|I[✅ Keep original line]
B -->|No|C{🚫 Is it excluded?}
C -->|Yes|I
C -->|No|D{Has an exact == pin?}
D -->|No|I
D -->|Yes|E[🌐 Ask PyPI for latest version]
E --> F{🆕 Is there an update?}
F -->|Yes|G[✏️ Write the new pin]
F -->|No|I
G --> H[💾 Save backup + write new file]
I --> H
```

> 🧠 **Behind the scenes**: the script uses regular expressions to read package names, HTTPS requests to query the
> official PyPI JSON API (`https://pypi.org/pypi/<package>/json`), and file operations to save your changes. Every
> network
> call carries a descriptive User-Agent and a 30-second timeout, and any connectivity problem simply leaves the affected
> line untouched — no errors, no data loss.

### The Whole Toolkit

```mermaid
graph LR
    U[UpdateRequirements.py] -->|writes| B[requirements.txt.backup]
    U -->|rewrites| R[requirements.txt]
    B -->|restores| RB[RollbackRequirements.py]
    B -->|compared with| C[CompareRequirements.py]
    R -->|compared with| C
    R -->|audited against| A[AuditRequirements.py]
    A -->|reads| I[Installed environment]
    E[ExportInstalledPackages.py] -->|snapshots| I
    E -->|writes| X[Exports/InstalledPackages_TIMESTAMP.txt]
```

> 🌐 **Custom indexes note**: the updater queries the public PyPI JSON API. If your `requirements.txt` includes packages
> from custom or private indexes (for example via `--extra-index-url`) or uses platform-specific build tags (for example
> `torch==2.7.1+cu128`) or extras (for example `package[extra]==1.2.3`), the updater may not find the intended
> package/version or may strip build tags/extras when writing the new line. Add those packages to the exclusion list, or
> audit and export first so you always have a record of the working state.

---

## ❓ Frequently Asked Questions

### ❓ Why does the updater only update packages with `==`?

> 🎯 The script focuses on exact version pins (`package==1.2.3`) because these are the most common in deployment files.
> Packages with flexible constraints like `>=` or `~=` are left unchanged to avoid unintended behavior.

### ❓ What if a package name has special characters?

> ✅ The scripts handle dots, dashes, and underscores correctly (e.g., `scikit-learn`, `Pillow`, `python-dateutil`), and
> normalize names per PEP 503 before comparing.

### ❓ Will this break my project?

> 🔒 The updater creates a backup before making changes, and the rollback can restore it (and is itself reversible via
> the pre-rollback safety copy). However, **always test updates in a safe environment first** (like a virtual
> environment
> or staging server) before deploying to production — see [DISCLAIMER.md](DISCLAIMER.md).

### ❓ Can I update to the latest compatible version instead of the absolute latest?

> 🔄 Currently, the updater moves pins to the absolute latest version on PyPI. If you need semantic versioning logic
> (e.g., "latest 2.x version"), that would require additional complexity. Let me know if this is important to you!

### ❓ What if I don't have internet access?

> 🌐 Only `UpdateRequirements.py` needs internet. Offline, it skips the packages it cannot check and keeps your original
> file unchanged — no errors, no data loss. The other four scripts are fully offline.

### ❓ Where do exported snapshots go?

> 📸 Into the `Exports/` folder next to your current directory, one file per run, named
> `InstalledPackages_YYYY-MM-DD_HHMMSS.txt`. Old snapshots are never overwritten, so you can keep a running history of
> your environment. Pass a custom folder via `ExportInstalledPackages(outputDirectory="...")`.

### ❓ Is the audit safe to run on a production machine?

> 🔎 Yes. `AuditRequirements.py` is strictly read-only: it reads `requirements.txt` and the installed package metadata,
> prints a report, and touches nothing.

### ❓ What is `requirements.txt.pre-rollback`?

> ⏪ Before `RollbackRequirements.py` overwrites your current `requirements.txt` with the backup, it saves the current
> state to `requirements.txt.pre-rollback`. If you ever regret a rollback, copy that file back.

### ❓ What are the `agents/` folder and `RunSmokeTests.py`?

> 🧪 `agents/` isolates developer and automation helper scripts so the project root stays clean. `RunSmokeTests.py` is an
> offline-safe test suite (43 checks) that exercises every toolkit script in isolated sandboxes. Run
> `python agents/RunSmokeTests.py` before submitting changes.

---

## 🐛 Troubleshooting

| Problem                                                  | Possible Cause                                                       | Solution                                                                                     |
|----------------------------------------------------------|----------------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| ❌ `ModuleNotFoundError: No module named 'requests'`     | Missing dependency                                                   | `pip install requests` (only the updater needs it)                                           |
| ❌ `PermissionError` when writing files                  | File is locked or read-only                                          | Close other programs using the file, or run terminal as administrator                        |
| ❌ No packages get updated                               | All packages already at latest version, excluded, or none use `==`   | Run `python CompareRequirements.py` to confirm nothing changed, or check your exclusion list |
| ❌ A package stays on an old version                     | It is in the exclusion list, or PyPI reports the same latest version | Remove it from `packagesToExclude`, or pin it manually                                       |
| ❌ `requirements.txt` was overwritten and I want it back | You ran the updater and dislike the result                           | `python RollbackRequirements.py` (or copy `requirements.txt.backup` manually)                |
| ❌ `Backup file not found: requirements.txt.backup`      | The updater never ran in this folder                                 | Run `python UpdateRequirements.py` first so a backup exists                                  |
| ❌ Unexpected package names skipped                      | Name doesn't match PyPI exactly                                      | Double-check spelling; names are case-insensitive but must exist on PyPI                     |
| ❌ Script seems stuck on one package                     | Very slow network                                                    | Each PyPI request now times out after 30 seconds and the line is preserved                   |

> 🆘 **Still stuck?** Try running the toolkit with a small test `requirements.txt` first:
> ```text
> requests==2.28.0
> six==1.0.0
> ```
> You can also run `python agents/RunSmokeTests.py` — it verifies all five scripts in isolated sandboxes and pinpoints
> which behavior fails on your machine.

---

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

- 📜 See [CONTRIBUTING.md](CONTRIBUTING.md) for the development setup, the project's code style rules, and the
  pull-request checklist.
- 🔐 Found a security issue? Please follow the reporting steps in [SECURITY.md](SECURITY.md).
- 🏛️ Curious how the toolkit is designed? Read [ARCHITECTURE.md](ARCHITECTURE.md).
- 📜 See what changed in each release in [CHANGELOG.md](CHANGELOG.md).

---

## ⚖️ Legal

| Document                         | Purpose                                                                                                                                |
|----------------------------------|----------------------------------------------------------------------------------------------------------------------------------------|
| [LICENSE](LICENSE)               | MIT License — full license text                                                                                                        |
| [COPYRIGHT](COPYRIGHT)           | Copyright ownership statement                                                                                                          |
| [NOTICE](NOTICE)                 | Third-party notices for bundled/relied-upon components                                                                                 |
| [ATTRIBUTION.md](ATTRIBUTION.md) | Credits for the project and its dependencies                                                                                           |
| [DISCLAIMER.md](DISCLAIMER.md)   | ⚠️ Limitations of liability, usage terms, data privacy, and AI-generated code notices — **please read before relying on this toolkit** |
| [CITATION.cff](CITATION.cff)     | Machine-readable citation metadata                                                                                                     |

### 📖 Citation

If you use this software in your research, please cite it as described in [CITATION.cff](CITATION.cff):

```bibtex
@software{Balaha_Python_Requirements_Updater_2026,
    author = {Balaha, Hossam Magdy},
    title = {{Python Requirements Updater}},
    year = {2026},
    version = {1.1.0},
    url = {https://github.com/HossamBalaha/Python-Requirements-Updater}
}
```

---

## 👤 About the Author

**Hossam Magdy Balaha** — Ph.D. Candidate and Graduate Teaching Assistant at the Bioengineering Department, J.B. Speed
School of Engineering, University of Louisville (USA), and Assistant Lecturer at the Computer Engineering and Control
Systems Department, Faculty of Engineering, Mansoura University (Egypt). His work spans medical image analysis, deep
learning, computer vision, and full-stack development.

- 🌐 Portfolio: [https://hossambalaha.github.io/](https://hossambalaha.github.io/)
- 💻 GitHub: [https://github.com/HossamBalaha](https://github.com/HossamBalaha)
- 📧 Contact: [h3ossam@gmail.com](mailto:h3ossam@gmail.com)

> 💬 **Have feedback or suggestions?** Open an issue or reach out — I'd love to hear from you! 🌟
> 🔗
>
>
>
>
> **Repository**: [https://github.com/HossamBalaha/Python-Requirements-Updater](https://github.com/HossamBalaha/Python-Requirements-Updater)

---

*Made with ❤️ for Python developers of all skill levels* 🐍✨
