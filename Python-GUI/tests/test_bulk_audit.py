import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bulk_audit import audit_dataset

ADDRESS = "1BoatSLRHtKNngkdXEeobR76b53LETtpyT"
SECRET = "01" * 32


def test_bulk_csv_detects_private_column_but_discards_values(tmp_path):
    path = tmp_path / "pairs.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["private_key", "public_address"])
        writer.writeheader()
        writer.writerow({"private_key": SECRET, "public_address": ADDRESS})
    report = audit_dataset(path)
    assert len(report) == 1
    assert report[0]["address"] == ADDRESS
    assert report[0]["private_key_present_in_source"] is True
    assert report[0]["private_key_values_processed"] is False
    assert SECRET not in str(report)


def test_txt_imports_valid_public_addresses_only(tmp_path):
    path = tmp_path / "addresses.txt"
    path.write_text(ADDRESS + "\n# comment\n", encoding="utf-8")
    report = audit_dataset(path)
    assert len(report) == 1
    assert report[0]["address"] == ADDRESS
    assert report[0]["status"] == "PUBLIC_ADDRESS"
    assert report[0]["private_key_values_processed"] is False
