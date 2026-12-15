import unittest
from tools.repo_python_inventory import classify_path

class InventoryClassificationTests(unittest.TestCase):
    def test_main_entrypoint(self): self.assertTrue(classify_path("product/main.py")[0])
    def test_package_main(self): self.assertTrue(classify_path("package/__main__.py")[0])
    def test_tool_script(self): self.assertTrue(classify_path("tools/build_release.py")[0])
    def test_tests_excluded(self): self.assertFalse(classify_path("tests/test_gui.py")[0])
    def test_vendor_excluded(self): self.assertFalse(classify_path("vendor/package/main.py")[0])
    def test_library_module(self): self.assertFalse(classify_path("package/crypto_utils.py")[0])

if __name__=="__main__":unittest.main()
