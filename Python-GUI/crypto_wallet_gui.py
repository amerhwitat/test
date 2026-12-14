"""Crypto & Wallet source launcher for Python-GUI.

This catalog indexes discovered Python entry points and provides safe local launching.
It never asks for seed phrases or private keys.
"""
from __future__ import annotations
import json, subprocess, sys, tkinter as tk, webbrowser
from pathlib import Path
from tkinter import ttk, messagebox

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "crypto_wallet_sources.json"

class CryptoWalletGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python-GUI — Crypto & Wallet")
        self.geometry("1000x650")
        self.items = json.loads(CATALOG.read_text(encoding="utf-8"))["sources"]
        self.query = tk.StringVar()
        self.status = tk.StringVar(value="Select an indexed source.")
        bar = ttk.Frame(self, padding=10); bar.pack(fill="x")
        ttk.Label(bar, text="Filter").pack(side="left")
        e = ttk.Entry(bar, textvariable=self.query); e.pack(side="left", fill="x", expand=True, padx=8)
        e.bind("<KeyRelease>", lambda _e: self.populate())
        pane = ttk.Panedwindow(self, orient="horizontal"); pane.pack(fill="both", expand=True, padx=10, pady=5)
        left=ttk.Frame(pane); right=ttk.Frame(pane, padding=10); pane.add(left,weight=1); pane.add(right,weight=2)
        self.list= tk.Listbox(left, exportselection=False); self.list.pack(fill="both",expand=True)
        self.list.bind("<<ListboxSelect>>",lambda _e:self.details())
        self.info=tk.Text(right,wrap="word",state="disabled"); self.info.pack(fill="both",expand=True)
        buttons=ttk.Frame(right); buttons.pack(fill="x",pady=8)
        ttk.Button(buttons,text="Open source on GitHub",command=self.open_source).pack(side="left")
        ttk.Button(buttons,text="Run local file",command=self.run_local).pack(side="left",padx=8)
        ttk.Label(self,textvariable=self.status,relief="sunken",anchor="w",padding=6).pack(fill="x",side="bottom")
        self.populate()
    def populate(self):
        q=self.query.get().casefold()
        self.visible=[x for x in self.items if q in (x["name"]+" "+x["repo"]+" "+x.get("description","")).casefold()]
        self.list.delete(0,tk.END)
        for x in self.visible:self.list.insert(tk.END,f'{x["name"]} — {x["repo"]}')
        if self.visible:self.list.selection_set(0);self.details()
    def selected(self):
        s=self.list.curselection()
        return self.visible[s[0]] if s else None
    def details(self):
        x=self.selected()
        if not x:return
        local=ROOT/"collected"/x["repo"]/x["path"]
        text=f'{x["name"]}\nRepository: amerhwitat/{x["repo"]}\nPath: {x["path"]}\nRisk/review: {x.get("risk","review")}\n\n{x.get("description","")}\n\nGitHub: {x["url"]}\nLocal copy: {local}\n\nSafety: use only keys/wallets you own. Never enter seed phrases or private keys into this GUI.'
        self.info.configure(state="normal");self.info.delete("1.0",tk.END);self.info.insert("1.0",text);self.info.configure(state="disabled")
        self.status.set("Local run is enabled only when the collector has copied the file.")
    def open_source(self):
        x=self.selected()
        if x:webbrowser.open(x["url"])
    def run_local(self):
        x=self.selected()
        if not x:return
        p=ROOT/"collected"/x["repo"]/x["path"]
        if not p.is_file():
            messagebox.showinfo("Not collected",f"Run collect_convert.py first. Expected file:\n{p}");return
        if x.get("risk") == "restricted":
            messagebox.showwarning("Execution blocked", "This source is classified as private-key or credential-recovery tooling. The launcher will not execute it.")
            return
        if not messagebox.askyesno("Run source",f"Run this Python file?\n{p}\n\nReview it first; source code may perform network or filesystem actions."):return
        try: subprocess.Popen([sys.executable,str(p)],cwd=str(p.parent))
        except OSError as exc:messagebox.showerror("Launch failed",str(exc))
if __name__=="__main__": CryptoWalletGUI().mainloop()
