import ast
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import scan_entrypoints


class EntrypointScannerTests(unittest.TestCase):
    def test_detects_main_guard(self):
        tree = ast.parse('if __name__ == "__main__":\n    main()\n')
        self.assertTrue(scan_entrypoints.has_main_guard(tree))

    def test_detects_gui_and_cli_imports(self):
        tree = ast.parse('import tkinter\nimport argparse\n')
        roots = scan_entrypoints.imported_roots(tree)
        self.assertIn("tkinter", roots)
        self.assertIn("argparse", roots)

    def test_scans_repo_named_test_without_skipping_it(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "collected"
            target = root / "test" / "tools" / "entry.py"
            target.parent.mkdir(parents=True)
            target.write_text('import argparse\nif __name__ == "__main__":\n    print("ok")\n', encoding="utf-8")
            output = Path(temp) / "entrypoints.json"
            old_argv = sys.argv
            try:
                sys.argv = ["scan_entrypoints.py", "--root", str(root), "--output", str(output)]
                self.assertEqual(scan_entrypoints.main(), 0)
            finally:
                sys.argv = old_argv
            import json
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(result["program_count"], 1)
            self.assertEqual(result["programs"][0]["repo"], "test")
            self.assertEqual(result["programs"][0]["path"], "tools/entry.py")

    def test_restricts_private_key_and_eth_key_programs(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "collected"
            for repo, path in [("eth-key-check", "crypto_gui.py"), ("bruteforce", "project2.py"),
                               ("bruteforce", "crypto_research_gui.py")]:
                target = root / repo / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text('if __name__ == "__main__":\n    pass\n', encoding="utf-8")
            output = Path(temp) / "entrypoints.json"
            old_argv = sys.argv
            try:
                sys.argv = ["scan_entrypoints.py", "--root", str(root), "--output", str(output)]
                scan_entrypoints.main()
            finally:
                sys.argv = old_argv
            import json
            result = json.loads(output.read_text(encoding="utf-8"))
            risks = {(x["repo"], x["path"]): x["risk"] for x in result["programs"]}
            self.assertEqual(risks[("eth-key-check", "crypto_gui.py")], "restricted")
            self.assertEqual(risks[("bruteforce", "project2.py")], "restricted")
            self.assertEqual(risks[("bruteforce", "crypto_research_gui.py")], "review")


if __name__ == "__main__":
    unittest.main()
