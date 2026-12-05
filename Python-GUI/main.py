"""Python-GUI: browse the Python source inventory for the connected repositories.
Requires Python 3.14+. Standard-library-only Tkinter GUI.
"""
from __future__ import annotations

import json
import tkinter as tk
from pathlib import Path
from tkinter import ttk, messagebox
import webbrowser

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "sources.json"

class PythonCatalogGUI(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Python-GUI — Repository Source Catalog")
        self.geometry("900x580")
        self.minsize(680, 420)
        try:
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            self.repos = data["repositories"]
        except (OSError, ValueError, KeyError) as exc:
            messagebox.showerror("Catalog error", f"Cannot load sources.json: {exc}")
            self.repos = []
        self.query = tk.StringVar()
        self.status = tk.StringVar(value="Select a repository to view its inventory.")
        self._build()
        self._populate()

    def _build(self) -> None:
        top = ttk.Frame(self, padding=12)
        top.pack(fill="x")
        ttk.Label(top, text="Filter repositories").pack(side="left")
        entry = ttk.Entry(top, textvariable=self.query, width=42)
        entry.pack(side="left", padx=8, fill="x", expand=True)
        entry.bind("<KeyRelease>", lambda _event: self._populate())
        ttk.Button(top, text="Open selected repo", command=self._open_repo).pack(side="right")

        body = ttk.Panedwindow(self, orient="horizontal")
        body.pack(fill="both", expand=True, padx=12, pady=(0, 10))
        left = ttk.Frame(body)
        right = ttk.Frame(body, padding=(12, 0, 0, 0))
        body.add(left, weight=1)
        body.add(right, weight=2)

        self.listbox = tk.Listbox(left, exportselection=False)
        self.listbox.pack(side="left", fill="both", expand=True)
        scroll = ttk.Scrollbar(left, orient="vertical", command=self.listbox.yview)
        scroll.pack(side="right", fill="y")
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.bind("<<ListboxSelect>>", lambda _event: self._show_details())

        ttk.Label(right, text="Repository details", font=("TkDefaultFont", 12, "bold")).pack(anchor="w")
        self.details = tk.Text(right, wrap="word", height=18, state="disabled")
        self.details.pack(fill="both", expand=True, pady=8)
        actions = ttk.Frame(right)
        actions.pack(fill="x")
        ttk.Button(actions, text="Open GitHub repository", command=self._open_repo).pack(side="left")
        ttk.Button(actions, text="Copy repository URL", command=self._copy_url).pack(side="left", padx=8)
        ttk.Label(self, textvariable=self.status, relief="sunken", anchor="w", padding=6).pack(fill="x", side="bottom")

    def _populate(self) -> None:
        needle = self.query.get().casefold()
        self.visible = [r for r in self.repos if needle in r["name"].casefold()]
        self.listbox.delete(0, tk.END)
        for repo in self.visible:
            self.listbox.insert(tk.END, f'{repo["name"]}  ({repo["python_files"]} .py)')
        if self.visible:
            self.listbox.selection_set(0)
            self._show_details()
        else:
            self._set_details("No matching repositories.")

    def _selected(self):
        selection = self.listbox.curselection()
        return self.visible[selection[0]] if selection and selection[0] < len(self.visible) else None

    def _set_details(self, text: str) -> None:
        self.details.configure(state="normal")
        self.details.delete("1.0", tk.END)
        self.details.insert("1.0", text)
        self.details.configure(state="disabled")

    def _show_details(self) -> None:
        repo = self._selected()
        if not repo:
            return
        url = f'https://github.com/amerhwitat/{repo["name"]}'
        details = (
            f'Repository: amerhwitat/{repo["name"]}\n'
            f'Python files: {repo["python_files"]}\n'
            f'Dependency/build metadata files: {repo["dependency_files"]}\n'
            f'Visibility: {repo.get("visibility", "public")}\n\n'
            f'{url}\n\n'
            "This catalog is an inventory, not a claim that each project has been "
            "ported or tested on Python 3.14. Use each source repository's own "
            "dependency and runtime instructions."
        )
        self._set_details(details)
        self.status.set(f'{repo["name"]}: {repo["python_files"]} Python files indexed.')

    def _open_repo(self) -> None:
        repo = self._selected()
        if repo:
            webbrowser.open(f'https://github.com/amerhwitat/{repo["name"]}')

    def _copy_url(self) -> None:
        repo = self._selected()
        if repo:
            url = f'https://github.com/amerhwitat/{repo["name"]}'
            self.clipboard_clear()
            self.clipboard_append(url)
            self.status.set("Repository URL copied.")

if __name__ == "__main__":
    PythonCatalogGUI().mainloop()
