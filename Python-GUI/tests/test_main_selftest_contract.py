from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

class MainSelfTestContract(unittest.TestCase):
    def test_launcher_imports_sys_before_self_test_and_cli_dispatch(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("import sys", source)
        self.assertIn("def self_test():", source)
        self.assertIn('"--self-test" in sys.argv', source)
        self.assertIn("chimera-python-gui-selftest.json", source)

if __name__ == "__main__":
    unittest.main()
