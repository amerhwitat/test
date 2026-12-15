"""Tests for the non-executing wallet source audit."""
from wallet_source_audit import audit_source_text, audit_path


def test_flags_private_key_derived_from_public_address_hash():
    source = """
import hashlib
private_key = hashlib.sha256(address.encode()).digest()
"""
    findings = audit_source_text(source, "sample.py")
    assert [item["category"] for item in findings] == ["deterministic_secret_from_public_data"]


def test_flags_secret_network_egress_and_logging():
    source = """
requests.post(endpoint, json={"private_key": private_key})
logger.info("secret=%s", private_key)
"""
    findings = audit_source_text(source)
    categories = {item["category"] for item in findings}
    assert "possible_secret_network_egress" in categories
    assert "possible_secret_logging" in categories


def test_does_not_flag_random_secret_generation_or_public_key_name():
    source = """
private_key = secrets.token_bytes(32)
public_key = derive_public_key(private_key)
"""
    assert audit_source_text(source) == []


def test_syntax_error_is_reported_without_execution():
    findings = audit_source_text("private_key = (", "broken.py")
    assert findings[0]["category"] == "syntax_error"


def test_directory_scan_counts_python_files(tmp_path):
    (tmp_path / "clean.py").write_text("value = 1", encoding="utf-8")
    (tmp_path / "risky.py").write_text("secret = sha256(txid)", encoding="utf-8")
    (tmp_path / ".venv").mkdir()
    (tmp_path / ".venv" / "ignored.py").write_text("private_key = address", encoding="utf-8")
    report = audit_path(tmp_path)
    assert report["files_scanned"] == 2
    assert report["finding_count"] == 1
