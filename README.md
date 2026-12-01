# Suspicious File Detector — Day 6

A beginner-friendly Python static file analysis project. Day 6 adds automated testing, TXT/JSON report export, and clearer error handling to the Day 5 Tkinter dashboard.

## Features
- File metadata, extension, signature, and SHA-256 analysis
- Rule-based LOW / MEDIUM / HIGH risk scoring with explanations
- Tkinter graphical interface
- Export scan reports as `.txt` or `.json`
- Input validation and user-friendly error messages
- Error log written to `scanner_errors.log`
- Unit tests using Python's built-in `unittest`

## Requirements
- Python 3.9 or later recommended
- Tkinter (included with most Windows Python installations)
- No pip packages required

## Run
Open a terminal in this folder and execute:

```bash
python app.py
```

Choose a file, click **Scan File**, then save a TXT or JSON report.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Safe sample files
- `samples/sample.txt`
- `samples/mismatch.jpg`
- `samples/invoice.pdf.exe.txt`

## Project structure

```text
Suspicious_File_Detector_Day6/
├── app.py
├── scanner/
│   ├── file_analyzer.py
│   ├── risk_scorer.py
│   └── report_writer.py
├── samples/
├── tests/
├── DAY6_NOTES.md
├── requirements.txt
└── README.md
```

## Safety note
This is an educational static-analysis tool, not an antivirus. A LOW risk score does not guarantee a file is safe. Never execute suspicious files to test them.
