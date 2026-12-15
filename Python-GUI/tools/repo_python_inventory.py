"""Inventory Python sources across GitHub repositories without executing them."""
from __future__ import annotations
import argparse, json, os, re, urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

API = "https://api.github.com"
ENTRY_NAMES = {"__main__.py","main.py","app.py","gui.py","cli.py","server.py","run.py","start.py","launcher.py","manage.py","wsgi.py","asgi.py"}
IGNORED = {".git",".venv","venv","__pycache__","node_modules","dist","build","third_party","vendor","site-packages"}
TESTS = {"test","tests"}
TOOL_DIRS = {"scripts","tools","bin"}
TOOL_ACTION = re.compile(r"(build|train|convert|scan|launch|install|package|export|import|serve|start|run)", re.I)
DEPENDENCIES = {"requirements.txt","pyproject.toml","setup.py","setup.cfg","Pipfile","Pipfile.lock","environment.yml","poetry.lock","tox.ini"}

def classify_path(path: str) -> tuple[bool, str]:
    parts=path.split("/");base=parts[-1].lower()
    vendored=any(p.lower() in IGNORED for p in parts)
    test_path=any(p.lower() in TESTS for p in parts) or base.startswith("test_")
    named=base in ENTRY_NAMES
    tool=any(p.lower() in TOOL_DIRS for p in parts) and bool(TOOL_ACTION.search(base))
    candidate=not vendored and not test_path and (named or tool)
    if candidate:return True,("entrypoint filename" if named else "tool/script filename")
    if vendored:return False,"vendored/generated path"
    if test_path:return False,"test path"
    return False,"library/module; review if needed"

def _get(url: str, token: str):
    headers={"Accept":"application/vnd.github+json","User-Agent":"ChimeraPythonGUI-Inventory/1.0"}
    if token:headers["Authorization"]="Bearer "+token
    req=urllib.request.Request(url,headers=headers)
    with urllib.request.urlopen(req,timeout=40) as response:return json.loads(response.read().decode("utf-8"))

def build_inventory(owner: str="amerhwitat") -> dict:
    token=os.environ.get("GITHUB_TOKEN","").strip()
    endpoint=("/user/repos?per_page=100&affiliation=owner" if token else f"/users/{owner}/repos?per_page=100")
    page=1;repos=[]
    while True:
        rows=_get(f"{API}{endpoint}&page={page}",token)
        if not isinstance(rows,list) or not rows:break
        repos.extend(r for r in rows if r.get("owner",{}).get("login","").lower()==owner.lower())
        if len(rows)<100:break
        page+=1
    out={"schema":"chimera-python-repository-inventory-v1","generated_at":datetime.now(timezone.utc).isoformat(),"owner":owner,
         "scope":"Repositories visible to the GitHub API token or public owner endpoint.",
         "classification_note":"Entrypoint flags are path/name heuristics only. Review licensing, dependencies, security, and runtime compatibility before integration or execution.",
         "repositories":[],"files":[],"duplicate_blobs":[]}
    blobs=defaultdict(list)
    for repo in sorted(repos,key=lambda x:x["name"].casefold()):
        name=repo["name"];branch=repo.get("default_branch") or "main"
        record={"name":name,"default_branch":branch,"visibility":"private" if repo.get("private") else "public"}
        try:
            tree=_get(f"{API}/repos/{owner}/{name}/git/trees/{branch}?recursive=1",token)
            entries=[x for x in tree.get("tree",[]) if x.get("type")=="blob"]
            py=[x for x in entries if x.get("path","").lower().endswith(".py")]
            dep=sum(1 for x in entries if x.get("path","").split("/")[-1] in DEPENDENCIES)
            candidates=0
            for item in py:
                path=item["path"];flag,reason=classify_path(path);candidates+=int(flag);sha=item.get("sha","")
                out["files"].append({"repository":name,"path":path,"blob_sha":sha,"size_bytes":item.get("size"),"entrypoint_candidate":flag,"candidate_reason":reason})
                if sha:blobs[sha].append({"repository":name,"path":path})
            record.update({"tree_sha":tree.get("sha"),"tree_truncated":bool(tree.get("truncated")),"tracked_python_files":len(py),"entrypoint_candidates":candidates,"dependency_files":dep})
        except Exception as exc:record.update({"scan_error":str(exc)[:500],"tracked_python_files":0,"entrypoint_candidates":0,"dependency_files":0})
        out["repositories"].append(record)
    out["duplicate_blobs"]=[{"blob_sha":sha,"occurrences":len(loc),"locations":loc} for sha,loc in blobs.items() if len(loc)>1]
    out["summary"]={"repository_count":len(out["repositories"]),"tracked_python_files":len(out["files"]),"entrypoint_candidates":sum(1 for x in out["files"] if x["entrypoint_candidate"]),
                    "unique_python_blobs":len(blobs),"duplicate_blob_groups":len(out["duplicate_blobs"]),
                    "tree_truncated_repositories":[x["name"] for x in out["repositories"] if x.get("tree_truncated")]}
    return out

def write_inventory(data: dict, output: str | Path) -> Path:
    path=Path(output);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8");tmp.replace(path);return path

def main(argv=None) -> int:
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--owner",default="amerhwitat");p.add_argument("--output",default="data/repository_python_inventory.json");a=p.parse_args(argv)
    data=build_inventory(a.owner);path=write_inventory(data,a.output);print(json.dumps({"output":str(path),**data["summary"]},indent=2));return 0
if __name__=="__main__":raise SystemExit(main())
