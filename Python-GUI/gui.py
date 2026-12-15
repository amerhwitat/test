"""Unified desktop GUI: repository/source catalogs, collector, crypto audit and GRU."""
import json, os, shutil, subprocess, threading, webbrowser, zipfile
from datetime import datetime,timezone
from pathlib import Path
import sys
from urllib.parse import quote
import tkinter as tk
from tkinter import ttk,filedialog,messagebox,simpledialog
from core import audit_csv,derive_addresses
from bulk_audit import audit_dataset, check_balances
from training import train, prepare_corpus, sanitize_text
from imported_tools import address_to_scriptpubkey, extract_public_keys_from_tx, HISTORICAL_PERIODS
from io_workbench import inspect_dataset, train_behavior_model, predict_behavior, UnsafeDatasetError
from learning_hub import LearningStore, search_public_knowledge, lookup_address, review_prediction_history, search_local_knowledge
from wallet_explorer import CHAINS, inspect_address, build_payment_request
from wallet_source_audit import audit_path
from tools.repo_python_inventory import build_inventory, write_inventory
RESOURCE=Path(getattr(sys,'_MEIPASS',Path(__file__).resolve().parent))
ROOT=Path.home()/'ChimeraPythonGUIData' if getattr(sys,'frozen',False) else Path(__file__).resolve().parent
ROOT.mkdir(parents=True,exist_ok=True)
class App(tk.Tk):
 def __init__(self):
  super().__init__();self.title('Chimera Python-GUI | Integrated Smart Model Studio');self.geometry('1120x800');self.minsize(900,650);self.icon_cache={};self._set_app_icon()
  self.status=tk.StringVar(value='Ready — local processing');self.key=tk.StringVar();self.csv=tk.StringVar();self._ui()
 def _ui(self):
  top=ttk.Frame(self,padding=14);top.pack(fill='x')
  header=ttk.Frame(top);header.pack(fill='x')
  icon=Path(os.environ.get("CHIMERA_GUI_APP_ICON",RESOURCE/'assets'/'icons'/'chimera.png'))
  try:
   self.brand_icon=tk.PhotoImage(file=str(icon));self.iconphoto(True,self.brand_icon);ttk.Label(header,image=self.brand_icon).pack(side='left',padx=(0,10))
  except Exception:pass
  brand=ttk.Frame(header);brand.pack(side='left',fill='x',expand=True)
  ttk.Label(brand,text='CHIMERA PYTHON-GUI',font=('Segoe UI',18,'bold')).pack(anchor='w')
  ttk.Label(brand,text='Unified crypto · CNN/RNN research · Python source integration').pack(anchor='w')
  profile=ttk.Frame(header);profile.pack(side='right')
  self.avatar_var=tk.StringVar(value='Researcher');self.avatar_images={}
  for key in ('researcher','crypto','neural','systems'):
   try:self.avatar_images[key.title()]=tk.PhotoImage(file=str(RESOURCE/'assets'/'avatars'/f'avatar-{key}.png'))
   except Exception:pass
  self.avatar_display=ttk.Label(profile);self.avatar_display.pack(side='left',padx=5)
  combo=ttk.Combobox(profile,textvariable=self.avatar_var,values=list(self.avatar_images),state='readonly',width=12);combo.pack(side='left');combo.bind('<<ComboboxSelected>>',self._select_avatar)
  self._select_avatar()
  nb=ttk.Notebook(self);nb.pack(fill='both',expand=True,padx=14,pady=8)
  self.tabs={}
  for name in ['Overview','Repositories','Crypto Sources','Collect Sources','CSV Audit','Address Derivation','Bulk Address Audit','Imported Utilities','Python Sources','Repo Python Catalog','Knowledge Base','I/O Reverse Engineering','Learning Hub','Smart Model','Wallet Explorer','Source Security Audit']:
   f=ttk.Frame(nb,padding=14);nb.add(f,text=name);self.tabs[name]=f
  self._add_toolbar(top,nb);self._overview();self._repos();self._python_repo_catalog();self._sources();self._collector();self._audit();self._derive();self._bulk();self._imported_tools();self._source_catalog();self._knowledge_base();self._io_workbench();self._learning_hub();self._rnn();self._wallet_explorer();self._source_security_audit();self._decorate_buttons(self)
  ttk.Label(self,textvariable=self.status,relief='sunken',anchor='w',padding=6).pack(fill='x',side='bottom')
 def _overview(self):
  f=self.tabs['Overview'];ttk.Label(f,text='One desktop application for the Python-GUI project',font=('Segoe UI',16,'bold')).pack(anchor='w')
  for h,d in [('Repository catalog','Browse the indexed amerhwitat repositories and open GitHub pages.'),('Source collection','Clone/update repositories locally and copy Python/dependency files.'),('Crypto research','Verify supplied test-vector CSV files and derive Bitcoin addresses.'),('CNN + RNN research','Train character-level CNN and GRU language models plus synthetic CNN/GRU sequence classifiers.'),('I/O reverse engineering','Fit a safe decision-tree surrogate to non-secret input/output examples and predict outputs for new inputs.'),('Knowledge base','Study cryptography, Bitcoin, CNN, RNN/LSTM/GRU, Transformers, ML, Python, OS, networking, databases and cybersecurity.')]:
   box=ttk.LabelFrame(f,text=h,padding=12);box.pack(fill='x',pady=7);ttk.Label(box,text=d,wraplength=900).pack(anchor='w')
  ttk.Label(f,text='Security: use disposable test vectors only. Never import keys controlling funds. No wallet discovery, unknown-key guessing, or key recovery is implemented.',wraplength=900).pack(anchor='w',pady=12)
 def _tree(self,parent,cols,headings,widths):
  t=ttk.Treeview(parent,columns=cols,show='tree headings',height=19)
  t.heading('#0',text=headings[0]);t.column('#0',width=widths[0])
  for c,h,w in zip(cols,headings[1:],widths[1:]):t.heading(c,text=h);t.column(c,width=w)
  t.pack(fill='both',expand=True,pady=8);return t
 def _repos(self):
  f=self.tabs['Repositories'];ttk.Label(f,text='Indexed GitHub repositories (snapshot 2026-12-15)').pack(anchor='w')
  self.repo_data=json.loads((RESOURCE/'sources.json').read_text())['repositories'];self.repo_tree=self._tree(f,('py','meta','visibility'),('Repository','Python files','Dependency files','Visibility'),(260,110,140,100))
  for r in self.repo_data:self.repo_tree.insert('','end',iid=r['name'],text=r['name'],values=(r.get('python_files',0),r.get('dependency_files',0),r.get('visibility','public')))
  total=sum(r.get('python_files',0) for r in self.repo_data);candidates=sum(r.get('entrypoint_candidates',0) for r in self.repo_data)
  ttk.Label(f,text=f'{total:,} tracked Python files across {len(self.repo_data)} repositories; {candidates} path-based standalone candidates. Review candidates before execution.').pack(anchor='w',pady=5)
  self._asset_button(f,'Open selected repository',self._open_repo,'library-network.png',anchor='w')
 def _open_repo(self):
  s=self.repo_tree.selection()
  if s:webbrowser.open('https://github.com/amerhwitat/'+s[0])
 def _sources(self):
  f=self.tabs['Crypto Sources'];self.source_data=json.loads((RESOURCE/'crypto_wallet_sources.json').read_text())['sources'];self.source_tree=self._tree(f,('repo','path'),('Crypto/wallet source','Repository','Path'),(300,150,500))
  for i,x in enumerate(self.source_data):self.source_tree.insert('','end',iid=str(i),text=x['name'],values=(x['repo'],x['path']))
  ttk.Button(f,text='Open selected source on GitHub',command=self._open_source).pack(anchor='w')
 def _open_source(self):
  s=self.source_tree.selection()
  if s:webbrowser.open(self.source_data[int(s[0])]['url'])
 def _collector(self):
  f=self.tabs['Collect Sources'];ttk.Label(f,text='Collect .py/.pyi and common dependency files from indexed repositories. Git is required; private repositories need local credentials.',wraplength=900).pack(anchor='w')
  ttk.Button(f,text='Collect all indexed repositories',command=self._start_collect).pack(anchor='w',pady=8)
  self.collect_log=tk.Text(f,height=22,wrap='word');self.collect_log.pack(fill='both',expand=True)
 def _start_collect(self):
  if not shutil.which('git'):messagebox.showerror('Git required','Install Git and retry.');return
  if not messagebox.askyesno('Confirm','Clone/update all indexed repositories and copy Python/dependency files locally?'):return
  threading.Thread(target=self._collect,daemon=True).start();self.status.set('Collecting repositories…')
 def _collect(self):
  work=ROOT/'.work';dest=ROOT/'collected';work.mkdir(exist_ok=True);dest.mkdir(exist_ok=True);skip={'.git','.venv','venv','__pycache__','node_modules','dist','build'};meta={'requirements.txt','pyproject.toml','setup.py','setup.cfg','tox.ini','Pipfile','Pipfile.lock','environment.yml','poetry.lock'};report=[]
  for r in self.repo_data:
   name=r['name'];clone=work/name
   try:
    cmd=['git','-C',str(clone),'pull','--ff-only'] if clone.exists() else ['git','clone','--depth','1',f'https://github.com/amerhwitat/{name}.git',str(clone)]
    p=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,timeout=240)
    if p.returncode:raise RuntimeError(p.stdout[-500:])
    target=dest/name;target.mkdir(parents=True,exist_ok=True);count=0
    for src in clone.rglob('*'):
     if not src.is_file() or any(x in skip for x in src.parts) or (src.suffix.lower() not in {'.py','.pyi'} and src.name not in meta):continue
     out=target/src.relative_to(clone);out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,out);count+=1
    report.append({'repository':name,'status':'collected','files':count});self.after(0,lambda n=name,c=count:self.collect_log.insert('end',f'{n}: {c} files\n'))
   except Exception as e:report.append({'repository':name,'status':'failed','error':str(e)[:400]});self.after(0,lambda n=name,e=str(e)[:250]:self.collect_log.insert('end',f'{n}: FAILED {e}\n'))
  (ROOT/'collection-report.json').write_text(json.dumps({'generated_at':datetime.now(timezone.utc).isoformat(),'repositories':report},indent=2));self.after(0,lambda:self.status.set('Collection finished — collection-report.json'))
 def _audit(self):
  f=self.tabs['CSV Audit'];ttk.Label(f,text='CSV columns: private_key,address. Key values are excluded from reports.').pack(anchor='w')
  row=ttk.Frame(f);row.pack(fill='x',pady=8);ttk.Entry(row,textvariable=self.csv).pack(side='left',fill='x',expand=True);ttk.Button(row,text='Browse',command=self._browse).pack(side='left',padx=5);ttk.Button(row,text='Audit',command=self._run_audit).pack(side='left')
  self.audit_text=tk.Text(f,height=22);self.audit_text.pack(fill='both',expand=True)
 def _browse(self):
  p=filedialog.askopenfilename(filetypes=[('CSV','*.csv')]);self.csv.set(p) if p else None
 def _run_audit(self):
  try:r=audit_csv(self.csv.get())
  except Exception as e:messagebox.showerror('Audit error',str(e));return
  summary={k:v for k,v in r.items() if k!='records'};self.audit_text.delete('1.0','end');self.audit_text.insert('end',json.dumps(summary,indent=2)+'\n')
  for x in r['records']:self.audit_text.insert('end',f"Line {x['line']}: {x['status']}\n")
  if messagebox.askyesno('Export','Save JSON audit report?'):
   p=filedialog.asksaveasfilename(defaultextension='.json');self._save(p,r) if p else None
 def _derive(self):
  f=self.tabs['Address Derivation'];ttk.Label(f,text='Disposable test key only — do not use keys holding funds.').pack(anchor='w');row=ttk.Frame(f);row.pack(fill='x',pady=8);ttk.Entry(row,textvariable=self.key,show='•').pack(side='left',fill='x',expand=True);ttk.Button(row,text='Derive',command=self._derive_click).pack(side='left',padx=5);self.addr_text=tk.Text(f,height=20);self.addr_text.pack(fill='both',expand=True)
 def _derive_click(self):
  try:r=derive_addresses(self.key.get())
  except Exception as e:messagebox.showerror('Derivation error',str(e));return
  self.key.set('');self.addr_text.delete('1.0','end');self.addr_text.insert('end',json.dumps(r,indent=2)+'\nPrivate-key input cleared and not exported.')
 def _bulk(self):
  f=self.tabs['Bulk Address Audit']
  ttk.Label(f,text='Import CSV/TXT datasets containing public_address/address, public_key/public_key_hex and optionally private_key/private_key_hex. Supplied keys are checked locally and never included in reports.',wraplength=950).pack(anchor='w')
  ttk.Label(f,text='Address-only rows can be monitored using a read-only public blockchain API. This tool does not guess keys, recover unknown private keys, sign transactions or transfer funds.',wraplength=950).pack(anchor='w',pady=5)
  row=ttk.Frame(f);row.pack(fill='x',pady=6)
  self.bulk_path=tk.StringVar()
  ttk.Entry(row,textvariable=self.bulk_path).pack(side='left',fill='x',expand=True)
  ttk.Button(row,text='Import CSV/TXT',command=self._bulk_browse).pack(side='left',padx=4)
  ttk.Button(row,text='Verify supplied data',command=self._bulk_audit).pack(side='left')
  ttk.Button(row,text='Check public balances',command=self._bulk_balances).pack(side='left',padx=4)
  self.bulk_text=tk.Text(f,height=23,wrap='word');self.bulk_text.pack(fill='both',expand=True)
  self.bulk_rows=[];self.bulk_addresses=[]
 def _bulk_browse(self):
  p=filedialog.askopenfilename(filetypes=[('CSV or text','*.csv *.txt'),('All files','*.*')])
  if p:self.bulk_path.set(p)
 def _bulk_audit(self):
  p=self.bulk_path.get()
  if not p:return
  try:
   rows=audit_dataset(p);self.bulk_rows=rows
   self.bulk_addresses=sorted({r['address'] for r in rows if r.get('address')})
   out=ROOT/'reports';out.mkdir(exist_ok=True)
   stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
   (out/f'bulk-audit-{stamp}.json').write_text(json.dumps(rows,indent=2),encoding='utf-8')
   self.bulk_text.delete('1.0','end')
   self.bulk_text.insert('end',f'Imported {len(rows)} rows; {len(self.bulk_addresses)} unique public addresses.\nReports omit private-key material.\n\n')
   for r in rows:self.bulk_text.insert('end',f"Row {r['row']}: {r['status']} | {r.get('address') or '(no address)'}\n")
   self.status.set(f'Bulk verification complete: {len(rows)} rows')
  except Exception as e:messagebox.showerror('Bulk import/verification failed',str(e))
 def _bulk_balances(self):
  if not self.bulk_addresses:
   messagebox.showinfo('No addresses','Import and verify an address dataset first.');return
  if not messagebox.askyesno('Read-only balance lookup',f'Query public blockchain data for {len(self.bulk_addresses)} addresses? This uses a public read-only explorer service.'):return
  threading.Thread(target=self._bulk_balance_worker,daemon=True).start()
  self.status.set('Checking public address balances...')
 def _bulk_balance_worker(self):
  try:
   def progress(i,n,address):self.after(0,lambda:self.status.set(f'Balance lookup {i}/{n}: {address[:14]}…'))
   results=check_balances(self.bulk_addresses,progress=progress)
   out=ROOT/'reports';out.mkdir(exist_ok=True)
   stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
   (out/f'public-address-balances-{stamp}.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
   nonzero=[r for r in results if r.get('balance_sats',0)>0]
   def done():
    self.bulk_text.insert('end',f'\nBalance lookup complete: {len(results)} addresses; {len(nonzero)} with non-zero balances.\n')
    for r in nonzero:self.bulk_text.insert('end',f"NON-ZERO: {r['address']} | {r['balance_btc']:.8f} BTC | confirmed={r.get('confirmed_sats')} sats | pending={r.get('unconfirmed_sats')} sats | txs={r.get('tx_count')} | type={r.get('address_type')}\n")
    self.status.set(f'Balance lookup complete — {len(nonzero)} non-zero addresses saved')
   self.after(0,done)
  except Exception as e:self.after(0,lambda:messagebox.showerror('Balance lookup failed',str(e)))


 def _decorate_buttons(self,parent):
  """Apply contextual generated icons to buttons that do not already have artwork."""
  rules=[
   (("collect","terminal"),"library-terminal.png"),(("audit","security","verify"),"library-security.png"),
   (("source","code","script"),"code.png"),(("smart model","train","learning","learn"),"brain.png"),
   (("wallet","payment","transaction"),"wallet.png"),(("search","lookup","find"),"library-browser.png"),
   (("save","export","download","copy"),"save.png"),(("import","browse","open file","corpus"),"library-folder.png"),
   (("repository","network","connect"),"library-network.png"),(("knowledge","database","history"),"database.png"),
   (("metric","report","accuracy","chart"),"library-monitor.png"),(("refresh","retrain","reload"),"refresh.png"),
   (("address","geocode","location"),"address.png"),(("setting","configure","preference"),"library-settings.png")
  ]
  for child in parent.winfo_children():
   if isinstance(child,ttk.Button):
    try:
     if not child.cget("image"):
      label=child.cget("text").casefold()
      asset=next((file for words,file in rules if any(word in label for word in words)),None)
      if asset:
       key="context_"+asset
       if key not in self.icon_cache:
        image=tk.PhotoImage(file=str(RESOURCE/"assets"/"icons"/asset)).subsample(3,3)
        self.icon_cache[key]=image
       child.configure(image=self.icon_cache[key],compound="left")
    except (tk.TclError,AttributeError,OSError):
     pass
   self._decorate_buttons(child)

 def _set_app_icon(self):
  try:
   from tools.generate_assets import main as generate_assets
   icon=Path(os.environ.get("CHIMERA_GUI_APP_ICON",RESOURCE/'assets'/'icons'/'chimera.png'))
   if not icon.is_file():generate_assets()
   image=tk.PhotoImage(file=str(icon))
   self.iconphoto(True,image);self.icon_cache['app']=image
  except Exception:pass
 def _asset_button(self,parent,text,command,asset,**pack_options):
  try:
   image=tk.PhotoImage(file=str(RESOURCE/'assets'/'icons'/asset)).subsample(2,2)
   self.icon_cache['button_'+asset]=image
   button=ttk.Button(parent,text=text,image=image,compound='left',command=command)
  except Exception:
   button=ttk.Button(parent,text=text,command=command)
  button.pack(**pack_options)
  return button

 def _add_toolbar(self,parent,notebook):
  bar=ttk.Frame(parent);bar.pack(fill='x',pady=(8,0))
  items=[('Collect Sources','Collect','library-terminal.png'),('CSV Audit','Audit','library-security.png'),('Imported Utilities','Address tools','code.png'),('Smart Model','Smart Model','brain.png'),('Python Sources','Source Catalog','code.png'),('Knowledge Base','Knowledge','database.png'),('Wallet Explorer','Wallet Explorer','wallet.png')]
  for tab,label,asset in items:
   self._asset_button(bar,label,lambda name=tab:notebook.select(self.tabs[name]),asset,side='left',padx=(0,7))
 def _imported_tools(self):
  f=self.tabs['Imported Utilities']
  ttk.Label(f,text='Utilities consolidated from the supplied Python/BTC ZIP',font=('Segoe UI',14,'bold')).pack(anchor='w')
  ttk.Label(f,text='Convert public Bitcoin addresses to scriptPubKey hex; extract curve-validated public keys from decoded transaction JSON; browse the historical-period taxonomy.',wraplength=950).pack(anchor='w',pady=(4,8))
  ttk.Label(f,text='Address list: one mainnet address per line, or paste decoded transaction JSON').pack(anchor='w')
  self.utility_input=tk.Text(f,height=8,wrap='none');self.utility_input.pack(fill='x',pady=4)
  controls=ttk.Frame(f);controls.pack(fill='x',pady=5)
  ttk.Button(controls,text='Address to scriptPubKey',command=self._convert_scripts).pack(side='left',padx=(0,6))
  ttk.Button(controls,text='Extract public keys from transaction JSON',command=self._extract_tx_keys).pack(side='left',padx=6)
  ttk.Button(controls,text='Historical periods',command=self._show_periods).pack(side='left',padx=6)
  ttk.Button(controls,text='Export output...',command=self._export_utility_output).pack(side='right')
  ttk.Label(f,text='Only public transaction data is processed; private-key extraction is not implemented.').pack(anchor='w',pady=(8,3))
  self.utility_output=tk.Text(f,height=18,wrap='word');self.utility_output.pack(fill='both',expand=True)
 def _set_utility_output(self,value):
  self.utility_output.delete('1.0','end');self.utility_output.insert('end',value)
 def _convert_scripts(self):
  lines=[x.strip() for x in self.utility_input.get('1.0','end').splitlines() if x.strip()];results=[]
  for address in lines:
   try:results.append(f'OK  {address}  {address_to_scriptpubkey(address)}')
   except Exception as exc:results.append(f'ERROR  {address}  {exc}')
  self._set_utility_output('\n'.join(results) if results else 'Paste one or more public addresses first.')
 def _extract_tx_keys(self):
  raw=self.utility_input.get('1.0','end').strip()
  try:
   tx=json.loads(raw)
   if isinstance(tx,list):
    results=[]
    for item in tx:
     if isinstance(item,dict):
      txid,keys=extract_public_keys_from_tx(item);results.append({'txid':txid,'public_keys':keys})
   else:
    txid,keys=extract_public_keys_from_tx(tx);results=[{'txid':txid,'public_keys':keys}]
   self._set_utility_output(json.dumps(results,indent=2))
  except Exception as exc:messagebox.showerror('Transaction JSON error',str(exc))
 def _show_periods(self):
  self._set_utility_output(json.dumps(HISTORICAL_PERIODS,indent=2,ensure_ascii=False))
 def _export_utility_output(self):
  data=self.utility_output.get('1.0','end').strip()
  if not data:return
  path=filedialog.asksaveasfilename(defaultextension='.txt',filetypes=[('Text','*.txt'),('JSON','*.json')])
  if path:Path(path).write_text(data+'\n',encoding='utf-8');self.status.set('Imported utility output exported')

 def _select_avatar(self,event=None):
  image=self.avatar_images.get(self.avatar_var.get())
  if image:
   self.avatar_display.configure(image=image);self.avatar_display.image=image
 def _source_catalog(self):
  f=self.tabs['Python Sources']
  ttk.Label(f,text='Imported Python and text source catalog',font=('Segoe UI',14,'bold')).pack(anchor='w')
  ttk.Label(f,text='Browse and export attached legacy Python and TXT files. Sensitive address/key/prediction TXT content is sanitized. Legacy scripts are never executed by this GUI.',wraplength=950).pack(anchor='w',pady=(4,8))
  body=ttk.Panedwindow(f,orient='horizontal');body.pack(fill='both',expand=True)
  left=ttk.Frame(body);right=ttk.Frame(body);body.add(left,weight=1);body.add(right,weight=3)
  self.source_catalog=ttk.Treeview(left,columns=('kind','archive'),show='tree headings')
  self.source_catalog.heading('#0',text='File');self.source_catalog.heading('kind',text='Type');self.source_catalog.heading('archive',text='Archive')
  self.source_catalog.column('#0',width=200);self.source_catalog.column('kind',width=55);self.source_catalog.column('archive',width=130);self.source_catalog.pack(fill='both',expand=True)
  self.catalog_paths={};source_root=RESOURCE/'legacy_sources'
  if source_root.exists():
   for p in sorted(x for x in source_root.rglob('*') if x.is_file() and x.suffix.lower() in {'.py','.txt'}):
    iid=str(len(self.catalog_paths));self.catalog_paths[iid]=p;rel=p.relative_to(source_root)
    self.source_catalog.insert('','end',iid=iid,text=p.name,values=(p.suffix[1:].upper(),rel.parts[0] if rel.parts else 'archive'))
  self.source_view=tk.Text(right,wrap='none');self.source_view.pack(fill='both',expand=True)
  row=ttk.Frame(f);row.pack(fill='x',pady=5)
  ttk.Button(row,text='Import ZIP…',command=self._import_legacy_zip).pack(side='left')
  ttk.Button(row,text='View selected',command=self._view_legacy).pack(side='left',padx=5)
  ttk.Button(row,text='Export selected…',command=self._export_legacy).pack(side='left',padx=6)
  self._refresh_source_catalog()
  ttk.Label(f,text=f'{len(self.catalog_paths)} source files available. Use Import ZIP to add an archive if this checkout has no bundled legacy source files.',wraplength=950).pack(anchor='w')
 def _refresh_source_catalog(self):
  for item in self.source_catalog.get_children():self.source_catalog.delete(item)
  self.catalog_paths={}
  roots=[RESOURCE/'legacy_sources',ROOT/'legacy_sources_imported']
  for source_root in roots:
   if source_root.exists():
    for p in sorted(x for x in source_root.rglob('*') if x.is_file() and x.suffix.lower() in {'.py','.txt'}):
     iid=str(len(self.catalog_paths));self.catalog_paths[iid]=p
     try:archive=p.relative_to(source_root).parts[0]
     except Exception:archive='imported'
     self.source_catalog.insert('','end',iid=iid,text=p.name,values=(p.suffix[1:].upper(),archive))
 def _import_legacy_zip(self):
  name=filedialog.askopenfilename(title='Select supplied source ZIP',filetypes=[('ZIP archives','*.zip')])
  if not name:return
  dest=ROOT/'legacy_sources_imported'/Path(name).stem
  try:
   dest.mkdir(parents=True,exist_ok=True);count=0
   with zipfile.ZipFile(name) as z:
    for info in z.infolist():
     if info.is_dir():continue
     rel=Path(info.filename)
     if rel.is_absolute() or '..' in rel.parts or rel.suffix.lower() not in {'.py','.txt'}:continue
     if info.file_size>12*1024*1024:continue
     raw=z.read(info)
     target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True)
     if rel.suffix.lower()=='.txt':
      clean,_=sanitize_text(raw.decode('utf-8',errors='replace'))
      target.write_text(clean,encoding='utf-8')
     else:target.write_bytes(raw)
     count+=1
   self._refresh_source_catalog()
   self.status.set(f'Imported {count} view-only Python/TXT source files')
   messagebox.showinfo('ZIP import complete',f'Imported {count} source files. Python files remain view/export only; TXT values were sanitized.')
  except Exception as exc:messagebox.showerror('ZIP import failed',str(exc))
 def _selected_legacy(self):
  sel=self.source_catalog.selection()
  return self.catalog_paths.get(sel[0]) if sel else None
 def _view_legacy(self):
  p=self._selected_legacy()
  if not p:messagebox.showinfo('Select source','Choose a file first.');return
  self.source_view.delete('1.0','end');self.source_view.insert('end',p.read_text(encoding='utf-8',errors='replace'))
 def _export_legacy(self):
  p=self._selected_legacy()
  if not p:messagebox.showinfo('Select source','Choose a file first.');return
  dest=filedialog.asksaveasfilename(defaultextension=p.suffix,initialfile=p.name,filetypes=[('Source file',f'*{p.suffix}'),('All files','*.*')])
  if dest:shutil.copy2(p,dest);self.status.set('Source file exported')
 def _python_repo_catalog(self):
  f=self.tabs['Repo Python Catalog']
  ttk.Label(f,text='REPOSITORY-WIDE PYTHON SOURCE CATALOG',font=('Segoe UI',14,'bold')).pack(anchor='w')
  ttk.Label(f,text='Lists tracked Python files and path-based standalone entrypoint candidates from indexed repositories. Sources are never executed from this catalog.',wraplength=950).pack(anchor='w',pady=(4,8))
  row=ttk.Frame(f);row.pack(fill='x',pady=5)
  self.repo_python_filter=tk.StringVar()
  ttk.Entry(row,textvariable=self.repo_python_filter).pack(side='left',fill='x',expand=True)
  ttk.Button(row,text='Filter',command=self._filter_repo_python_catalog).pack(side='left',padx=4)
  ttk.Button(row,text='Refresh from GitHub',command=self._refresh_repo_python_catalog).pack(side='left',padx=4)
  ttk.Button(row,text='Open selected source',command=self._open_repo_python_source).pack(side='left',padx=4)
  self.repo_python_tree=ttk.Treeview(f,columns=('repository','kind','branch'),show='tree headings',height=22)
  self.repo_python_tree.heading('#0',text='Python source path');self.repo_python_tree.heading('repository',text='Repository');self.repo_python_tree.heading('kind',text='Classification');self.repo_python_tree.heading('branch',text='Branch')
  self.repo_python_tree.column('#0',width=470);self.repo_python_tree.column('repository',width=170);self.repo_python_tree.column('kind',width=155);self.repo_python_tree.column('branch',width=100)
  self.repo_python_tree.pack(fill='both',expand=True)
  self.repo_python_status=ttk.Label(f,text='Loading repository inventory…');self.repo_python_status.pack(anchor='w',pady=5)
  self._load_repo_python_catalog()

 def _load_repo_python_catalog(self):
  candidates=[]
  for base in (RESOURCE/'data'/'repository_python_inventory.json',ROOT/'data'/'repository_python_inventory.json'):
   try:
    if base.is_file():
     data=json.loads(base.read_text(encoding='utf-8'));candidates=data.get('files',[])
     self.repo_python_inventory=data;break
   except Exception:continue
  if not hasattr(self,'repo_python_inventory'):self.repo_python_inventory={'files':[],'summary':{}}
  self.repo_python_files=candidates
  self._filter_repo_python_catalog()

 def _filter_repo_python_catalog(self):
  if not hasattr(self,'repo_python_tree'):return
  for item in self.repo_python_tree.get_children():self.repo_python_tree.delete(item)
  query=self.repo_python_filter.get().strip().casefold()
  selected=[x for x in self.repo_python_files if x.get('entrypoint_candidate')]
  if query:selected=[x for x in selected if query in x.get('repository','').casefold() or query in x.get('path','').casefold()]
  branches={x.get('name'):x.get('default_branch','main') for x in self.repo_python_inventory.get('repositories',[])}
  for i,item in enumerate(selected):
   self.repo_python_tree.insert('','end',iid=str(i),text=item.get('path',''),values=(item.get('repository',''),item.get('candidate_reason','candidate'),branches.get(item.get('repository',''),'main')))
  summary=self.repo_python_inventory.get('summary',{})
  self.repo_python_status.configure(text=f"{summary.get('tracked_python_files',0):,} tracked Python files · {summary.get('entrypoint_candidates',len(selected))} candidates · showing {len(selected)} after filter. Heuristic list only.")

 def _open_repo_python_source(self):
  selected=self.repo_python_tree.selection()
  if not selected:return
  item=self.repo_python_tree.item(selected[0]);path=item.get('text','');values=item.get('values',[])
  if len(values)<3:return
  repo,kind,branch=values
  if repo and path:webbrowser.open(f"https://github.com/amerhwitat/{repo}/blob/{branch}/{quote(path,safe='/')}")

 def _refresh_repo_python_catalog(self):
  self.status.set('Refreshing GitHub repository inventory…')
  def worker():
   try:
    data=build_inventory('amerhwitat')
    out=ROOT/'data'/'repository_python_inventory.json';write_inventory(data,out)
    def done():
     self.repo_python_inventory=data;self.repo_python_files=data.get('files',[]);self._filter_repo_python_catalog()
     self.status.set('Repository inventory refreshed')
    self.after(0,done)
   except Exception as exc:
    message=str(exc)
    self.after(0,lambda:self.status.set('Inventory refresh failed: '+message))
  threading.Thread(target=worker,daemon=True).start()

 def _knowledge_base(self):
  f=self.tabs['Knowledge Base']
  ttk.Label(f,text='Curated technical knowledge',font=('Segoe UI',14,'bold')).pack(anchor='w')
  ttk.Label(f,text='Assistant-authored reference notes covering cryptography, Bitcoin/blockchain, CNN, RNN/LSTM/GRU, Transformers, ML evaluation, Python, OS, networking, databases, cybersecurity and GUI engineering. These are readable notes, not ChatGPT weights.',wraplength=950).pack(anchor='w',pady=(4,8))
  path=RESOURCE/'knowledge_base'/'CHIMERA_MODEL_KNOWLEDGE.md'
  if not path.is_file(): path=ROOT/'knowledge_base'/'CHIMERA_MODEL_KNOWLEDGE.md'
  view=tk.Text(f,wrap='word');view.pack(fill='both',expand=True)
  if path.is_file(): view.insert('end',path.read_text(encoding='utf-8'))
  else: view.insert('end','Knowledge base file is missing from this installation.')
  view.configure(state='disabled')
 def _io_workbench(self):
  f=self.tabs['I/O Reverse Engineering'];self.io_dataset=None;self.io_model=None
  ttk.Label(f,text='Safe black-box input/output workbench',font=('Segoe UI',14,'bold')).pack(anchor='w')
  ttk.Label(f,text='Fit an interpretable decision-tree surrogate from examples in a non-secret CSV/TSV dataset, then predict outputs for new inputs. This approximates observed behavior; it does not recover source code or cryptographic secrets.',wraplength=940).pack(anchor='w',pady=(4,8))
  ttk.Label(f,text='Safety filter: wallet/key/address datasets, public-key → private-key pairs, 256-bit secret-like values and training_predictions.txt are rejected.',wraplength=940).pack(anchor='w',pady=(0,10))
  row=ttk.Frame(f);row.pack(fill='x',pady=4)
  self.io_file_label=ttk.Label(row,text='No dataset selected');self.io_file_label.pack(side='left',fill='x',expand=True)
  ttk.Button(row,text='Choose CSV/TSV…',command=self._io_choose).pack(side='right')
  row2=ttk.Frame(f);row2.pack(fill='x',pady=5)
  ttk.Label(row2,text='Output column').pack(side='left')
  self.io_target=tk.StringVar()
  self.io_target_combo=ttk.Combobox(row2,textvariable=self.io_target,state='readonly',width=28);self.io_target_combo.pack(side='left',padx=6)
  ttk.Button(row2,text='Train behavior model',command=self._io_train).pack(side='left',padx=6)
  self.io_report=tk.Text(f,height=9,wrap='word');self.io_report.pack(fill='x',pady=6)
  ttk.Label(f,text='New input values (JSON object using the input column names)').pack(anchor='w')
  self.io_input=tk.Text(f,height=5,wrap='word');self.io_input.pack(fill='x',pady=4)
  self.io_input.insert('end','{"input_column": "example"}')
  ttk.Button(f,text='Predict output',command=self._io_predict).pack(anchor='w',pady=4)
  ttk.Button(f,text='Record verified actual output (self-review)',command=self._io_review_prediction).pack(anchor='w',pady=2)
  self.io_output=tk.Text(f,height=5,wrap='word');self.io_output.pack(fill='both',expand=True,pady=4)
 def _io_choose(self):
  p=filedialog.askopenfilename(title='Choose safe I/O examples',filetypes=[('CSV/TSV','*.csv *.tsv *.txt'),('All files','*.*')])
  if not p:return
  try:
   info=inspect_dataset(p)
   self.io_dataset=p;self.io_target_combo.configure(values=info['target_candidates'])
   self.io_target.set(info['target_candidates'][-1])
   self.io_file_label.configure(text=f"{info['file']} — {info['rows']:,} rows; {len(info['columns'])} columns")
   self.io_report.insert('end',json.dumps(info,indent=2)+'\n')
  except Exception as e:
   messagebox.showerror('Dataset rejected or invalid',str(e))
 def _io_train(self):
  if not self.io_dataset:
   messagebox.showinfo('Choose a dataset','Select a safe CSV/TSV dataset first.');return
  try:
   self.io_model=train_behavior_model(self.io_dataset,self.io_target.get())
   summary={k:v for k,v in self.io_model.items() if k not in ('estimator','vectorizer')}
   self.io_report.insert('end','\nTraining result\n'+json.dumps(summary,indent=2)+'\n')
   self.status.set('I/O behavior model trained in memory')
  except Exception as e:
   messagebox.showerror('Training failed',str(e))
 def _io_predict(self):
  if not self.io_model:
   messagebox.showinfo('Train first','Train a behavior model before predicting.');return
  try:
   values=json.loads(self.io_input.get('1.0','end').strip())
   if not isinstance(values,dict):raise ValueError('Input must be a JSON object.')
   result=predict_behavior(self.io_model,values)
   self.io_last_inputs=values;self.io_last_prediction=result.get('predicted_output')
   self.io_output.delete('1.0','end');self.io_output.insert('end',json.dumps(result,indent=2))
  except Exception as e:
   messagebox.showerror('Prediction failed',str(e))
 def _learning_hub(self):
  f=self.tabs['Learning Hub']
  self.learning_store=LearningStore(ROOT/'knowledge'/'learning_database.json')
  ttk.Label(f,text='Persistent, auditable learning',font=('Segoe UI',14,'bold')).pack(anchor='w')
  ttk.Label(f,text='The application learns from corrections you explicitly submit, source-attributed public research, and verified prediction outcomes. Data is stored locally in knowledge/learning_database.json. Internet content is untrusted reference material and is never executed.',wraplength=950).pack(anchor='w',pady=(4,8))
  feedback=ttk.LabelFrame(f,text='Teach the application',padding=8);feedback.pack(fill='x',pady=5)
  ttk.Label(feedback,text='Question / topic').pack(anchor='w')
  self.learn_question=tk.Entry(feedback);self.learn_question.pack(fill='x',pady=3)
  ttk.Label(feedback,text='Correct answer / verified note').pack(anchor='w')
  self.learn_answer=tk.Text(feedback,height=3,wrap='word');self.learn_answer.pack(fill='x',pady=3)
  self._asset_button(feedback,'Save correction to local knowledge',self._learn_feedback,'save.png',anchor='w',pady=3)
  web=ttk.LabelFrame(f,text='Learn from public internet sources',padding=8);web.pack(fill='x',pady=5)
  self.learn_search=tk.Entry(web);self.learn_search.pack(fill='x',pady=3)
  buttons=ttk.Frame(web);buttons.pack(anchor='w')
  ttk.Button(buttons,text='Search local knowledge',command=self._learn_local_search).pack(side='left',padx=(0,5))
  self._asset_button(buttons,'Search Wikipedia and save source-linked summaries',self._learn_web,'database.png',side='left')
  ttk.Button(web,text='Approve one saved source for model training...',command=self._approve_web_source).pack(anchor='w',pady=3)
  address=ttk.LabelFrame(f,text='Internet address / place lookup',padding=8);address.pack(fill='x',pady=5)
  self.learn_address=tk.Entry(address);self.learn_address.pack(fill='x',pady=3)
  ttk.Button(address,text='Find address / coordinates',command=self._learn_address_lookup).pack(anchor='w')
  ttk.Button(f,text='Prepare CNN/GRU training corpus from reviewed learning',command=self._prepare_learned_corpus).pack(anchor='w',pady=4)
  self.learn_results=tk.Text(f,height=12,wrap='word');self.learn_results.pack(fill='both',expand=True,pady=5)
  self._refresh_learning_stats()
 def _refresh_learning_stats(self):
  data=self.learning_store.snapshot()
  summary={'curated_knowledge':len(data['curated_knowledge']),'user_corrections':len(data['user_feedback']),'web_sources':len(data['web_knowledge']),'verified_prediction_reviews':len(data['prediction_reviews']),'address_lookups':len(data['address_queries']),'database':str(self.learning_store.path)}
  self.learn_results.insert('end','\nLocal learning database\n'+json.dumps(summary,indent=2)+'\n')
 def _learn_local_search(self):
  query=self.learn_search.get().strip()
  if not query:return
  try:
   results=search_local_knowledge(self.learning_store,query)
   self.learn_results.insert('end','\nLocal knowledge search\n'+json.dumps(results,indent=2,ensure_ascii=False)+'\n')
   self.status.set(f'Found {len(results)} local knowledge item(s)')
  except Exception as exc:messagebox.showerror('Local search failed',str(exc))
 def _approve_web_source(self):
  url=simpledialog.askstring('Approve source','Paste the exact HTTPS source URL displayed in the saved research results:',parent=self)
  if not url:return
  try:
   if not self.learning_store.approve_web_knowledge(url.strip()):raise ValueError('That URL is not in the saved web knowledge database.')
   self.learn_results.insert('end','\nSource approved for future model training: '+url.strip()+'\n')
   self.status.set('Web source approved; it will be included in the next training corpus')
  except Exception as exc:messagebox.showerror('Source approval failed',str(exc))
 def _prepare_learned_corpus(self):
  try:
   destination=ROOT/'data'/'learned_training_corpus.txt'
   report=self.learning_store.export_training_corpus(destination)
   self.corpus_path=destination
   self.corpus_label.configure(text=f'Learning corpus: {report["characters"]:,} characters / {report["records"]} records')
   self.rnn_text.insert('end','\nPrepared reviewed learning corpus\n'+json.dumps(report,indent=2)+'\n')
   self.status.set('Reviewed learning corpus prepared; train the Smart Model to update its checkpoint')
  except Exception as exc:messagebox.showerror('Corpus preparation failed',str(exc))
 def _learn_feedback(self):
  try:
   item=self.learning_store.add_feedback(self.learn_question.get(),self.learn_answer.get('1.0','end').strip())
   self.learn_results.insert('end','\nSaved user correction\n'+json.dumps(item,indent=2)+'\n')
   self.learn_question.delete(0,'end');self.learn_answer.delete('1.0','end');self.status.set('User correction saved to local learning database')
  except Exception as exc:messagebox.showerror('Learning entry rejected',str(exc))
 def _learn_web(self):
  query=self.learn_search.get().strip()
  if not query:return
  self.status.set('Searching public reference sources...')
  threading.Thread(target=self._learn_web_worker,args=(query,),daemon=True).start()
 def _learn_web_worker(self,query):
  try:
   results=search_public_knowledge(query)
   saved=[self.learning_store.add_web_knowledge(x['title'],x['summary'],x['url']) for x in results]
   def done():
    self.learn_results.insert('end','\nInternet research saved (unreviewed; verify before relying on it)\n'+json.dumps(saved,indent=2,ensure_ascii=False)+'\n')
    self.status.set(f'Saved {len(saved)} source-linked public summaries')
   self.after(0,done)
  except Exception as exc:self.after(0,lambda:messagebox.showerror('Internet search failed',str(exc)))
 def _learn_address_lookup(self):
  query=self.learn_address.get().strip()
  if not query:return
  self.status.set('Querying OpenStreetMap Nominatim...')
  threading.Thread(target=self._learn_address_worker,args=(query,),daemon=True).start()
 def _learn_address_worker(self,query):
  try:
   results=lookup_address(query)
   self.learning_store.add_address_query(query,results)
   def done():
    self.learn_results.insert('end','\nAddress lookup results (OpenStreetMap)\n'+json.dumps(results,indent=2,ensure_ascii=False)+'\n')
    self.status.set(f'Address lookup complete: {len(results)} result(s) saved locally')
   self.after(0,done)
  except Exception as exc:self.after(0,lambda:messagebox.showerror('Address lookup failed',str(exc)))
 def _io_review_prediction(self):
  if not hasattr(self,'io_last_prediction'):
   messagebox.showinfo('No prediction','Run a prediction first.');return
  actual=simpledialog.askstring('Verify prediction','Enter the observed / correct output:',parent=self)
  if actual is None:return
  try:
   item=self.learning_store.add_prediction_review(self.io_last_inputs,self.io_last_prediction,actual)
   stats=review_prediction_history(self.learning_store)
   self.learn_results.insert('end','\nVerified prediction outcome recorded\n'+json.dumps(item,indent=2)+'\nAggregate review: '+json.dumps(stats)+'\n')
   self.status.set('Verified outcome saved; use reviewed safe examples for retraining')
  except Exception as exc:messagebox.showerror('Prediction review rejected',str(exc))
 def _rnn(self):
  f=self.tabs['Smart Model']
  self.corpus_path=RESOURCE/'data'/'training_corpus.txt'
  if not self.corpus_path.is_file(): self.corpus_path=ROOT/'data'/'training_corpus.txt'
  ttk.Label(f,text='Character-level GRU, causal 1D CNN and causal Transformer language models, plus GRU, CNN and hybrid CNN-GRU classifiers trained on controlled synthetic sequence patterns.',wraplength=900).pack(anchor='w')
  ttk.Label(f,text='Three language heads are fused by averaging logits; three sequence heads are fused by averaging class probabilities. Language models use curated technical notes; sequence classifiers use synthetic controls only. Sensitive key/address/prediction datasets are excluded.',wraplength=900).pack(anchor='w',pady=6)
  row=ttk.Frame(f);row.pack(fill='x',pady=6)
  self.corpus_label=ttk.Label(row,text=f'Corpus: {self.corpus_path.name}');self.corpus_label.pack(side='left',fill='x',expand=True)
  self._asset_button(row,'Import ZIP corpus...',self._import_corpus,'folder.png',side='right')
  controls=ttk.Frame(f);controls.pack(anchor='w',pady=6)
  self.epochs=tk.IntVar(value=5)
  ttk.Label(controls,text='Epochs').pack(side='left')
  ttk.Spinbox(controls,from_=1,to=20,textvariable=self.epochs,width=5).pack(side='left',padx=6)
  self._asset_button(controls,'Train integrated CNN + GRU + Transformer ensemble',self._start_train,'brain.png',side='left')
  self.bar=ttk.Progressbar(f,maximum=100);self.bar.pack(fill='x',pady=6)
  self.rnn_text=tk.Text(f,height=21,wrap='word');self.rnn_text.pack(fill='both',expand=True)
  self.rnn_text.insert('end','Import the supplied ZIP or use the bundled sanitized corpus, then train.\n')
 def _import_corpus(self):
  zp=filedialog.askopenfilename(title='Select source ZIP',filetypes=[('ZIP archives','*.zip')])
  if not zp:return
  tp=filedialog.askopenfilename(title='Optional research notes',filetypes=[('Text files','*.txt'),('All files','*.*')])
  try:
   manifest=prepare_corpus(zp,tp or None,ROOT/'data')
   self.corpus_path=ROOT/'data'/'training_corpus.txt'
   self.corpus_label.configure(text=f'Corpus: {manifest["characters"]:,} sanitized characters')
   self.rnn_text.insert('end',json.dumps(manifest,indent=2)+'\n')
   self.status.set('Sanitized corpus imported')
  except Exception as e:messagebox.showerror('Corpus import failed',str(e))
 def _start_train(self):
  if not self.corpus_path.is_file():
   messagebox.showerror('Corpus missing','Import a ZIP corpus before training.');return
  epochs=max(1,min(10,int(self.epochs.get())))
  threading.Thread(target=self._train,args=(epochs,),daemon=True).start()
  self.status.set('Training six integrated CNN, GRU and Transformer models...')
 def _train(self,epochs):
  try:
   def cb(i,n,l):self.after(0,lambda:self._progress(i,n,l))
   model,r=train(cb,epochs,corpus_path=self.corpus_path)
   import torch
   path=ROOT/'models'/'chimera_smart_model.pt';path.parent.mkdir(parents=True,exist_ok=True)
   torch.save(model.state_dict(),path);r['checkpoint_path']=str(path)
   report_path=ROOT/'models'/'chimera_smart_model_report.json'
   report_path.write_text(json.dumps(r,indent=2),encoding='utf-8')
   self.after(0,lambda:self._trained(r))
  except Exception as e:self.after(0,lambda:self._error(str(e)))
 def _progress(self,i,n,l):
  self.bar['value']=i/n*100
  self.rnn_text.insert('end',f'Epoch {i}/{n}: loss={l:.5f}\n');self.rnn_text.see('end')
 def _trained(self,r):
  self.rnn_text.insert('end',json.dumps(r,indent=2)+'\n')
  self.rnn_text.see('end');self.status.set('Smart Model training complete — checkpoint and report saved')
 def _error(self,e):messagebox.showerror('Training failed',e);self.status.set('Training failed')
 def _save(self,p,data):
  data=dict(data);data['generated_at']=datetime.now(timezone.utc).isoformat();Path(p).write_text(json.dumps(data,indent=2),encoding='utf-8');self.status.set('Report saved')

 def _wallet_explorer(self):
  f=self.tabs['Wallet Explorer']
  ttk.Label(f,text='MULTI-CHAIN WALLET EXPLORER',font=('Segoe UI',15,'bold')).pack(anchor='w')
  ttk.Label(f,text='Read-only public balances, token holdings and recent transactions. Queries are sent to public blockchain explorers; use addresses you are authorized to inspect.',wraplength=940).pack(anchor='w',pady=5)
  self.wallet_network=tk.StringVar(value='Bitcoin')
  self.wallet_address=tk.StringVar()
  row=ttk.Frame(f);row.pack(fill='x',pady=7)
  ttk.Label(row,text='Network').pack(side='left')
  ttk.Combobox(row,textvariable=self.wallet_network,values=['Bitcoin',*CHAINS.keys()],state='readonly',width=22).pack(side='left',padx=6)
  ttk.Entry(row,textvariable=self.wallet_address).pack(side='left',fill='x',expand=True,padx=5)
  self._asset_button(row,'Explore address',self._wallet_inspect,'library-browser.png',side='left')
  self.wallet_results=tk.Text(f,height=15,wrap='word');self.wallet_results.pack(fill='both',expand=True,pady=6)
  ttk.Separator(f).pack(fill='x',pady=6)
  ttk.Label(f,text='Prepare a payment request for your own wallet (no key handling or broadcasting)',font=('Segoe UI',11,'bold')).pack(anchor='w')
  send=ttk.Frame(f);send.pack(fill='x',pady=6)
  self.wallet_recipient=tk.StringVar();self.wallet_amount=tk.StringVar()
  ttk.Label(send,text='Recipient').pack(side='left')
  ttk.Entry(send,textvariable=self.wallet_recipient,width=43).pack(side='left',padx=5)
  ttk.Label(send,text='Amount').pack(side='left')
  ttk.Entry(send,textvariable=self.wallet_amount,width=14).pack(side='left',padx=5)
  self._asset_button(send,'Build wallet request',self._wallet_build_request,'wallet.png',side='left')
  self.wallet_uri=tk.StringVar()
  ttk.Entry(f,textvariable=self.wallet_uri,state='readonly').pack(fill='x',pady=4)
  actions=ttk.Frame(f);actions.pack(fill='x')
  self._asset_button(actions,'Copy payment URI',self._wallet_copy_uri,'save.png',side='left',padx=(0,6))
  self._asset_button(actions,'Open in external wallet',self._wallet_open_uri,'send.png',side='left')
  ttk.Label(f,text='Security: this app never asks for seed phrases/private keys, signs transactions, or broadcasts funds. Review and sign payment requests inside your trusted wallet/hardware wallet.',wraplength=940).pack(anchor='w',pady=6)
 def _wallet_inspect(self):
  network=self.wallet_network.get();address=self.wallet_address.get().strip()
  if not address:
   messagebox.showinfo('Address required','Enter a public wallet address.');return
  self.status.set('Querying public blockchain data…')
  self.wallet_results.delete('1.0','end');self.wallet_results.insert('end','Loading public address data…')
  def worker():
   try:
    result=inspect_address(network,address)
    def done():
     self.wallet_results.delete('1.0','end')
     self.wallet_results.insert('end',json.dumps(result,indent=2,ensure_ascii=False)+'\n')
     self.status.set(f'{network} address lookup complete — read-only')
    self.after(0,done)
   except Exception as exc:
    self.after(0,lambda:self._wallet_error(str(exc)))
  threading.Thread(target=worker,daemon=True).start()
 def _wallet_error(self,error):
  self.wallet_results.delete('1.0','end');self.wallet_results.insert('end','Lookup failed: '+error+'\\n')
  self.status.set('Wallet lookup failed')
 def _wallet_build_request(self):
  try:
   result=build_payment_request(self.wallet_network.get(),self.wallet_recipient.get(),self.wallet_amount.get())
   self.wallet_uri.set(result['wallet_uri'])
   self.wallet_results.insert('end','\\nPAYMENT REQUEST (unsigned; not broadcast)\\n'+json.dumps(result,indent=2)+'\\n')
   self.status.set('Payment request prepared — sign only in your own wallet')
  except Exception as exc:
   messagebox.showerror('Payment request error',str(exc))
 def _wallet_open_uri(self):
  uri=self.wallet_uri.get()
  if not uri:
   messagebox.showinfo('No payment request','Build a payment request first.');return
  if messagebox.askyesno('Open external wallet','Open this unsigned payment request in your default wallet handler? Review all details and fees there; nothing is broadcast by Chimera.'):
   webbrowser.open(uri)
   self.status.set('Payment request handed to external wallet for review')
 def _wallet_copy_uri(self):
  uri=self.wallet_uri.get()
  if not uri:
   messagebox.showinfo('No payment request','Build a payment request first.');return
  self.clipboard_clear();self.clipboard_append(uri);self.status.set('Payment URI copied')


 def _source_security_audit(self):
  f=self.tabs['Source Security Audit']
  ttk.Label(f,text='DEFENSIVE PYTHON SOURCE AUDIT',font=('Segoe UI',15,'bold')).pack(anchor='w')
  ttk.Label(f,text='Inspect Python source for suspicious patterns such as private-key-like variables derived from public addresses/transaction identifiers, or secret-like values sent to network/logging calls. This is static analysis only: code is parsed, never executed; no wallet keys are generated or accessed.',wraplength=940).pack(anchor='w',pady=6)
  row=ttk.Frame(f);row.pack(fill='x',pady=8)
  ttk.Button(row,text='Scan Python file…',command=self._source_audit_file).pack(side='left',padx=(0,6))
  ttk.Button(row,text='Scan folder…',command=self._source_audit_folder).pack(side='left')
  self.source_audit_text=tk.Text(f,height=22,wrap='word');self.source_audit_text.pack(fill='both',expand=True)
  ttk.Label(f,text='Findings are heuristic review prompts, not proof of malicious behavior. Dynamic code and native extensions may not be detected.',wraplength=940).pack(anchor='w',pady=5)
 def _source_audit_file(self):
  path=filedialog.askopenfilename(filetypes=[('Python source','*.py'),('All files','*.*')])
  if path:self._run_source_audit(path)
 def _source_audit_folder(self):
  path=filedialog.askdirectory()
  if path:self._run_source_audit(path)
 def _run_source_audit(self,path):
  try:
   report=audit_path(path)
   self.source_audit_text.delete('1.0','end')
   self.source_audit_text.insert('end',json.dumps(report,indent=2,ensure_ascii=False)+'\\n')
   self.status.set(f"Source audit complete — {report['files_scanned']} files, {report['finding_count']} findings")
  except Exception as exc:
   messagebox.showerror('Source audit failed',str(exc))

def main():App().mainloop()
