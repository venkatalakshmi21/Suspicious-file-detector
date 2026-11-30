# Day 6 — Testing, Reports, and Error Handling

## 1. Testing
Run all automated tests from the project folder:

```bash
python -m unittest discover -s tests -v
```

Tests cover file analysis, risk scoring, report creation, missing files, folders selected instead of files, and empty files.

## 2. Reports
After a successful scan, use **Save TXT Report** or **Save JSON Report**. TXT is easy for a person to read. JSON stores structured data that another program can process.

## 3. Error handling
The app checks for an empty path, a path that does not exist, a folder instead of a file, permission problems, scan failures, and report-save failures. Unexpected errors are written to `scanner_errors.log` to help debugging.

## 4. Safe test plan
1. Scan `samples/sample.txt`.
2. Scan `samples/mismatch.jpg` (a harmless sample with a PDF-like header and a `.jpg` extension).
3. Scan `samples/invoice.pdf.exe.txt` (a harmless text sample for filename checks).
4. Try scanning a folder to see the folder-selection error.
5. Enter a nonexistent path to see the file-not-found error.
6. Save both TXT and JSON reports and open them to inspect the contents.
7. Run the unit tests.

## Important
This is an educational static-analysis project, not a professional antivirus. The risk score is a simple rule-based heuristic, not a malware probability. A LOW score does not prove safety. The program does not execute selected files.
