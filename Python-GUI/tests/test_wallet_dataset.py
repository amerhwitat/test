import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wallet_dataset import inspect_wallet_dataset, classify_btc_address, classify_public_key

GENERATOR_COMPRESSED = "0279be667ef9dcbbac55a06295ce870b07029bfcdb2dce28d959f2815b16f81798"
TXID = "ab" * 32
SECRET = "01" * 32


def test_header_aware_csv_classifies_public_fields_and_redacts_private_column(tmp_path):
    path = tmp_path / "wallets.csv"
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["Public Address", "Public Key", "Transaction ID", "Private Key"])
        writer.writeheader()
        writer.writerow({
            "Public Address": "1BoatSLRHtKNngkdXEeobR76b53LETtpyT",
            "Public Key": GENERATOR_COMPRESSED,
            "Transaction ID": TXID,
            "Private Key": SECRET,
        })
    report = inspect_wallet_dataset(path)
    assert report["detected_fields"] == ["address", "public_key", "transaction", "private_key"]
    assert report["addresses"] == ["1BoatSLRHtKNngkdXEeobR76b53LETtpyT"]
    assert report["public_keys"] == [GENERATOR_COMPRESSED]
    assert report["transactions"] == [TXID]
    assert report["private_key_column_detected"] is True
    assert SECRET not in str(report)
    assert report["rows"][0]["address_type"].startswith("P2PKH")
    assert report["rows"][0]["public_key_type"].startswith("Compressed secp256k1")


def test_txt_public_address_lines_are_classified(tmp_path):
    path = tmp_path / "addresses.txt"
    path.write_text("1BoatSLRHtKNngkdXEeobR76b53LETtpyT\n# comment\n", encoding="utf-8")
    report = inspect_wallet_dataset(path)
    assert report["addresses"] == ["1BoatSLRHtKNngkdXEeobR76b53LETtpyT"]


def test_unheaded_hex_is_not_assumed_to_be_a_transaction_id(tmp_path):
    path = tmp_path / "unknown.txt"
    path.write_text(TXID + "\n", encoding="utf-8")
    report = inspect_wallet_dataset(path)
    assert report["transactions"] == []
    assert report["private_key_values_processed"] is False


def test_address_and_public_key_classifiers():
    assert classify_btc_address("1BoatSLRHtKNngkdXEeobR76b53LETtpyT").startswith("P2PKH")
    assert classify_public_key(GENERATOR_COMPRESSED).startswith("Compressed secp256k1")
