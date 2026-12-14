import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from wallet_recovery import classify_utxo, analyze_utxo_file, detect_repeated_signature_r


def test_immature_coinbase_is_not_spendable():
    result = classify_utxo({"txid":"a"*64,"vout":0,"value_sats":5000,"coinbase":True,"confirmations":12})
    assert result["status"] == "immature-coinbase"
    assert any("immature" in reason.lower() for reason in result["reasons"])


def test_wallet_locked_and_unsolvable_are_reported():
    result = classify_utxo({"value_sats":100000,"spendable":False,"solvable":False})
    assert result["status"] == "wallet-reported-locked-or-unsolvable"


def test_dust_or_uneconomical_output_is_flagged():
    result = classify_utxo({"value_sats":100,"confirmations":100,"estimated_vbytes":200,"fee_rate_sat_vb":5})
    assert result["status"] == "economically-unspendable-at-estimated-fee"


def test_utxo_json_loader(tmp_path):
    path = tmp_path / "utxos.json"
    path.write_text(json.dumps({"utxos":[{"value_sats":1000,"confirmations":2}]}),encoding="utf-8")
    result = analyze_utxo_file(path)
    assert len(result) == 1
    assert result[0]["diagnostic_only"] is True


def test_repeated_signature_r_is_flagged_without_key_recovery(tmp_path):
    path = tmp_path / "signatures.csv"
    with path.open("w",newline="",encoding="utf-8") as handle:
        writer = csv.DictWriter(handle,fieldnames=["txid","r","s"])
        writer.writeheader()
        writer.writerow({"txid":"one","r":"0x1234","s":"0x5678"})
        writer.writerow({"txid":"two","r":"0x1234","s":"0x9abc"})
    result = detect_repeated_signature_r(path)
    assert result["repeated_r_groups"] == 1
    assert len(result["signatures_with_repeated_r"][0]["occurrences"]) == 2
    assert "does not recover" in result["security_note"]
