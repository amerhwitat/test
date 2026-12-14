"""Python Program Hub: Tkinter launcher for discovered standalone repository programs.

Run with Python 3.14+:
    python program_hub.py
The frozen PyInstaller build can re-enter itself in a child mode to run a
selected source file while capturing stdout/stderr for the GUI.
"""
from __future__ import annotations

import json
import os
import runpy
import shlex
import subprocess
import sys
import tempfile
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

HERE = Path(__file__).resolve().parent
BUNDLE_ROOT = Path(getattr(sys, "_MEIPASS", HERE))
DATA_ROOT = BUNDLE_ROOT / "collected"
PROGRAMS_FILE = BUNDLE_ROOT / "programs.json"
GENERATED_FILE = BUNDLE_ROOT / "entrypoints.generated.json"


def run_child(argv: list[str]) -> int:
    if len(argv) < 3:
        return 2
    relative = Path(argv[1])
    log_path = Path(argv[2])
    script = DATA_ROOT / relative
    repo_root = DATA_ROOT / relative.parts[0] if relative.parts else DATA_ROOT
    if not script.is_file():
        with log_path.open("a", encoding="utf-8") as stream:
            stream.write(f"Source file not found in this package: {script}\n")
        return 2
    sys.path.insert(0, str(repo_root))
    sys.path.insert(0, str(script.parent))
    os.chdir(script.parent)
    sys.argv = [str(script), *argv[3:]]
    with log_path.open("a", encoding="utf-8", buffering=1) as stream:
        sys.stdout = stream
        sys.stderr = stream
        try:
            runpy.run_path(str(script), run_name="__main__")
            return 0
        except SystemExit as exc:
            return int(exc.code) if isinstance(exc.code, int) else 0
        except BaseException:
            import traceback
            traceback.print_exc()
            return 1


class ProgramHub(tk.Tk):
    def __init__(self, screenshot: str | None = None) -> None:
        super().__init__()
        self.title("Python-GUI — Program Workbench")
        self.geometry("1180x760")
        self.minsize(820, 560)
        self.configure(background="#101827")
        self.process: subprocess.Popen | None = None
        self.log_path: Path | None = None
        self._last_log_size = 0
        self.query = tk.StringVar()
        self.arguments = tk.StringVar()
        self.status = tk.StringVar(value="Loading the repository program catalog…")
        self.programs = self._load_programs()
        self.visible: list[dict] = []
        self._build()
        self._populate()
        if screenshot:
            self.after(1400, lambda: self._capture_and_exit(screenshot))

    def _load_programs(self) -> list[dict]:
        items: dict[str, dict] = {}
        for file in (PROGRAMS_FILE, GENERATED_FILE):
            try:
                data = json.loads(file.read_text(encoding="utf-8"))
                rows = data.get("programs", data.get("entrypoints", []))
                for item in rows:
                    key = item.get("id") or f'{item.get("repo")}:{item.get("path")}'
                    items[key] = item
            except (OSError, ValueError, TypeError):
                continue
        return sorted(items.values(), key=lambda x: (x.get("repo", ""), x.get("name", "")))

    def _build(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#101827")
        style.configure("TLabel", background="#101827", foreground="#e6edf7")
        style.configure("Header.TLabel", font=("TkDefaultFont", 17, "bold"), foreground="#7dd3fc")
        style.configure("TButton", padding=6)
        top = ttk.Frame(self, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text="Python Program Workbench", style="Header.TLabel").pack(side="left")
        ttk.Label(top, text="Repository tools · source catalog · GUI runner").pack(side="left", padx=16)
        for label, action in (("Minimize", self.iconify), ("Maximize", self._maximize), ("Restore", self._restore)):
            ttk.Button(top, text=label, command=action).pack(side="right", padx=3)

        search = ttk.Frame(self, padding=(12, 0, 12, 10))
        search.pack(fill="x")
        ttk.Label(search, text="Filter programs").pack(side="left")
        entry = ttk.Entry(search, textvariable=self.query, width=46)
        entry.pack(side="left", padx=8, fill="x", expand=True)
        entry.bind("<KeyRelease>", lambda _event: self._populate())
        ttk.Button(search, text="Open repository", command=self._open_repository).pack(side="right")

        pane = ttk.Panedwindow(self, orient="horizontal")
        pane.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        left = ttk.Frame(pane, padding=(0, 0, 8, 0))
        right = ttk.Frame(pane, padding=(8, 0, 0, 0))
        pane.add(left, weight=1)
        pane.add(right, weight=3)
        self.listbox = tk.Listbox(left, exportselection=False, background="#172235", foreground="#e6edf7",
                                  selectbackground="#155e75", borderwidth=0, highlightthickness=0)
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.listbox.yview)
        scroll.pack(side="right", fill="y")
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.bind("<<ListboxSelect>>", lambda _event: self._show_details())

        ttk.Label(right, text="Program details", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        self.details = ScrolledText(right, height=8, wrap="word", background="#172235", foreground="#e6edf7",
                                    insertbackground="#e6edf7", borderwidth=0)
        self.details.pack(fill="both", expand=False, pady=(6, 8))
        argsrow = ttk.Frame(right)
        argsrow.pack(fill="x", pady=(0, 6))
        ttk.Label(argsrow, text="Arguments").pack(side="left")
        ttk.Entry(argsrow, textvariable=self.arguments).pack(side="left", fill="x", expand=True, padx=8)
        actions = ttk.Frame(right)
        actions.pack(fill="x", pady=(0, 8))
        ttk.Button(actions, text="Run selected", command=self._run_selected).pack(side="left")
        ttk.Button(actions, text="Stop", command=self._stop).pack(side="left", padx=6)
        ttk.Button(actions, text="Preview source", command=self._preview_source).pack(side="left")
        ttk.Button(actions, text="Open GitHub", command=self._open_source).pack(side="left", padx=6)
        ttk.Button(actions, text="Clear output", command=self._clear_output).pack(side="right")
        ttk.Label(right, text="Execution output").pack(anchor="w")
        self.output = ScrolledText(right, height=14, wrap="word", background="#0b1220", foreground="#cbd5e1",
                                   insertbackground="#e6edf7", borderwidth=0)
        self.output.pack(fill="both", expand=True, pady=(6, 0))
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w", padding=7).pack(fill="x", side="bottom")

    def _maximize(self) -> None:
        try:
            self.state("zoomed")
        except tk.TclError:
            try:
                self.attributes("-zoomed", True)
            except tk.TclError:
                self.geometry("1400x900")

    def _restore(self) -> None:
        try:
            self.state("normal")
        except tk.TclError:
            self.attributes("-zoomed", False)
        self.geometry("1180x760")

    def _populate(self) -> None:
        needle = self.query.get().casefold()
        self.visible = [p for p in self.programs if needle in " ".join(
            str(p.get(k, "")) for k in ("name", "repo", "path", "description", "kind", "risk")
        ).casefold()]
        self.listbox.delete(0, tk.END)
        for item in self.visible:
            risk = " · REVIEW" if item.get("risk") in {"review", "restricted"} else ""
            self.listbox.insert(tk.END, f'{item.get("name", item.get("path"))}  [{item.get("repo")}]' + risk)
        if self.visible:
            self.listbox.selection_set(0)
            self._show_details()
        else:
            self._set_details("No programs match this filter.")
            self.status.set("No matching program.")

    def _selected(self) -> dict | None:
        selection = self.listbox.curselection()
        return self.visible[selection[0]] if selection and selection[0] < len(self.visible) else None

    def _set_details(self, value: str) -> None:
        self.details.configure(state="normal")
        self.details.delete("1.0", tk.END)
        self.details.insert("1.0", value)
        self.details.configure(state="disabled")

    def _relative_path(self, item: dict) -> Path:
        return Path(str(item.get("repo", ""))) / Path(str(item.get("path", "")))

    def _local_path(self, item: dict) -> Path:
        return DATA_ROOT / self._relative_path(item)

    def _show_details(self) -> None:
        item = self._selected()
        if not item:
            return
        local = self._local_path(item)
        risk = item.get("risk", "review")
        url = item.get("url") or f"https://github.com/amerhwitat/{item.get('repo', '')}/blob/main/{item.get('path', '')}"
        details = (
            f'{item.get("name", "Python program")}\n'
            f'Repository: amerhwitat/{item.get("repo", "")}\n'
            f'Path: {item.get("path", "")}\n'
            f'Type: {item.get("kind", "python")}\n'
            f'Risk/review: {risk}\n'
            f'Local source: {local}\n\n'
            f'{item.get("description", "Discovered Python entry point.")}\n\n'
            f"GitHub: {url}\\n\\n"
            "Execution runs local source code. Review the source and its dependencies before running. "
            "Private-key guessing, credential cracking and brute-force tools are blocked by this launcher."
        )
        self._set_details(details)
        self.status.set(f'{item.get("repo")}: {item.get("path")}')

    def _open_repository(self) -> None:
        item = self._selected()
        if item:
            webbrowser.open(f'https://github.com/amerhwitat/{item.get("repo", "")}')

    def _open_source(self) -> None:
        item = self._selected()
        if item:
            webbrowser.open(item.get("url") or f'https://github.com/amerhwitat/{item.get("repo", "")}/blob/main/{item.get("path", "")}')

    def _preview_source(self) -> None:
        item = self._selected()
        if not item:
            return
        path = self._local_path(item)
        if not path.is_file():
            messagebox.showinfo("Source not collected", f"Run collect_convert.py or download the source repository first.\n\n{path}")
            return
        window = tk.Toplevel(self)
        window.title(f'Source preview — {item.get("name", path.name)}')
        window.geometry("920x680")
        view = ScrolledText(window, wrap="none", background="#0b1220", foreground="#cbd5e1")
        view.pack(fill="both", expand=True)
        try:
            view.insert("1.0", path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError) as exc:
            view.insert("1.0", f"Could not read source: {exc}")
        view.configure(state="disabled")

    def _run_selected(self) -> None:
        item = self._selected()
        if not item:
            return
        if item.get("risk") == "restricted":
            messagebox.showwarning("Execution blocked", "This entry is classified as restricted security/credential tooling. The launcher will not execute it.")
            return
        if self.process and self.process.poll() is None:
            messagebox.showinfo("Already running", "Stop the current program before launching another.")
            return
        relative = self._relative_path(item)
        source = DATA_ROOT / relative
        if not source.is_file():
            messagebox.showinfo("Source not collected", f"Collect the repository sources first. Expected:\n{source}")
            return
        if not messagebox.askyesno("Run local program", f"Run this local Python source?\n\n{relative}\n\nReview its source and trust its filesystem/network behavior before continuing."):
            return
        try:
            args = shlex.split(self.arguments.get())
        except ValueError as exc:
            messagebox.showerror("Arguments invalid", str(exc))
            return
        handle, name = tempfile.mkstemp(prefix="python-gui-", suffix=".log")
        os.close(handle)
        self.log_path = Path(name)
        if getattr(sys, "frozen", False):
            command = [sys.executable, "--_run-script", relative.as_posix(), str(self.log_path), *args]
        else:
            command = [sys.executable, str(Path(__file__).resolve()), "--_run-script", relative.as_posix(), str(self.log_path), *args]
        try:
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0
            self.process = subprocess.Popen(command, cwd=str(DATA_ROOT), creationflags=flags)
            self._last_log_size = 0
            self.output.delete("1.0", tk.END)
            self.status.set(f'Running {item.get("name", relative.name)}…')
            self.after(350, self._poll)
        except OSError as exc:
            messagebox.showerror("Launch failed", str(exc))

    def _poll(self) -> None:
        if self.log_path and self.log_path.exists():
            try:
                data = self.log_path.read_text(encoding="utf-8", errors="replace")
                if len(data) != self._last_log_size:
                    self.output.delete("1.0", tk.END)
                    self.output.insert("1.0", data[-100000:])
                    self.output.see(tk.END)
                    self._last_log_size = len(data)
            except OSError:
                pass
        if self.process and self.process.poll() is None:
            self.after(350, self._poll)
        else:
            code = self.process.returncode if self.process else None
            self.status.set(f"Program finished (exit code {code}).")

    def _stop(self) -> None:
        if self.process and self.process.poll() is None:
            self.process.terminate()
            self.status.set("Stop requested.")
        else:
            self.status.set("No program is running.")

    def _clear_output(self) -> None:
        self.output.delete("1.0", tk.END)

    def _capture_and_exit(self, destination: str) -> None:
        try:
            from PIL import ImageGrab
            target = Path(destination)
            target.parent.mkdir(parents=True, exist_ok=True)
            ImageGrab.grab().save(target)
            self.status.set(f"Screenshot saved: {target}")
        except Exception as exc:
            self.status.set(f"Screenshot capture unavailable: {exc}")
        self.after(500, self.destroy)


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--_run-script":
        return run_child(sys.argv[1:])
    screenshot = None
    if len(sys.argv) > 2 and sys.argv[1] == "--screenshot":
        screenshot = sys.argv[2]
    ProgramHub(screenshot=screenshot).mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
