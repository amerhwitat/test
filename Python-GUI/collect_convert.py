#!/usr/bin/env python3
"""Collect Python sources from the configured GitHub repositories.

Run locally from Python-GUI with Python 3.14+ and Git installed.
Preserves repository-relative paths and project boundaries. Optional pyupgrade
rewrites syntax; it does not guarantee runtime/API compatibility.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / "sources.json"
DEST = HERE / "collected"
WORK = HERE / ".work"
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}

def run(args: list[str], *, cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(args, cwd=cwd, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, check=check)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--convert", action="store_true",
                        help="run pyupgrade --py314-plus on collected .py files (requires pyupgrade)")
    parser.add_argument("--compile-check", action="store_true",
                        help="compile collected Python files with this interpreter")
    parser.add_argument("--repo", action="append", help="collect only this repository name; repeatable")
    parser.add_argument("--refresh", action="store_true",
                        help="delete prior collected output and working clones before starting")
    parser.add_argument("--include-private", action="store_true",
                        help="attempt private repositories using your local Git credentials")
    args = parser.parse_args()

    if sys.version_info < (3, 14):
        print(f"Python 3.14+ required; running {sys.version.split()[0]}", file=sys.stderr)
        return 2
    if shutil.which("git") is None:
        print("Git is required but was not found on PATH.", file=sys.stderr)
        return 2

    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    repos = data["repositories"]
    selected = set(args.repo or [])
    if selected:
        unknown = selected - {r["name"] for r in repos}
        if unknown:
            parser.error("Unknown repository name(s): " + ", ".join(sorted(unknown)))
        repos = [r for r in repos if r["name"] in selected]

    if args.refresh:
        shutil.rmtree(DEST, ignore_errors=True)
        shutil.rmtree(WORK, ignore_errors=True)
    DEST.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)

    if args.convert and shutil.which("pyupgrade") is None:
        print("--convert requested but pyupgrade is not installed. Install with: python -m pip install pyupgrade", file=sys.stderr)
        return 2

    report = {"python": sys.version, "target": "Python 3.14+", "repositories": []}
    failures = 0
    for entry in repos:
        name = entry["name"]
        if entry.get("visibility") == "private" and not args.include_private:
            print(f"Skipping private repository {name}; pass --include-private when local Git credentials are configured.")
            report["repositories"].append({"name": name, "status": "skipped-private", "files": 0})
            continue
        url = f"https://github.com/amerhwitat/{name}.git"
        clone = WORK / name
        output = DEST / name
        print(f"\n== {name} ==")
        if not clone.exists():
            result = run(["git", "clone", "--depth", "1", url, str(clone)], check=False)
            if result.returncode:
                print(result.stdout)
                failures += 1
                report["repositories"].append({"name": name, "status": "clone-failed", "detail": result.stdout[-2000:]})
                continue
        else:
            result = run(["git", "pull", "--ff-only"], cwd=clone, check=False)
            if result.returncode:
                print(result.stdout)
                failures += 1
                report["repositories"].append({"name": name, "status": "update-failed", "detail": result.stdout[-2000:]})
                continue

        shutil.rmtree(output, ignore_errors=True)
        output.mkdir(parents=True)
        copied = []
        for path in clone.rglob("*"):
            if not path.is_file() or any(part in SKIP_DIRS for part in path.parts):
                continue
            if path.suffix.lower() not in {".py", ".pyi"} and path.name.lower() not in {
                "requirements.txt", "requirements-dev.txt", "pyproject.toml", "setup.py",
                "setup.cfg", "tox.ini", "Pipfile", "Pipfile.lock", "environment.yml",
                "environment.yaml", "poetry.lock"
            }:
                continue
            relative = path.relative_to(clone)
            target = output / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)
            copied.append(target)

        converted = 0
        if args.convert:
            for path in copied:
                if path.suffix.lower() in {".py", ".pyi"}:
                    result = run(["pyupgrade", "--py314-plus", str(path)], check=False)
                    if result.returncode:
                        print(result.stdout)
                        failures += 1
                    else:
                        converted += 1

        compile_errors = []
        if args.compile_check:
            for path in copied:
                if path.suffix.lower() == ".py":
                    try:
                        compile(path.read_text(encoding="utf-8"), str(path), "exec")
                    except (SyntaxError, UnicodeError) as exc:
                        compile_errors.append({"file": str(path.relative_to(output)), "error": str(exc)})
            failures += len(compile_errors)

        report["repositories"].append({
            "name": name, "status": "collected", "files": len(copied),
            "pyupgrade_files": converted, "compile_errors": compile_errors,
            "source_url": url
        })
        print(f"Copied {len(copied)} Python/dependency files" +
              (f"; pyupgrade processed {converted}" if args.convert else "") +
              (f"; compile errors {len(compile_errors)}" if args.compile_check else ""))

    report_path = HERE / "collection-report.json"
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"\nReport: {report_path}")
    print("Collection preserves repository boundaries. Review licenses, dependencies, and runtime tests before redistribution.")
    return 1 if failures else 0

if __name__ == "__main__":
    raise SystemExit(main())
