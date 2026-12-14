"""AST scanner for standalone Python entry points in collected repositories."""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

SKIP_PARTS = {".git", ".venv", "venv", "__pycache__", "node_modules", "build", "dist", "tests", "test"}
GUI_IMPORTS = {"tkinter", "PyQt5", "PyQt6", "PySide2", "PySide6", "wx", "kivy", "streamlit", "gradio"}
CLI_IMPORTS = {"argparse", "click", "typer", "fire", "docopt"}
RESTRICTED_WORDS = ("bruteforce", "crack", "private_key", "private-key", "seed-phrase", "key-recovery")
REVIEW_WORDS = ("wallet", "crypto", "btc", "eth-key", "keygen", "installer", "driver", "network", "scanner")


def has_main_guard(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue
        test = node.test
        if isinstance(test, ast.Compare) and isinstance(test.left, ast.Name) and test.left.id == "__name__":
            if any(isinstance(value, ast.Constant) and value.value == "__main__" for value in test.comparators):
                return True
    return False


def imported_roots(tree: ast.AST) -> set[str]:
    roots: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            roots.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            roots.add(node.module.split(".")[0])
    return roots


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("collected"))
    parser.add_argument("--output", type=Path, default=Path("entrypoints.generated.json"))
    args = parser.parse_args()
    root = args.root.resolve()
    entries = []
    errors = []
    for path in sorted(root.rglob("*.py")):
        rel = path.relative_to(root)
        if any(part.casefold() in SKIP_PARTS for part in rel.parts[1:-1]):
            continue
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=str(rel))
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append({"path": rel.as_posix(), "error": str(exc)})
            continue
        imports = imported_roots(tree)
        main_guard = has_main_guard(tree)
        gui = sorted(imports & GUI_IMPORTS)
        cli = sorted(imports & CLI_IMPORTS)
        if not main_guard and not gui and not cli:
            continue
        repo = rel.parts[0] if rel.parts else "unknown"
        source_path = Path(*rel.parts[1:]) if len(rel.parts) > 1 else Path()
        normalized = rel.as_posix().casefold()
        if repo.casefold() == "eth-key-check" or (repo.casefold() == "bruteforce" and source_path.name != "crypto_research_gui.py") or any(word in normalized for word in ("crack", "private_key", "private-key", "seed-phrase", "key-recovery")):
            risk = "restricted"
        elif any(word in normalized for word in REVIEW_WORDS):
            risk = "review"
        else:
            risk = "standard"
        kind = "gui" if gui else ("cli" if cli or main_guard else "python")
        branch = "master" if repo == "general" else "main"
        entries.append({
            "id": f"{repo}:{source_path.as_posix()}",
            "name": path.stem.replace("_", " ").replace("-", " ").title(),
            "repo": repo,
            "path": source_path.as_posix(),
            "url": f"https://github.com/amerhwitat/{repo}/blob/{branch}/{source_path.as_posix()}",
            "kind": kind,
            "risk": risk,
            "main_guard": main_guard,
            "gui_frameworks": gui,
            "cli_frameworks": cli,
            "imports": sorted(imports),
            "description": "Discovered by AST entry-point scan; inspect imports and runtime requirements before execution."
        })
    report = {
        "schema": "python-gui-entrypoints-v1",
        "source_root": str(root),
        "program_count": len(entries),
        "syntax_or_read_errors": len(errors),
        "programs": entries,
        "errors": errors
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Discovered {len(entries)} candidate entry points; {len(errors)} files had parse/read errors.")
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
