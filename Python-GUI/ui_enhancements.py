"""Professional appearance and smart dataset import enhancements for Chimera GUI."""
import json, tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

PALETTES = {
 "Dark": {"bg":"#111827","panel":"#1f2937","surface":"#273449","fg":"#e5e7eb","muted":"#9ca3af","accent":"#60a5fa","accent_fg":"#0b1220","field":"#111827","select":"#1d4ed8"},
 "Light": {"bg":"#f3f6fb","panel":"#ffffff","surface":"#e8eef7","fg":"#172033","muted":"#64748b","accent":"#2563eb","accent_fg":"#ffffff","field":"#ffffff","select":"#bfdbfe"},
 "Midnight": {"bg":"#0b1020","panel":"#141b34","surface":"#202a4a","fg":"#e6eaff","muted":"#9ba8d1","accent":"#8b9cff","accent_fg":"#10152a","field":"#0b1020","select":"#3949ab"},
 "Emerald": {"bg":"#10221e","panel":"#18352d","surface":"#21483c","fg":"#e0f2e9","muted":"#a7c4b5","accent":"#34d399","accent_fg":"#08251b","field":"#10221e","select":"#166534"},
 "Rose": {"bg":"#24151d","panel":"#38212d","surface":"#4a2a39","fg":"#fce7f3","muted":"#d6a9bd","accent":"#fb7185","accent_fg":"#2a1018","field":"#24151d","select":"#9f1239"},
 "Solarized": {"bg":"#002b36","panel":"#073642","surface":"#0b4654","fg":"#eee8d5","muted":"#93a1a1","accent":"#2aa198","accent_fg":"#002b36","field":"#002b36","select":"#586e75"},
 "Ocean": {"bg":"#0b1b2b","panel":"#122b43","surface":"#1b3d5b","fg":"#e6f4ff","muted":"#9bb8ce","accent":"#38bdf8","accent_fg":"#062033","field":"#091827","select":"#075985"},
 "Graphite": {"bg":"#202124","panel":"#292a2d","surface":"#383a3f","fg":"#f1f3f4","muted":"#bdc1c6","accent":"#fbbc04","accent_fg":"#202124","field":"#17181a","select":"#5f4b00"},
 "Lavender": {"bg":"#1e1b2e","panel":"#2a2540","surface":"#393252","fg":"#f2edff","muted":"#c2b8df","accent":"#c4b5fd","accent_fg":"#211a38","field":"#171426","select":"#5b4b91"},
 "High Contrast": {"bg":"#000000","panel":"#101010","surface":"#252525","fg":"#ffffff","muted":"#eeeeee","accent":"#00e5ff","accent_fg":"#000000","field":"#000000","select":"#005f73"},
 "Nord": {"bg":"#2e3440","panel":"#3b4252","surface":"#434c5e","fg":"#eceff4","muted":"#d8dee9","accent":"#88c0d0","accent_fg":"#202a35","field":"#2e3440","select":"#4c657a"},
 "Arctic": {"bg":"#edf3f8","panel":"#ffffff","surface":"#dce7f0","fg":"#1e293b","muted":"#64748b","accent":"#0e7490","accent_fg":"#ffffff","field":"#ffffff","select":"#bae6fd"},
 "Forest": {"bg":"#14231d","panel":"#1d3329","surface":"#294638","fg":"#e8f5ec","muted":"#a9c5b3","accent":"#86c99a","accent_fg":"#102018","field":"#101d17","select":"#315c42"},
 "Sunset": {"bg":"#251b2b","panel":"#38243c","surface":"#50314c","fg":"#fff1e8","muted":"#d9b7c9","accent":"#ff9e72","accent_fg":"#321b24","field":"#1c1422","select":"#814b62"},
 "Monokai": {"bg":"#272822","panel":"#34352f","surface":"#414239","fg":"#f8f8f2","muted":"#cfcfc2","accent":"#a6e22e","accent_fg":"#202116","field":"#1e1f1a","select":"#56583f"},
}
def install(App, gui_module):
    original_ui=App._ui
    original_bulk=App._bulk_audit
    def apply_theme(self, name):
        palette=PALETTES.get(name,PALETTES["Dark"])
        self._palette=palette
        style=ttk.Style(self)
        try: style.theme_use("clam")
        except tk.TclError: pass
        style.configure(".",font=("Segoe UI",10),background=palette["bg"],foreground=palette["fg"])
        style.configure("TFrame",background=palette["bg"])
        style.configure("TLabel",background=palette["bg"],foreground=palette["fg"])
        style.configure("TLabelframe",background=palette["bg"],foreground=palette["fg"],bordercolor=palette["surface"])
        style.configure("TLabelframe.Label",background=palette["bg"],foreground=palette["accent"],font=("Segoe UI",10,"bold"))
        style.configure("TButton",background=palette["surface"],foreground=palette["fg"],padding=(12,7),borderwidth=0)
        style.map("TButton",background=[("active",palette["accent"]),("pressed",palette["accent"])],foreground=[("active",palette["accent_fg"]),("pressed",palette["accent_fg"])])
        style.configure("TEntry",fieldbackground=palette["field"],foreground=palette["fg"],insertcolor=palette["fg"],padding=7)
        style.configure("TCombobox",fieldbackground=palette["field"],background=palette["surface"],foreground=palette["fg"],arrowcolor=palette["fg"],padding=6)
        style.map("TCombobox",fieldbackground=[("readonly",palette["field"])],foreground=[("readonly",palette["fg"])])
        style.configure("TNotebook",background=palette["bg"],borderwidth=0,tabmargins=(3,4,3,0))
        style.configure("TNotebook.Tab",background=palette["surface"],foreground=palette["muted"],padding=(13,8),font=("Segoe UI",9,"bold"))
        style.map("TNotebook.Tab",background=[("selected",palette["accent"])],foreground=[("selected",palette["accent_fg"])])
        style.configure("Treeview",background=palette["field"],fieldbackground=palette["field"],foreground=palette["fg"],rowheight=28,borderwidth=0)
        style.configure("Treeview.Heading",background=palette["surface"],foreground=palette["fg"],font=("Segoe UI",9,"bold"),padding=7)
        style.map("Treeview",background=[("selected",palette["select"])],foreground=[("selected",palette["fg"])])
        style.configure("TProgressbar",background=palette["accent"],troughcolor=palette["surface"])
        style.configure("TSeparator",background=palette["surface"])
        style.configure("Vertical.TScrollbar",background=palette["surface"],troughcolor=palette["bg"],arrowcolor=palette["fg"])
        style.configure("Horizontal.TScrollbar",background=palette["surface"],troughcolor=palette["bg"],arrowcolor=palette["fg"])
        style.configure("Status.TLabel",background=palette["panel"],foreground=palette["muted"],padding=(9,5))
        style.configure("Accent.TButton",background=palette["accent"],foreground=palette["accent_fg"],padding=(13,8),font=("Segoe UI",10,"bold"))
        self.configure(background=palette["bg"])
        def paint(widget):
            try:
                if isinstance(widget,tk.Text):
                    widget.configure(background=palette["field"],foreground=palette["fg"],insertbackground=palette["fg"],selectbackground=palette["select"],selectforeground=palette["fg"],relief="flat",borderwidth=1,highlightthickness=1,highlightbackground=palette["surface"])
                elif isinstance(widget,tk.Entry):
                    widget.configure(background=palette["field"],foreground=palette["fg"],insertbackground=palette["fg"],selectbackground=palette["select"],relief="flat")
                elif isinstance(widget,tk.Listbox):
                    widget.configure(background=palette["field"],foreground=palette["fg"],selectbackground=palette["select"],selectforeground=palette["fg"],relief="flat",highlightthickness=1,highlightbackground=palette["surface"])
                elif isinstance(widget,tk.Frame):
                    widget.configure(background=palette["bg"])
            except tk.TclError: pass
            for child in widget.winfo_children(): paint(child)
        paint(self)
        self._active_theme=name
    def choose_theme(self, *_):
        selected=self.theme_var.get()
        apply_theme(self,selected)
        try:
            path=gui_module.ROOT/"settings.json"
            path.write_text(json.dumps({"theme":selected},indent=2),encoding="utf-8")
        except Exception: pass
        self.status.set(f"Appearance changed to {selected}")
    def enhanced_ui(self):
        original_ui(self)
        # The dedicated recovery workspace is added to the notebook created by the base UI.
        notebook=next((child for child in self.winfo_children() if isinstance(child,ttk.Notebook)),None)
        if notebook is not None:
            recovery=ttk.Frame(notebook,padding=14)
            notebook.add(recovery,text="Recovery & Spendability")
            ttk.Label(recovery,text="WALLET RECOVERY & SPENDABILITY",font=("Segoe UI",15,"bold")).pack(anchor="w")
            ttk.Label(recovery,text="Diagnostics for wallets you own. No arbitrary key search, private-key extraction, transaction signing or broadcasting. Restore a lost wallet using its original wallet app/hardware device and your own verified backup phrase or recovery file; never paste secrets into this tool.",wraplength=950).pack(anchor="w",pady=(5,12))
            controls=ttk.Frame(recovery);controls.pack(fill="x",pady=5)
            ttk.Button(controls,text="Analyze UTXO JSON…",command=lambda:self._recovery_utxo()).pack(side="left",padx=(0,6))
            ttk.Button(controls,text="Audit signature CSV…",command=lambda:self._recovery_signatures()).pack(side="left",padx=6)
            self.recovery_text=tk.Text(recovery,height=24,wrap="word");self.recovery_text.pack(fill="both",expand=True,pady=8)
            self.recovery_text.insert("end","UTXO diagnostics classify immature coinbase outputs, wallet-reported locked/unsolvable outputs, unconfirmed outputs, dust and fee-economics concerns. They do not unlock consensus-locked funds.\n\nSignature audit checks repeated ECDSA r values in a CSV from your own wallet. It flags possible nonce reuse but does not derive or reveal a private key.\n\nPrivacy: both audits run locally. Do not include seed phrases, WIF private keys, raw wallet backups, passwords or API credentials in these files.\n")
        settings={}
        try: settings=json.loads((gui_module.ROOT/"settings.json").read_text(encoding="utf-8"))
        except Exception: pass
        bar=ttk.Frame(self,padding=(14,4,14,7))
        children=self.winfo_children()
        before=children[0] if children else None
        bar.pack(fill="x",side="top",before=before)
        ttk.Label(bar,text="APPEARANCE").pack(side="left",padx=(0,8))
        self.theme_var=tk.StringVar(value=settings.get("theme","Dark") if settings.get("theme") in PALETTES else "Dark")
        selector=ttk.Combobox(bar,textvariable=self.theme_var,values=list(PALETTES),state="readonly",width=14)
        selector.pack(side="left")
        selector.bind("<<ComboboxSelected>>",lambda event:choose_theme(self))
        ttk.Label(bar,text="Choose a workspace palette").pack(side="left",padx=10)
        apply_theme(self,self.theme_var.get())
    def enhanced_bulk_audit(self):
        try:
            from wallet_dataset import inspect_wallet_dataset
            report=inspect_wallet_dataset(self.bulk_path.get())
            self.bulk_addresses=report["addresses"]
            self.bulk_dataset_report=report
            reports=gui_module.ROOT/"reports"
            reports.mkdir(exist_ok=True)
            from datetime import datetime, timezone
            stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            safe_report={k:v for k,v in report.items() if k!="rows"}
            safe_report["rows"]=[{k:v for k,v in row.items() if k not in ("private_key","secret","seed","mnemonic")} for row in report["rows"]]
            (reports/f"wallet-dataset-{stamp}.json").write_text(json.dumps(safe_report,indent=2),encoding="utf-8")
            if getattr(self,"bulk_lists_frame",None) is not None:
                self.bulk_lists_frame.destroy()
            self.bulk_lists_frame=ttk.LabelFrame(self.tabs["Bulk Address Audit"],text="Detected public data",padding=8)
            self.bulk_lists_frame.pack(fill="x",before=self.bulk_text,pady=(5,8))
            columns=ttk.Frame(self.bulk_lists_frame);columns.pack(fill="x",expand=True)
            self.bulk_list_widgets={}
            private_summary = (["Private-key column detected — values redacted"]
                               if report["private_key_column_detected"]
                               else ["No private-key column detected"])
            list_sources = (
                ("Public addresses", "addresses", report["addresses"]),
                ("Public keys", "public_keys", report["public_keys"]),
                ("Transactions", "transactions", report["transactions"]),
                ("Private-key fields", "private_keys", private_summary),
            )
            for title,key,values in list_sources:
                pane=ttk.Frame(columns);pane.pack(side="left",fill="both",expand=True,padx=4)
                count = int(report["private_key_column_detected"]) if key == "private_keys" else len(values)
                ttk.Label(pane,text=f"{title} · {count}",font=("Segoe UI",9,"bold")).pack(anchor="w")
                listing=tk.Listbox(pane,height=4,exportselection=False)
                listing.pack(fill="both",expand=True)
                for value in values: listing.insert("end",value)
                self.bulk_list_widgets[key]=listing
            self.bulk_text.delete("1.0","end")
            self.bulk_text.insert("end",f"SMART IMPORT · {report['file']}\n")
            self.bulk_text.insert("end",f"Detected headers: {', '.join(report['detected_fields']) or 'none (TXT line mode)'}\n")
            self.bulk_text.insert("end",f"Rows: {len(report['rows'])} | Public addresses: {len(report['addresses'])} | Public keys: {len(report['public_keys'])} | Transaction IDs: {len(report['transactions'])}\n")
            if report["private_key_column_detected"]:
                self.bulk_text.insert("end","Private-key column detected. Secret cells are discarded after parsing; no private-key values are displayed, stored, exported, derived from, trained on, or sent to explorers.\n")
            self.bulk_text.insert("end","\nPUBLIC ADDRESSES\n")
            for item in report["rows"]:
                if item["address"]: self.bulk_text.insert("end",f"Row {item['row']}: {item['address']}  |  {item['address_type']}\n")
            self.bulk_text.insert("end","\nPUBLIC KEYS\n")
            for item in report["rows"]:
                if item["public_key"]:
                    self.bulk_text.insert("end",f"Row {item['row']}: {item['public_key'][:20]}…  |  {item['public_key_type']}\n")
                    for form,address in item["derived_public_addresses"].items():
                        self.bulk_text.insert("end",f"    {form}: {address}\n")
                    if item["matching_public_key_address_forms"]:
                        self.bulk_text.insert("end",f"    MATCHES: {', '.join(item['matching_public_key_address_forms'])}\n")
            self.bulk_text.insert("end","\nTRANSACTIONS\n")
            for tx in report["transactions"]: self.bulk_text.insert("end",tx+"\n")
            self.bulk_text.insert("end","\nBalance lookups use only validated public addresses.\n")
            self.status.set(f"Smart import complete — {len(report['rows'])} rows")
        except Exception as exc:
            messagebox.showerror("Smart import failed",str(exc))
    def recovery_utxo(self):
        path=filedialog.askopenfilename(filetypes=[("UTXO JSON","*.json"),("All files","*.*")])
        if not path:return
        try:
            from wallet_recovery import analyze_utxo_file
            results=analyze_utxo_file(path)
            self.recovery_text.delete("1.0","end")
            self.recovery_text.insert("end",json.dumps(results,indent=2)+"\\n\\nDiagnostic only: confirm every result with your own full-node or trusted wallet before taking action.")
            self.status.set(f"Analyzed {len(results)} UTXOs locally")
        except Exception as exc:messagebox.showerror("UTXO analysis failed",str(exc))
    def recovery_signatures(self):
        path=filedialog.askopenfilename(filetypes=[("Signature CSV","*.csv"),("All files","*.*")])
        if not path:return
        try:
            from wallet_recovery import detect_repeated_signature_r
            result=detect_repeated_signature_r(path)
            self.recovery_text.delete("1.0","end")
            self.recovery_text.insert("end",json.dumps(result,indent=2))
            self.status.set(f"Signature audit complete — {result['repeated_r_groups']} repeated-r groups")
        except Exception as exc:messagebox.showerror("Signature audit failed",str(exc))
    App._ui=enhanced_ui
    App._bulk_audit=enhanced_bulk_audit
    App._recovery_utxo=recovery_utxo
    App._recovery_signatures=recovery_signatures
