# 🛡️ Suspicious File Detector

A lightweight, explainable **static file analysis** tool built in Python with a Tkinter desktop interface. It inspects a file **without ever executing it**, checks for common warning signs such as double extensions and extension/signature mismatches, and produces a transparent **LOW / MEDIUM / HIGH** risk score along with the reasons behind it. Results can be exported as human-readable TXT or structured JSON reports.


> ⚠️ **Disclaimer:** This is an educational project, not an antivirus. A LOW risk score does **not** guarantee that a file is safe. Never execute a suspicious file to test it.

---

## 📑 Table of Contents

- [Features](#-features)
- [Architecture](#-architecture)
- [How It Works](#-how-it-works)
- [Risk Scoring Model](#-risk-scoring-model)
- [Getting Started](#-getting-started)
- [Usage](#-usage)
- [Sample Results](#-sample-results)
- [Report Formats](#-report-formats)
- [Running Tests](#-running-tests)
- [Project Structure](#-project-structure)
- [Error Handling](#-error-handling)
- [Limitations](#-limitations)
- [Roadmap](#-roadmap)
- [Development Log](#-development-log)

---

## ✨ Features

- **Safe static analysis** – reads only file metadata and the first 16 bytes of content; the selected file is never opened by another program or executed.
- **File metadata** – name, absolute path, size (bytes/KB), extension and last-modified time.
- **Extension categorisation** – classifies files as Document, Image, Video, Archive, Script, Executable or Other.
- **Double-extension detection** – flags deceptive names such as `invoice.pdf.exe`.
- **Magic-number (file signature) detection** – identifies PDF, PNG, JPEG, GIF, ZIP-based and Windows PE/executable files from their header bytes.
- **Extension vs. signature check** – reports `MATCH`, `MISMATCH` or `Unknown`.
- **SHA-256 fingerprint** – hashed in 1 MB chunks, so large files are handled efficiently.
- **Explainable risk scoring** – every point added to the score comes with a plain-language reason.
- **Tkinter dashboard** – file picker, colour-coded risk badge, progress bar, file details and a "Why this score?" panel.
- **Report export** – save results as `.txt` or `.json`.
- **Robust error handling** – friendly dialogs for common problems, with errors logged to `scanner_errors.log`.
- **Zero dependencies** – uses only the Python standard library.
- **Automated tests** – 22 unit tests written with Python's built-in `unittest`.

---

## 🏗️ Architecture

![Architecture diagram](<img width="838" height="804" alt="Screenshot 2026-12-11 103849" src="https://github.com/user-attachments/assets/bebf427d-4223-4501-bf26-2abfe5802210" />.png)

<details>
<summary>Text version of the architecture (Mermaid)</summary>

```mermaid
flowchart TD
    U((User)) -->|selects and scans| GUI

    subgraph TK[Tkinter Interface]
        GUI["Tkinter GUI App<br/><code>app.py</code>"]
        LOG["Scanner Error Log<br/><code>scanner_errors.log</code>"]
        GUI -->|writes error log| LOG
    end

    subgraph SA[Static Analysis]
        FA["File Analyzer<br/><code>file_analyzer.py</code>"]
        RS["Risk Scorer<br/><code>risk_scorer.py</code>"]
        SIG["Signature Detector<br/><code>file_analyzer.py</code>"]
        SHA["SHA-256 Calculator<br/><code>file_analyzer.py</code>"]
        FA -->|delegates to signature| SIG
        FA -->|delegates to SHA-256| SHA
    end

    subgraph RE[Report Export]
        RW["Report Writer<br/><code>report_writer.py</code>"]
        REP["TXT / JSON Report"]
        RW -->|writes saved report| REP
    end

    GUI -->|calls analyze_file| FA
    GUI -->|calls score_file| RS
    GUI -->|exports via saver| RW
    FA -->|reads target file| TF["Selected Target File"]
```

</details>

| Layer | Module | Responsibility |
|-------|--------|----------------|
| Interface | `app.py` | Tkinter GUI, input validation, displaying results, error logging |
| Static analysis | `scanner/file_analyzer.py` | Metadata, extension category, double-extension check, signature detection, SHA-256 |
| Static analysis | `scanner/risk_scorer.py` | Converts indicators into a score, risk level, summary and reasons |
| Report export | `scanner/report_writer.py` | Builds and saves TXT and JSON reports |
| Legacy | `scanner/basic_scanner.py` | Original Day 1 scanner (metadata + SHA-256), kept for reference |

---

## ⚙️ How It Works

```text
Select file
   └─► Validate path (exists? is a file?)
         └─► analyze_file()
               ├─ Read metadata (name, size, modified time)
               ├─ Categorise extension
               ├─ Check for double extension
               ├─ Read 16-byte header → detect signature
               ├─ Compare extension with signature
               ├─ Collect warning indicators
               └─ Calculate SHA-256
         └─► score_file()
               ├─ Apply scoring rules
               ├─ Cap score at 100
               └─ Assign LOW / MEDIUM / HIGH + reasons
   └─► Display dashboard ─► (optional) Save TXT / JSON report
```

### Supported file signatures

| Header bytes | Detected format | Expected extension |
|--------------|-----------------|--------------------|
| `%PDF-` | PDF document | `.pdf` |
| `89 50 4E 47 0D 0A 1A 0A` | PNG image | `.png` |
| `FF D8 FF` | JPEG image | `.jpg` |
| `GIF87a` / `GIF89a` | GIF image | `.gif` |
| `PK 03 04` | ZIP-based / archive file | `.zip` |
| `MZ` | Windows PE / executable family | `.exe` |

---

## 📊 Risk Scoring Model

Each rule adds points when its indicator is present. The total is capped at **100**.

| Indicator | Points | Meaning |
|-----------|:------:|---------|
| Possible double extension | +20 | The filename contains multiple extension-like parts |
| Executable or script extension | +20 | Extension is commonly associated with executables or scripts |
| Extension / signature mismatch | +30 | File content does not match what the extension claims |
| Unknown signature | +10 | File type could not be identified from the signatures checked |

| Score | Risk level | Guidance |
|:-----:|:----------:|----------|
| 0 – 20 | 🟢 **LOW** | Few warning indicators found. Not proof of safety. |
| 21 – 49 | 🟠 **MEDIUM** | Some warning indicators. Review the reasons and verify the source. |
| 50 – 100 | 🔴 **HIGH** | Several or stronger indicators. Do not open or execute until reviewed. |

> The score reflects **how many configured warning signs were found**, not the probability that a file is malware. Points and thresholds are illustrative and can be tuned in `RULES` inside `risk_scorer.py`.

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.9+**
- **Tkinter** – bundled with the standard Python installer on Windows and macOS. On Debian/Ubuntu install it with:
  ```bash
  sudo apt install python3-tk
  ```
- No third-party packages are required.

### Installation

```bash
git clone https://github.com/venkatalakshmi21/suspicious-file-detector.git
cd suspicious-file-detector
```

*(Optional)* create a virtual environment:

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate
```

---

## 🖥️ Usage

Launch the application from the project root:

```bash
python app.py
```

1. Click **Browse…** and choose a file (or paste a path into the text box).
2. Click **Scan File**.
3. Review the **risk badge**, **score**, **file details** and the **"Why this score?"** explanation.
4. Optionally click **Save TXT Report** or **Save JSON Report**.

---

## 🧪 Sample Results

Harmless demonstration files are provided in the `samples/` folder:

| Sample file | What it demonstrates | Signature check | Score | Level |
|-------------|----------------------|:---------------:|:-----:|:-----:|
| `sample.txt` | A normal text file | Unknown | 0 | 🟢 LOW |
| `sample.pdf.txt` | Misleading double-extension name | Unknown | 20 | 🟢 LOW |
| `invoice.pdf.exe.txt` | Classic `invoice.pdf.exe` style name | Unknown | 20 | 🟢 LOW |
| `mismatch.jpg` | PDF header disguised with a `.jpg` extension | MISMATCH | 30 | 🟠 MEDIUM |

All samples are plain text files and are completely safe.

---

## 📄 Report Formats

### TXT report

```text
SUSPICIOUS FILE DETECTOR - SCAN REPORT
==========================================
File name: mismatch.jpg
Path: C:\...\samples\mismatch.jpg
Size: 69 bytes
Extension: .jpg
Detected format: PDF document
Signature check: MISMATCH
SHA-256: <64-character hash>

Risk score: 30/100
Risk level: MEDIUM
Summary: Some warning indicators were detected. Review the reasons and verify the file source.

REASONS
-------
+30 points | extension_signature_mismatch: The file content signature does not match its filename extension.

NOTE: This educational heuristic is not an antivirus verdict. LOW risk does not guarantee safety.
```

### JSON report (structure)

```json
{
    "report_created": "2026-12-11T10:38:49+05:30",
    "tool": "Suspicious File Detector",
    "disclaimer": "Educational static-analysis result; not proof that a file is safe or malicious.",
    "file_analysis": {
        "file_name": "mismatch.jpg",
        "extension": ".jpg",
        "extension_category": "Image",
        "signature_type": "PDF document",
        "signature_match": "MISMATCH",
        "double_extension": false,
        "indicators": ["File extension .jpg does not match detected signature type (PDF document)"],
        "sha256": "..."
    },
    "risk_assessment": {
        "risk_score": 30,
        "risk_level": "MEDIUM",
        "summary": "Some warning indicators were detected. Review the reasons and verify the file source.",
        "reasons": [
            {
                "indicator": "extension_signature_mismatch",
                "points": 30,
                "explanation": "The file content signature does not match its filename extension."
            }
        ]
    }
}
```

---

## ✅ Running Tests

Run the full test suite from the project root:

```bash
python -m unittest discover -s tests -v
```

| Test file | Coverage |
|-----------|----------|
| `test_basic_scanner.py` | Day 1 scanner: SHA-256, metadata, missing files |
| `test_file_analyzer.py` | Extensions, double extensions, signatures, mismatches, full analysis |
| `test_risk_scorer.py` | LOW, MEDIUM and HIGH scoring scenarios |
| `test_report_writer.py` | Report building, TXT/JSON export, invalid save destinations |
| `test_error_handling.py` | Missing files, folders instead of files, empty files |

---

## 📁 Project Structure

```text
suspicious-file-detector/
├── app.py                      # Tkinter GUI entry point
├── scanner/
│   ├── __init__.py
│   ├── basic_scanner.py        # Day 1 scanner (reference)
│   ├── file_analyzer.py        # Metadata, signatures, SHA-256, indicators
│   ├── risk_scorer.py          # Rule-based explainable scoring
│   └── report_writer.py        # TXT / JSON report export
├── tests/
│   ├── __init__.py
│   ├── test_basic_scanner.py
│   ├── test_file_analyzer.py
│   ├── test_risk_scorer.py
│   ├── test_report_writer.py
│   └── test_error_handling.py
├── samples/                    # Harmless demo files
│   ├── sample.txt
│   ├── sample.pdf.txt
│   ├── invoice.pdf.exe.txt
│   └── mismatch.jpg
├── docs/
│   ├── architecture.png        # Architecture diagram
│   └── notes/                  # DAY1_NOTES.md … DAY6_NOTES.md
├── requirements.txt
├── .gitignore
└── README.md
```

---

## 🧯 Error Handling

The application validates input and handles failures gracefully:

| Situation | Behaviour |
|-----------|-----------|
| No file selected | Prompt asking the user to choose a file |
| Path does not exist | "File not found" dialog |
| Folder selected instead of a file | "Folder selected" dialog |
| File cannot be read | "Permission denied" dialog |
| Export before scanning | "No scan results" message |
| Report cannot be saved | Clear error with a suggestion to pick another folder |
| Unexpected errors | Friendly dialog, full traceback written to `scanner_errors.log` |

---

## ⚠️ Limitations

- Only a small set of file signatures is recognised; many legitimate formats (e.g. plain text, MP4) appear as *Unknown signature*.
- Office formats such as `.docx`, `.xlsx` and `.pptx` are ZIP-based and will be reported as a signature mismatch.
- No content inspection, sandboxing, YARA rules or threat-intelligence lookups.
- The scoring model is a simple heuristic and has not been statistically validated.

---

## 🗺️ Roadmap

- [ ] Expand the signature database (ELF, Mach-O, RAR, 7z, MP4, Office formats)
- [ ] Treat ZIP-based Office documents as valid matches
- [ ] Optional VirusTotal hash lookup
- [ ] YARA rule support
- [ ] Batch / folder scanning
- [ ] Command-line interface mode
- [ ] Entropy analysis to detect packed or encrypted files

---

## 📅 Development Log

This project was built incrementally over six days. Detailed learning notes are available for each stage:

| Day | Milestone |
|:---:|-----------|
| 1 | Basic scanner – metadata and SHA-256 hashing |
| 2 | Extension analysis and categorisation |
| 3 | Double-extension detection, file signatures and indicators |
| 4 | Explainable risk scoring engine |
| 5 | Tkinter GUI and results dashboard |
| 6 | Unit tests, TXT/JSON reports and error handling |

---

## 👤 Author

**Venkata Lakshmi** – [@venkatalakshmi21](https://github.com/venkatalakshmi21)

If you found this project useful, consider giving it a ⭐ on GitHub!
