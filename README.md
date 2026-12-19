# 🛡️ FileWatch — Advanced SHA-256 File Integrity Monitor

<h3 align="center">🔐 Monitor. Detect. Alert. Protect.</h3>

<p align="center">
  <b>A Python-Based Cybersecurity Project for Continuous File Integrity Monitoring</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/Algorithm-SHA--256-green?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Monitoring-Continuous-red?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Logging-Enabled-orange?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Testing-Pytest-blueviolet?style=for-the-badge&logo=pytest" />
</p>

---

## 📌 PROJECT OVERVIEW

**FileWatch** is an advanced Python-based cybersecurity tool designed to continuously monitor files and directories, detect unexpected changes, record security events, and alert users.

Powered by the **SHA-256 cryptographic hashing algorithm**, FileWatch compares current file states against a previously generated baseline to identify changes in file integrity.

This Week 3 version builds upon the original FileWatch project by introducing continuous monitoring, timestamped event logging, configurable ignore patterns, improved error handling, and coloured terminal alerts.

**Core Concept:** Continuous File Integrity Monitoring (FIM).

---

## ✨ KEY FEATURES

| Feature | Description |
|:---|:---|
| 🔐 SHA-256 Hashing | Generates cryptographic hashes for file verification. |
| 📸 Baseline Management | Creates and compares saved file snapshots. |
| ➕ Added File Detection | Identifies newly created files. |
| ✏️ Modified File Detection | Detects changes in existing file contents. |
| 🗑️ Deleted File Detection | Identifies removed files. |
| 🔄 Continuous Monitoring | Periodically scans directories for changes. |
| 📝 Event Logging | Records events with timestamps and severity levels. |
| 🚫 Ignore Patterns | Excludes selected files and folders from monitoring. |
| ⚠️ Error Handling | Handles permission and file-access errors. |
| 🎨 Terminal Alerts | Displays coloured notifications for detected changes. |
| ⌨️ Safe Exit | Supports graceful termination using Ctrl+C. |
| 🧪 Automated Testing | Includes pytest-based test cases. |

---

## 🛠️ TECHNOLOGIES & TOOLS

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,vscode,github" />
</p>

| Technology | Purpose |
|:---|:---|
| Python 3 | Main programming language |
| hashlib | SHA-256 hash generation |
| pathlib | File and directory handling |
| argparse | Command-line interface |
| json | Configuration and baseline storage |
| logging | Timestamped event recording |
| fnmatch | Pattern-based file exclusion |
| pytest | Automated testing framework |
| Git & GitHub | Version control and project hosting |

---

## 📂 PROJECT STRUCTURE

```text
FileWatch-File-Integrity-Monitor/
│
├── test_folder/
│
├── hash_checker.py
├── test_hash_checker.py
├── config.json
├── baseline.json
├── filewatch.log
├── README.md
└── .gitignore
```

---

## 🚀 INSTALLATION & SETUP

### 1️⃣ Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2️⃣ Navigate to the Project Directory

```bash
cd FileWatch-File-Integrity-Monitor
```

### 3️⃣ Install Dependencies

Install pytest:

```bash
python -m pip install pytest
```

**Requirements:**
- Python 3.x
- pytest

Other modules are included in Python's standard library.

---

## ⚙️ CONFIGURATION

FileWatch uses a `config.json` file to manage monitoring settings and ignored file patterns.

### Example Configuration

```json
{
    "interval_seconds": 5,
    "ignore_patterns": [
        "*.tmp",
        ".git",
        "__pycache__",
        "*.pyc"
    ]
}
```

### Configuration Options

| Setting | Description | Example |
|:---|:---|:---|
| `interval_seconds` | Time between monitoring scans | `5` |
| `ignore_patterns` | Files and folders to exclude | `*.tmp` |

**Default Monitoring Interval:** 5 seconds.

You can customize these settings according to your monitoring requirements.

---

## ▶️ COMMAND-LINE USAGE

FileWatch provides different commands for managing and monitoring file integrity.

### 📸 1. Create a Baseline

Generate an initial snapshot of the monitored directory.

```bash
python hash_checker.py baseline
```

This saves the original file records in `baseline.json`.

### 🔍 2. Check File Integrity

Compare the current directory state with the saved baseline.

```bash
python hash_checker.py check
```

### 🔄 3. Start Continuous Monitoring

Start periodic directory scanning:

```bash
python hash_checker.py watch
```

FileWatch will continuously check for file changes using the configured monitoring interval.

### ⚡ 4. Customize the Monitoring Interval

Set a custom monitoring interval:

```bash
python hash_checker.py watch --interval 2
```

This runs monitoring checks at a two-second interval.

### ⌨️ 5. Stop Monitoring

Press:

```text
Ctrl + C
```

FileWatch safely stops the monitoring process.

---

## 📊 DETECTED FILE EVENTS

FileWatch identifies four major file states:

| Status | Description |
|:---|:---|
| 🟢 ADDED | A new file has been detected. |
| 🟡 MODIFIED | An existing file has changed. |
| 🔴 DELETED | A previously recorded file is missing. |
| ⚪ UNCHANGED | The file remains identical to its baseline. |

---

## 📝 EVENT LOGGING & MONITORING

FileWatch records detected changes and file-access errors in:

```text
filewatch.log
```

Each log entry includes:
- Timestamp
- Severity level
- Event description

### Example Log Output

```text
2026-12-05 13:00:00 | INFO | ADDED: newfile.txt

2026-12-05 13:00:05 | INFO | MODIFIED: files1.txt

2026-12-05 13:00:10 | INFO | DELETED: files2.txt
```

*Note: These are illustrative log entries.*

**Why Logging Matters:**

Event logging provides a record of detected file changes and makes it easier to review monitoring activity.

---

## 🧪 AUTOMATED TESTING

FileWatch includes automated tests using **pytest** to validate its monitoring functionality.

Run the complete test suite:

```bash
python -m pytest -v
```

### Test Coverage

- SHA-256 hash generation.
- Recursive directory scanning.
- Baseline creation and storage.
- Added file detection.
- Modified file detection.
- Deleted file detection.
- Ignore pattern functionality.
- File-access error handling.
- Event logging.

Automated testing helps verify the reliability of the project's core functionality.

---

## 🧠 LEARNING OUTCOMES

Developing this project helped me gain practical experience in:

- Continuous File Integrity Monitoring (FIM).
- SHA-256 cryptographic hashing.
- Python logging and event tracking.
- File-system error handling.
- Pattern matching using fnmatch.
- JSON-based configuration management.
- Command-line interface development.
- Automated testing with pytest.
- Continuous monitoring concepts.
- Basic cybersecurity monitoring practices.

---

## 🎯 PROJECT OBJECTIVE

The main objective of FileWatch is to demonstrate how cryptographic hashing and continuous monitoring can work together to detect unexpected file-system changes.

The project provides practical exposure to concepts used in file integrity monitoring, security event logging, and basic security monitoring workflows.

---

## 🔒 ETHICAL USE & DISCLAIMER

FileWatch is developed strictly for **educational purposes and authorized file monitoring**.

- Monitor only files and directories that you own or have explicit permission to access.
- Respect privacy and data protection.
- Follow responsible cybersecurity practices.

**Unauthorized monitoring or access to files without permission may violate applicable laws.**

---

## 📋 PROJECT INFORMATION

| Category | Details |
|:---|:---|
| Project Name | FileWatch – SHA-256 File Integrity Monitor |
| Project Domain | Cybersecurity / Python |
| Project Level | Beginner+ |
| Main Algorithm | SHA-256 |
| Monitoring Type | Continuous Monitoring |
| Internship | SkillMe Cybersecurity Internship |
| Internship Week | Week 3 – Continuous Monitoring and Alerts |

---

## 👨‍💻 ABOUT THE DEVELOPER

**Cybersecurity Intern | Python Beginner | Aspiring Cybersecurity Professional**

Passionate about Python programming, cybersecurity, ethical hacking fundamentals, and information security.

<p align="center">
  <b>🐍 Built with Python | 🔐 Driven by Cybersecurity</b>
</p>

---

<p align="center">
  ⭐ If you find FileWatch interesting, consider giving this repository a star!
</p>

<p align="center">
  <b>Monitor Smart. Detect Early. Stay Secure. 🚀</b>
</p>