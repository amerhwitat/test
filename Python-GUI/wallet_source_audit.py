"""Static, defensive audit for suspicious wallet-secret generation patterns.

This module only parses Python source. It never imports or executes scanned code,
derives candidate secrets, accesses blockchain services, or handles wallet data.
Findings are heuristic review prompts, not proof of compromise.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
from pathlib import Path
from typing import Iterable

_SECRET_TARGET = re.compile(
    r"(?:^|_)(?:private_?key|privkey|secret|wif|seed|mnemonic)(?:$|_)",
    re.IGNORECASE,
)
_PUBLIC_INPUT = re.compile(
    r"(?:^|_)(?:address|public_?key|pubkey|txid|transaction_?id|"
    r"block_?hash|merkle(?:_root)?|script_?pubkey)(?:$|_)",
    re.IGNORECASE,
)
_HASH_CALLS = {"sha256", "sha3_256", "sha512", "ripemd160", "hashlib_new", "keccak"}
_NETWORK_CALLS = {"post", "put", "request", "urlopen", "send", "sendall"}
_OUTPUT_CALLS = {"print", "debug", "info", "warning", "error", "exception"}


def _names(node: ast.AST) -> set[str]:
    return {n.id.lower() for n in ast.walk(node) if isinstance(n, ast.Name)}


def _targets(node: ast.AST) -> set[str]:
    found: set[str] = set()
    for item in ast.walk(node):
        if isinstance(item, ast.Name) and isinstance(item.ctx, (ast.Store, ast.Param)):
            found.add(item.id.lower())
    return found


def _call_name(node: ast.Call) -> str:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id.lower()
    if isinstance(func, ast.Attribute):
        return func.attr.lower()
    return ""


class _AuditVisitor(ast.NodeVisitor):
    def __init__(self, filename: str) -> None:
        self.filename = filename
        self.findings: list[dict[str, object]] = []

    def add(self, node: ast.AST, category: str, message: str) -> None:
        self.findings.append({
            "file": self.filename,
            "line": getattr(node, "lineno", 1),
            "category": category,
            "message": message,
        })

    def _check_assignment(self, node: ast.AST, targets: Iterable[ast.AST], value: ast.AST) -> None:
        target_names = _targets(ast.Tuple(elts=list(targets), ctx=ast.Store()))
        secret_names = {name for name in target_names if _SECRET_TARGET.search(name) and "public" not in name}
        if not secret_names:
            return
        rhs_names = _names(value)
        public_sources = sorted(name for name in rhs_names if _PUBLIC_INPUT.search(name))
        hash_calls = sorted(
            {_call_name(item) for item in ast.walk(value) if isinstance(item, ast.Call)}
            & _HASH_CALLS
        )
        if public_sources or hash_calls:
            evidence = []
            if public_sources:
                evidence.append("public-derived identifiers: " + ", ".join(public_sources))
            if hash_calls:
                evidence.append("hash functions: " + ", ".join(hash_calls))
            self.add(
                node,
                "deterministic_secret_from_public_data",
                "Secret-like variable assigned from public data or its hash (" + "; ".join(evidence) + "). Review: public blockchain data must not be treated as entropy.",
            )

    def visit_Assign(self, node: ast.Assign) -> None:
        self._check_assignment(node, node.targets, node.value)
        self.generic_visit(node)

    def visit_AnnAssign(self, node: ast.AnnAssign) -> None:
        if node.value is not None:
            self._check_assignment(node, [node.target], node.value)
        self.generic_visit(node)

    def visit_NamedExpr(self, node: ast.NamedExpr) -> None:
        self._check_assignment(node, [node.target], node.value)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        call = _call_name(node)
        referenced = set().union(*(_names(arg) for arg in node.args + list(node.keywords))) if node.args or node.keywords else set()
        sensitive = sorted(name for name in referenced if _SECRET_TARGET.search(name) and "public" not in name)
        if sensitive and call in _NETWORK_CALLS:
            self.add(node, "possible_secret_network_egress", "Secret-like variable passed to a network operation: " + ", ".join(sensitive) + ". Verify that no wallet secret leaves the device.")
        if sensitive and (call in _OUTPUT_CALLS or call.startswith("log")):
            self.add(node, "possible_secret_logging", "Secret-like variable passed to logging/output: " + ", ".join(sensitive) + ". Remove secret-bearing output.")
        self.generic_visit(node)


def audit_source_text(source: str, filename: str = "<memory>") -> list[dict[str, object]]:
    """Return heuristic findings from Python source without executing it."""
    try:
        tree = ast.parse(source, filename=filename)
    except SyntaxError as exc:
        return [{
            "file": filename,
            "line": exc.lineno or 1,
            "category": "syntax_error",
            "message": "Python source could not be parsed; audit coverage is incomplete.",
        }]
    visitor = _AuditVisitor(filename)
    visitor.visit(tree)
    return sorted(visitor.findings, key=lambda item: (int(item["line"]), str(item["category"])))


def audit_path(path: str | Path) -> dict[str, object]:
    """Audit one .py file or recursively scan a directory of Python sources."""
    root = Path(path)
    if root.is_file():
        files = [root] if root.suffix == ".py" else []
    elif root.is_dir():
        ignored = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}
        files = sorted(p for p in root.rglob("*.py") if not any(part in ignored for part in p.parts))
    else:
        raise FileNotFoundError(root)

    findings: list[dict[str, object]] = []
    scanned = 0
    for file in files:
        scanned += 1
        try:
            source = file.read_text(encoding="utf-8", errors="replace")
        except OSError:
            findings.append({
                "file": str(file), "line": 1, "category": "read_error",
                "message": "Source file could not be read; audit coverage is incomplete.",
            })
            continue
        findings.extend(audit_source_text(source, str(file)))
    return {
        "files_scanned": scanned,
        "finding_count": len(findings),
        "findings": findings,
        "limitations": [
            "Static heuristic only; dynamic behavior, aliases, reflection and native extensions may be missed.",
            "A finding is not proof of malicious behavior; manually review the indicated source line.",
            "No code is executed and no wallet secrets or blockchain data are accessed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Defensive static audit for risky wallet-secret handling patterns.")
    parser.add_argument("path", help="Python file or directory to inspect")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON")
    args = parser.parse_args()
    report = audit_path(args.path)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"Scanned {report['files_scanned']} Python file(s); {report['finding_count']} finding(s).")
        for item in report["findings"]:
            print(f"{item['file']}:{item['line']}: [{item['category']}] {item['message']}")
        for note in report["limitations"]:
            print("NOTE: " + note)
    return 1 if report["finding_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
