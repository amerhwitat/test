"""Local wallet recovery safety checks; never derives or exports private keys."""
from __future__ import annotations
import csv
import json
from collections import defaultdict
from pathlib import Path


def classify_utxo(utxo: dict, *, min_relay_fee_sat_vb: float = 1.0) -> dict:
    """Explain spendability flags and conservative fee/dust economics for a UTXO.

    This is diagnostic only: final spendability depends on the wallet, script,
    consensus rules, mempool policy and current fee market.
    """
    value = int(utxo.get("value_sats", 0) or 0)
    confirmations = int(utxo.get("confirmations", 0) or 0)
    coinbase = bool(utxo.get("coinbase", False))
    maturity = int(utxo.get("coinbase_maturity", 100) or 100)
    spendable = utxo.get("spendable")
    solvable = utxo.get("solvable")
    reasons = []
    if spendable is False: reasons.append("Wallet reports this output as not spendable.")
    if solvable is False: reasons.append("Wallet cannot currently solve the spending condition.")
    if coinbase and confirmations < maturity:
        reasons.append(f"Coinbase output is immature ({confirmations}/{maturity} confirmations).")
    if confirmations <= 0: reasons.append("Output is unconfirmed; spending depends on wallet and mempool policy.")
    vbytes = int(utxo.get("estimated_vbytes", 110) or 110)
    fee_rate = float(utxo.get("fee_rate_sat_vb", min_relay_fee_sat_vb) or min_relay_fee_sat_vb)
    fee = max(0, int(vbytes * fee_rate))
    dust_limit = int(utxo.get("dust_limit_sats", 3 * 182 * min_relay_fee_sat_vb))
    uneconomical = value > 0 and value <= fee + dust_limit
    if value <= dust_limit: reasons.append("Output is at or below the configured dust threshold.")
    elif uneconomical: reasons.append("Estimated fee plus dust policy cost is close to or exceeds the output value.")
    if coinbase and confirmations < maturity:
        status = "immature-coinbase"
    elif spendable is False or solvable is False:
        status = "wallet-reported-locked-or-unsolvable"
    elif uneconomical:
        status = "economically-unspendable-at-estimated-fee"
    elif spendable is True and solvable is True:
        status = "wallet-reported-spendable"
    elif confirmations <= 0:
        status = "unconfirmed-policy-dependent"
    else:
        status = "unknown-needs-wallet-verification"
    return {
        "txid": str(utxo.get("txid", "")), "vout": int(utxo.get("vout", 0) or 0),
        "value_sats": value, "confirmations": confirmations, "status": status,
        "estimated_fee_sats": fee, "dust_limit_sats": dust_limit,
        "estimated_net_sats": value - fee, "reasons": reasons,
        "diagnostic_only": True,
    }


def analyze_utxo_file(path: str | Path) -> list[dict]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if isinstance(data, dict): data = data.get("utxos", [])
    if not isinstance(data, list) or any(not isinstance(row, dict) for row in data):
        raise ValueError("Expected a JSON list of UTXO objects or {'utxos': [...]} object.")
    return [classify_utxo(row) for row in data]


def _strip_hex_prefix(value: str) -> str:
    """Remove one leading 0x/0X so the audit runs on Python 3.8 as well as 3.13."""
    text = value.strip()
    return text[2:] if text[:2].lower() == "0x" else text


def detect_repeated_signature_r(path: str | Path) -> dict:
    """Flag duplicate ECDSA r values for user-owned signature audit; no key recovery."""
    groups = defaultdict(list)
    with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not {"r", "s"}.issubset({x.strip().lower() for x in reader.fieldnames}):
            raise ValueError("Signature CSV must contain r and s headers.")
        for line, row in enumerate(reader, 2):
            lowered = {str(k).strip().lower(): str(v or "").strip() for k, v in row.items()}
            r = _strip_hex_prefix(lowered.get("r", "").lower()).lstrip("0")
            sval = lowered.get("s", "")
            if not r or not sval: continue
            try: int(r, 16); int(_strip_hex_prefix(sval), 16)
            except ValueError: continue
            groups[r].append({"line": line, "txid": lowered.get("txid", ""), "pubkey": lowered.get("pubkey", "")})
    repeated = [{"r": r, "occurrences": rows} for r, rows in groups.items() if len(rows) > 1]
    return {"signatures_with_repeated_r": repeated, "repeated_r_groups": len(repeated),
            "security_note": "Repeated r can indicate nonce reuse or signature-domain collisions. This audit does not recover private keys; verify signatures and rotate wallet credentials using your wallet's supported recovery process."}
