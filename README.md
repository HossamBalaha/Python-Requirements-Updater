# 🔄 Requirements.txt Version Updater

> ✨ Automatically update your Python dependencies with one click!

---

## 📚 Table of Contents

- [🎯 What Does This Do?](#-what-does-this-do)
- [🛠️ What You Need](#-what-you-need)
- [🚀 Quick Start](#-quick-start)
- [⚙️ How to Customize](#-how-to-customize)
- [🔍 How It Works](#-how-it-works)
- [❓ Frequently Asked Questions](#-frequently-asked-questions)
- [🐛 Troubleshooting](#-troubleshooting)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)

---

## 🎯 What Does This Do?

🔹 **Scans** your `requirements.txt` file to find all your Python packages  
🔹 **Checks** PyPI (the official Python package repository) for newer versions  
🔹 **Updates** outdated packages to their latest versions automatically  
🔹 **Protects** packages you want to keep at their current version  
🔹 **Creates a backup** before making any changes — just in case!

> 💡 **Perfect for beginners**: No complex commands, no manual version checking — just run the script and let it do the
> work!

---

## 🛠️ What You Need

Before you begin, make sure you have:

| Requirement           | How to Check        | How to Install                                       |
|-----------------------|---------------------|------------------------------------------------------|
| 🐍 Python 3.6+        | `python --version`  | [Download Python](https://www.python.org/downloads/) |
| 📦 `requests` library | `pip show requests` | `pip install requests`                               |

> 🎓 **New to pip?** `pip` is Python's package manager. It comes installed with Python 3.4+. If you're unsure, just run
> the install command above — it won't hurt if it's already there!

---

## 🚀 Quick Start

### Step 1: Download the Script 📥

Save the script as `Script.py` in your project folder (the same folder where your `requirements.txt`
lives).

### Step 2: Run the Script ▶️

Open your terminal or command prompt, navigate to your project folder, and run:

```bash
python Script.py
```

### Step 3: Watch the Magic ✨

You'll see output like this:

```text
Updated requests from 2.28.1 to 2.31.0.
Updated urllib3 from 1.26.9 to 2.0.4.
```

### Step 4: Check Your Files 📁

- ✅ `requirements.txt` — now contains your updated packages
- 💾 `requirements.txt.backup` — your original file, saved safely

> 🔄 **Want to undo changes?** Just run the command for your platform:
>
> macOS / Linux:
> ```bash
> cp requirements.txt.backup requirements.txt
> ```
>
> Windows (cmd.exe):
> ```cmd
> copy requirements.txt.backup requirements.txt
> ```
>
> Windows (PowerShell):
> ```powershell
> Copy-Item requirements.txt.backup requirements.txt
> ```

---

## ⚙️ How to Customize

### 🚫 Exclude Packages You Don't Want to Update

Some packages (like machine learning libraries) can break your project if updated unexpectedly. You can tell the script
to skip them:

```python
# Inside the script, find this section:
packagesToExclude = [
  "keras", "pytorch", "tensorflow",
  "torch", "torchvision", "torchaudio", "tensorboard",
  "numpy"
]
```

✨ **Just add or remove package names** in the list above. The script will ignore them during updates.

### 🧩 Use the Function in Your Own Code

Want to call the updater from another script? Here's how:

```python
from Script import CheckAndUpdateRequirements

# Define which packages to skip
myExclusions = ["flask", "django", "psycopg2"]

# Run the updater
CheckAndUpdateRequirements(excludedPackagesList=myExclusions)
```

### 📝 Function Reference

```python
def CheckAndUpdateRequirements(excludedPackagesList=None):
```

| Parameter              | Type                 | Default | What It Does                                       |
|------------------------|----------------------|---------|----------------------------------------------------|
| `excludedPackagesList` | List of text strings | `None`  | Packages to skip during updates (case-insensitive) |

> 💡 **Tip**: Package names are not case-sensitive. `"Numpy"`, `"NUMPY"`, and `"numpy"` all work the same!

---

## 🔍 How It Works (Simple Version)

```mermaid
graph TD
    A[📄 Read requirements.txt] --> B[🔍 Find each package name]
B --> C{🚫 Is it excluded?}
C -->|Yes|D[✅ Keep original version]
C -->|No|E[🌐 Ask PyPI for latest version]
E --> F{🆕 Is there an update?}
F -->|Yes|G[✏️ Update the line in requirements.txt]
F -->|No|H[✅ Keep as-is]
G --> I[💾 Save backup + write new file]
H --> I
D --> I
```

> 🧠 **Behind the scenes**: The script uses regular expressions to read package names, HTTP requests to query PyPI, and
> file operations to save your changes — all handled safely with error checking!

Note: The script queries the public PyPI JSON API (https://pypi.org/pypi/<package>/json). If your
`requirements.txt` includes packages from custom or private indexes (for example via
`--extra-index-url`) or uses platform-specific build tags (for example `torch==2.7.1+cu128`) or
extras (for example `package[extra]==1.2.3`), the updater may not find the intended package/version or
may strip build tags/extras when writing the new line. Consider adding those packages to the
exclusion list or adapting the script to query your custom index.

---

## ❓ Frequently Asked Questions

### ❓ Why does it only update packages with `==`?

> 🎯 The script focuses on exact version pins (`package==1.2.3`) because these are the most common in deployment files.
> Packages with flexible constraints like `>=` or `~=` are left unchanged to avoid unintended behavior.

### ❓ What if a package name has special characters?

> ✅ The script handles dots, dashes, and underscores correctly (e.g., `scikit-learn`, `Pillow`, `python-dateutil`).

### ❓ Will this break my project?

> 🔒 The script creates a backup before making changes. However, **always test updates in a safe environment first** (
> like a virtual environment or staging server) before deploying to production.

### ❓ Can I update to the latest compatible version instead of the absolute latest?

> 🔄 Currently, the script updates to the absolute latest version on PyPI. If you need semantic versioning logic (e.g., "
> latest 2.x version"), that would require additional complexity. Let us know if this is important to you!

### ❓ What if I don't have internet access?

> 🌐 The script needs internet to query PyPI. If you're offline, it will skip updates and keep your original file
> unchanged — no errors, no data loss.

---

## 🐛 Troubleshooting

| Problem                                             | Possible Cause                                           | Solution                                                                               |
|-----------------------------------------------------|----------------------------------------------------------|----------------------------------------------------------------------------------------|
| ❌ `ModuleNotFoundError: No module named 'requests'` | Missing dependency                                       | Run `pip install requests`                                                             |
| ❌ `PermissionError` when writing files              | File is locked or read-only                              | Close other programs using the file, or run terminal as administrator                  |
| ❌ No packages get updated                           | All packages already at latest version, or none use `==` | Check your `requirements.txt` format                                                   |
| ❌ Script hangs or takes too long                    | Slow internet or PyPI rate limiting                      | Wait a moment; the script handles retries gracefully                                   |
| ❌ Unexpected package names skipped                  | Name doesn't match PyPI exactly                          | Double-check spelling; package names are case-insensitive but must match PyPI registry |

> 🆘 **Still stuck?** Try running the script with a small test `requirements.txt` first:
> ```text
> requests==2.28.0
> urllib3==1.26.0
> ```

---

## Citation & License

This project is licensed under the MIT License. See the LICENSE file for details.

Full license text is available in the
repository: https://github.com/HossamBalaha/Python-Requirements-Updater/blob/main/LICENSE

If you use this package in your research, please cite the relevant modules as described in their headers.

---

> 💬 **Have feedback or suggestions?** Open an issue or reach out — we'd love to hear from you! 🌟  
> 🔗 **Repository**: `https://github.com/HossamBalaha/Python-Requirements-Updater`

*Made with ❤️ for Python developers of all skill levels* 🐍✨
