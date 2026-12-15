"""Build, test, optionally train, and package Chimera Python-GUI on a native OS."""
from pathlib import Path
import argparse,hashlib,os,shutil,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parent
def run(args): print("+"," ".join(map(str,args)),flush=True);subprocess.run(args,cwd=ROOT,check=True)
def main():
 p=argparse.ArgumentParser();p.add_argument("--train",action="store_true");p.add_argument("--epochs",type=int,default=5);p.add_argument("--samples-per-class",type=int,default=1024);p.add_argument("--no-exe",action="store_true");p.add_argument("--skip-tests",action="store_true");p.add_argument("--platform",choices=("auto","windows","linux","macos"),default="auto");a=p.parse_args()
 target=a.platform if a.platform!="auto" else ("windows" if os.name=="nt" else "macos" if sys.platform=="darwin" else "linux")
 if target=="windows" and os.name!="nt":p.error("Build Windows executables on a native Windows runner.")
 if target=="macos" and sys.platform!="darwin":p.error("Build macOS apps on a native macOS runner.")
 run([sys.executable,"tools/generate_assets.py"])
 active=["main.py","gui.py","core.py","bulk_audit.py","imported_tools.py","training.py","smart_model.py","train_smart_model.py","io_workbench.py","learning_hub.py","wallet_explorer.py","wallet_dataset.py","wallet_source_audit.py","wallet_recovery.py","ui_enhancements.py","tools/repo_python_inventory.py","build_all.py","tools/generate_assets.py"]
 run([sys.executable,"-m","py_compile",*active])
 if not a.skip_tests:run([sys.executable,"-m","pytest","-q","tests"])
 if a.train:run([sys.executable,"train_smart_model.py","--epochs",str(a.epochs),"--samples-per-class",str(a.samples_per_class)])
 if a.no_exe:print("Checks/training complete; executable build skipped.");return 0
 icon=ROOT/"assets"/"icons"/("chimera.ico" if target=="windows" else "chimera.icns" if target=="macos" else "chimera.png")
 sep=";" if os.name=="nt" else ":"
 cmd=[sys.executable,"-m","PyInstaller","--noconfirm","--clean","--onefile","--windowed","--name","ChimeraPythonGUI","--icon",str(icon)]
 for src in ("assets","data","models","knowledge_base","legacy_sources"):
  if (ROOT/src).exists():cmd += ["--add-data",f"{ROOT/src}{sep}{src}"]
 for src in ("sources.json","crypto_wallet_sources.json"):
  if (ROOT/src).exists():cmd += ["--add-data",f"{ROOT/src}{sep}."]
 cmd += ["--collect-all","torch","--collect-all","coincurve","--collect-all","PIL","--collect-all","sklearn","main.py"]
 run(cmd)
 exe=ROOT/"dist"/("ChimeraPythonGUI.exe" if target=="windows" else "ChimeraPythonGUI")
 if not exe.exists():raise SystemExit("PyInstaller did not produce the expected executable.")
 release=ROOT/"dist"/"release";release.mkdir(parents=True,exist_ok=True);shutil.copy2(exe,release/exe.name)
 for name in ("README.md","TRAINING_UPDATE_REPORT.md","BUILD_STATUS.txt","ATTACHMENT_IMPORT_MANIFEST.json","ATTACHMENT_NOTES.md"):
  if (ROOT/name).exists():shutil.copy2(ROOT/name,release/name)
 for folder in ("knowledge_base","models","legacy_sources","data"):
  if (ROOT/folder).exists():shutil.copytree(ROOT/folder,release/folder,dirs_exist_ok=True,ignore=shutil.ignore_patterns("__pycache__",".pytest_cache"))
 sums=[f"{hashlib.sha256(x.read_bytes()).hexdigest()}  {x.relative_to(release).as_posix()}" for x in sorted(release.rglob("*")) if x.is_file()]
 (release/"SHA256SUMS.txt").write_text("\n".join(sums)+"\n",encoding="utf-8")
 archive=ROOT/"dist"/f"ChimeraPythonGUI-{target.title()}-Release.zip"
 with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for x in sorted(release.rglob("*")):
   if x.is_file():z.write(x,x.relative_to(release).as_posix())
 print("EXECUTABLE",exe);print("RELEASE",archive);print("SHA256",hashlib.sha256(archive.read_bytes()).hexdigest());return 0
if __name__=="__main__":raise SystemExit(main())
