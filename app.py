"""Day 6 GUI: scanning, error handling, and TXT/JSON report export."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import logging

from scanner.file_analyzer import analyze_file
from scanner.risk_scorer import score_file
from scanner.report_writer import save_json_report, save_text_report

logging.basicConfig(filename="scanner_errors.log", level=logging.ERROR,
                    format="%(asctime)s %(levelname)s %(message)s")
BG, NAVY, TEXT, MUTED = "#f3f6fb", "#172554", "#1f2937", "#64748b"
RISK_COLORS = {"LOW": "#15803d", "MEDIUM": "#b45309", "HIGH": "#b91c1c"}

class SuspiciousFileDetectorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Suspicious File Detector | Day 6")
        self.geometry("940x760")
        self.minsize(780, 650)
        self.configure(bg=BG)
        self.selected_path = tk.StringVar()
        self.last_analysis = None
        self.last_result = None
        self._build_ui()

    def _build_ui(self):
        header = tk.Frame(self, bg=NAVY, padx=22, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="SUSPICIOUS FILE DETECTOR", bg=NAVY, fg="white", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="Day 6 • Testing • Reports • Error handling", bg=NAVY, fg="#cbd5e1").pack(anchor="w", pady=(4, 0))
        main = tk.Frame(self, bg=BG, padx=22, pady=16)
        main.pack(fill="both", expand=True)
        tk.Label(main, text="Choose a file to scan", bg=BG, fg=TEXT, font=("Segoe UI", 11, "bold")).pack(anchor="w")
        chooser = tk.Frame(main, bg=BG); chooser.pack(fill="x", pady=(7, 12))
        ttk.Entry(chooser, textvariable=self.selected_path).pack(side="left", fill="x", expand=True, ipady=7)
        ttk.Button(chooser, text="Browse…", command=self.browse_file).pack(side="left", padx=6)
        ttk.Button(chooser, text="Scan File", command=self.scan_file).pack(side="left")
        actions = tk.Frame(main, bg=BG); actions.pack(fill="x", pady=(0, 12))
        ttk.Button(actions, text="Save TXT Report", command=self.export_txt).pack(side="left")
        ttk.Button(actions, text="Save JSON Report", command=self.export_json).pack(side="left", padx=8)
        self.status = tk.Label(actions, text="Ready", bg=BG, fg=MUTED); self.status.pack(side="right")

        card = tk.Frame(main, bg="white", padx=16, pady=14, highlightbackground="#dbe3ef", highlightthickness=1)
        card.pack(fill="x")
        top = tk.Frame(card, bg="white"); top.pack(fill="x")
        tk.Label(top, text="RISK ASSESSMENT", bg="white", fg=MUTED, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.level = tk.Label(top, text="NOT SCANNED", bg="#e2e8f0", fg="#334155", padx=10, pady=5, font=("Segoe UI", 10, "bold")); self.level.pack(side="right")
        self.score = tk.Label(card, text="— / 100", bg="white", fg=NAVY, font=("Segoe UI", 24, "bold")); self.score.pack(anchor="w", pady=(6, 2))
        self.bar = ttk.Progressbar(card, maximum=100); self.bar.pack(fill="x", pady=5)
        self.summary = tk.Label(card, text="Select a file and click Scan File.", bg="white", fg=TEXT, wraplength=850, justify="left"); self.summary.pack(anchor="w")

        tk.Label(main, text="FILE DETAILS", bg=BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(12, 5))
        self.details = self._text_box(main, 8)
        tk.Label(main, text="WHY THIS SCORE?", bg=BG, fg=TEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 5))
        self.reasons = self._text_box(main, 5)
        tk.Label(self, text="Educational static analysis only. A LOW score does not prove a file is safe. Never execute suspicious files to test them.", bg=BG, fg=MUTED, wraplength=900, padx=14, pady=8).pack(fill="x")

    @staticmethod
    def _text_box(parent, height):
        box = tk.Text(parent, height=height, wrap="word", bg="white", fg=TEXT, relief="flat", padx=10, pady=8, font=("Consolas", 9), highlightbackground="#dbe3ef", highlightthickness=1)
        box.pack(fill="x")
        box.insert("1.0", "Results will appear here.")
        box.configure(state="disabled")
        return box

    @staticmethod
    def _set_text(widget, content):
        widget.configure(state="normal"); widget.delete("1.0", "end"); widget.insert("1.0", content); widget.configure(state="disabled")

    def browse_file(self):
        try:
            path = filedialog.askopenfilename(title="Select a file to analyze")
            if path:
                self.selected_path.set(path); self.status.configure(text="File selected")
        except tk.TclError as exc:
            logging.exception("File selection dialog failed")
            messagebox.showerror("Dialog error", f"Could not open file selection dialog.\n{exc}")

    def scan_file(self):
        raw = self.selected_path.get().strip().strip('"')
        if not raw:
            messagebox.showinfo("Choose a file", "Please browse and select a file first."); return
        path = Path(raw).expanduser()
        try:
            if not path.exists(): raise FileNotFoundError(f"The selected path does not exist: {path}")
            if not path.is_file(): raise IsADirectoryError(f"Please select a file, not a folder: {path}")
            analysis = analyze_file(path)
            result = score_file(analysis)
        except FileNotFoundError as exc:
            self._scan_error("File not found", str(exc)); return
        except PermissionError as exc:
            self._scan_error("Permission denied", f"The application cannot read this file.\n{exc}"); return
        except IsADirectoryError as exc:
            self._scan_error("Folder selected", str(exc)); return
        except (OSError, ValueError, TypeError, KeyError) as exc:
            self._scan_error("Could not scan file", str(exc)); return
        except Exception as exc:
            logging.exception("Unexpected scan error")
            self._scan_error("Unexpected error", f"An unexpected error occurred. Details: {exc}"); return

        self.last_analysis, self.last_result = analysis, result
        level = result["risk_level"]
        self.level.configure(text=f"{level} RISK", bg=RISK_COLORS.get(level, "#475569"), fg="white")
        self.score.configure(text=f"{result['risk_score']} / 100"); self.bar.configure(value=result["risk_score"])
        self.summary.configure(text=result["summary"])
        detail = (f"File name       : {analysis['file_name']}\nPath            : {analysis['absolute_path']}\nSize            : {analysis['size_bytes']} bytes ({analysis['size_kb']:.2f} KB)\nExtension       : {analysis['extension'] or '[none]'}\nCategory        : {analysis['extension_category']}\nDetected format : {analysis['signature_type']}\nSignature check : {analysis['signature_match']}\nModified        : {analysis['modified_time']}\nSHA-256         : {analysis['sha256']}")
        self._set_text(self.details, detail)
        reasons = "\n\n".join(f"+{r['points']} points — {r['explanation']}\nIndicator: {r['indicator']}" for r in result["reasons"]) or "No configured warning indicators were triggered. This does not prove the file is safe."
        self._set_text(self.reasons, reasons)
        self.status.configure(text="Scan completed")

    def _scan_error(self, title, detail):
        logging.error("%s: %s", title, detail)
        self.status.configure(text="Scan failed")
        messagebox.showerror(title, detail)

    def _export(self, file_type):
        if self.last_analysis is None or self.last_result is None:
            messagebox.showinfo("No scan results", "Scan a file successfully before saving a report."); return
        extension = ".txt" if file_type == "txt" else ".json"
        destination = filedialog.asksaveasfilename(title="Save scan report", defaultextension=extension,
            filetypes=[("Text report", "*.txt")] if file_type == "txt" else [("JSON report", "*.json")])
        if not destination: return
        try:
            saver = save_text_report if file_type == "txt" else save_json_report
            saved = saver(self.last_analysis, self.last_result, destination)
            self.status.configure(text=f"Report saved: {saved.name}")
            messagebox.showinfo("Report saved", f"Your report was saved to:\n{saved}")
        except PermissionError as exc:
            messagebox.showerror("Cannot save report", f"Permission denied. Choose another folder.\n{exc}")
        except OSError as exc:
            logging.exception("Report export failed")
            messagebox.showerror("Report export failed", str(exc))

    def export_txt(self): self._export("txt")
    def export_json(self): self._export("json")


def main():
    app = SuspiciousFileDetectorApp(); app.mainloop()

if __name__ == "__main__":
    main()
