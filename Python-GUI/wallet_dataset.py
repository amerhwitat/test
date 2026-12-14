"""Header-aware, privacy-preserving CSV/TXT wallet dataset inspection.

Private-key columns are detected by header. Their cells are discarded immediately after CSV parsing and never enter report objects, logs, exports, derivation routines, or network requests.
"""
from __future__ import annotations
import csv, re
from pathlib import Path

ALIASES = {
    "address": {"address","public_address","btc_address","bitcoin_address","wallet_address","recipient","addr"},
    "public_key": {"public_key","publickey","pubkey","public_key_hex","pubkey_hex","publickeyhex"},
    "transaction": {"transaction","transactions","tx","txid","tx_hash","transaction_id","transaction_hash","hash"},
    "private_key": {"private_key","privatekey","private_key_hex","privkey","privkey_hex","wif","secret","secret_key","seed","mnemonic","seed_phrase"},
}
def _norm(value):
    return re.sub(r"[^a-z0-9]+","_",str(value or "").strip().lower()).strip("_")
def _is_secret_header(header):
    name=_norm(header)
    return (name in ALIASES["private_key"] or
            ("private" in name and ("key" in name or "wif" in name)) or
            "secret" in name or "mnemonic" in name or "seed_phrase" in name or
            name.endswith("_wif"))
def _field_map(headers):
    mapped={}
    for original in headers:
        name=_norm(original)
        if _is_secret_header(original):
            mapped.setdefault("private_key",original)
            continue
        for kind,names in ALIASES.items():
            if kind!="private_key" and name in names:
                mapped.setdefault(kind,original)
                break
    return mapped

def _discard_secret_cells(headers, data):
    secret_indexes={i for i,header in enumerate(headers) if _is_secret_header(header)}
    if not secret_indexes: return data
    return [[("" if i in secret_indexes else value) for i,value in enumerate(row)] for row in data]

_B58 = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
def _b58decode(text):
    n=0
    for ch in text:
        if ch not in _B58: raise ValueError("invalid Base58 character")
        n=n*58+_B58.index(ch)
    raw=n.to_bytes((n.bit_length()+7)//8,"big") if n else b""
    return bytes(len(text)-len(text.lstrip("1")))+raw
def _base58_type(address):
    raw=_b58decode(address)
    if len(raw)!=25: raise ValueError("invalid Base58Check length")
    import hashlib
    body,checksum=raw[:-4],raw[-4:]
    if hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4]!=checksum:
        raise ValueError("Base58Check checksum mismatch")
    version,payload=body[0],body[1:]
    if len(payload)!=20 or version not in (0,5):
        raise ValueError("not a Bitcoin mainnet P2PKH/P2SH address")
    if version==0:
        return "P2PKH legacy (compressed or uncompressed; address alone cannot distinguish)"
    return "P2SH legacy (often nested SegWit; exact script cannot be inferred from address alone)"
def _bech32_polymod(values):
    generators=(0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3); chk=1
    for value in values:
        top=chk>>25; chk=((chk&0x1ffffff)<<5)^value
        for i,g in enumerate(generators):
            if (top>>i)&1: chk^=g
    return chk
def _bech32_type(address):
    if address.lower()!=address and address.upper()!=address:
        raise ValueError("mixed-case Bech32 address")
    a=address.lower()
    if len(a)>90 or "1" not in a: raise ValueError("invalid Bech32 length or separator")
    hrp,data=a.rsplit("1",1)
    if hrp!="bc" or len(data)<7: raise ValueError("not a Bitcoin mainnet SegWit address")
    try: values=[_BECH32.index(c) for c in data]
    except ValueError: raise ValueError("invalid Bech32 character")
    expanded=[ord(c)>>5 for c in hrp]+[0]+[ord(c)&31 for c in hrp]
    check=_bech32_polymod(expanded+values)
    payload=values[:-6]
    if not payload: raise ValueError("missing witness version")
    version=payload[0]
    if version>16: raise ValueError("invalid witness version")
    acc=bits=0; decoded=[]
    for v in payload[1:]:
        acc=(acc<<5)|v; bits+=5
        while bits>=8:
            bits-=8; decoded.append((acc>>bits)&255)
    if bits>=5 or ((acc<<(8-bits))&255):
        raise ValueError("invalid witness padding")
    if not 2<=len(decoded)<=40: raise ValueError("invalid witness program length")
    if version==0:
        if check!=1 or len(decoded) not in (20,32):
            raise ValueError("invalid Bech32 v0 checksum/program")
        return "P2WPKH native SegWit" if len(decoded)==20 else "P2WSH native SegWit"
    if check!=0x2bc830a3: raise ValueError("invalid Bech32m checksum")
    if version==1 and len(decoded)==32: return "P2TR Taproot (Bech32m)"
    return f"Other SegWit witness v{version} (Bech32m)"
def classify_btc_address(value):
    address=str(value or "").strip()
    if not address: return "Missing"
    try:
        if address.lower().startswith("bc1"): return _bech32_type(address)
        return _base58_type(address)
    except Exception as exc:
        return "Invalid / unsupported: "+str(exc)
def derive_public_addresses(public_key_hex):
    """Derive standard address encodings from public key bytes only."""
    from coincurve import PublicKey
    from core import hash160, base58check, segwit
    point=PublicKey(bytes.fromhex(str(public_key_hex).strip()))
    compressed=point.format(compressed=True)
    uncompressed=point.format(compressed=False)
    h160=hash160(compressed)
    redeem=b"\x00\x14"+h160
    return {
        "compressed_p2pkh":base58check(0,h160),
        "uncompressed_p2pkh":base58check(0,hash160(uncompressed)),
        "nested_segwit_p2sh_p2wpkh":base58check(5,hash160(redeem)),
        "native_segwit_p2wpkh":segwit(h160),
    }
def classify_public_key(value):
    text=str(value or "").strip().lower()
    if not text: return "Missing"
    try:
        raw=bytes.fromhex(text)
        from coincurve import PublicKey
        PublicKey(raw)
        if len(raw)==33 and raw[0] in (2,3): return "Compressed secp256k1 (33-byte)"
        if len(raw)==65 and raw[0]==4: return "Uncompressed secp256k1 (65-byte)"
        return "Valid curve point, unsupported serialization"
    except Exception:
        return "Invalid / unsupported public key"
def _read_file(path):
    text=path.read_text(encoding="utf-8-sig",errors="replace")
    if path.suffix.lower()==".csv":
        try: dialect=csv.Sniffer().sniff(text[:8192],delimiters=",;\t")
        except csv.Error: dialect=csv.excel
        rows=list(csv.reader(text.splitlines(),dialect))
        if not rows: return [],[],False
        return rows[0],_discard_secret_cells(rows[0],rows[1:]),True
    lines=[line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]
    if not lines: return [],[],False
    first=lines[0]
    delim="\t" if "\t" in first else ("," if "," in first else (";" if ";" in first else None))
    if delim:
        rows=list(csv.reader(lines,delimiter=delim))
        headers=rows[0]
        if _field_map(headers): return headers,_discard_secret_cells(headers,rows[1:]),True
    return ["value"],[[line] for line in lines],False
def inspect_wallet_dataset(path):
    source=Path(path)
    headers,raw_rows,has_header=_read_file(source)
    fields=_field_map(headers)
    private_detected="private_key" in fields
    results=[]; addresses=[]; public_keys=[]; transactions=[]
    for index,values in enumerate(raw_rows,2 if has_header else 1):
        # Secret column cells have already been discarded; do not copy them into reports.
        row={headers[i]:values[i] if i<len(values) else ""
             for i in range(len(headers)) if not _is_secret_header(headers[i])}
        def get(kind):
            original=fields.get(kind)
            return str(row.get(original,"") or "").strip() if original else ""
        address=get("address"); pubkey=get("public_key"); tx=get("transaction")
        if not has_header:
            value=str(values[0]).strip() if values else ""
            if value.lower().startswith(("bc1","1","3")): address=value
            elif re.fullmatch(r"(02|03|04)[0-9a-fA-F]{64,128}",value): pubkey=value
            # Unlabelled hex/WIF/unknown strings are intentionally not retained.
        if tx and not re.fullmatch(r"[0-9a-fA-F]{64}",tx): tx=None
        pub_type=classify_public_key(pubkey) if pubkey else "Missing"
        if pub_type.startswith("Invalid"): pubkey=None
        derived=derive_public_addresses(pubkey) if pubkey else {}
        address_type=classify_btc_address(address) if address else "Missing"
        if address_type.startswith("Invalid"): address=None
        item={
            "row":index,"address":address or None,"address_type":address_type,
            "public_key":pubkey or None,"public_key_type":pub_type,
            "derived_public_addresses":derived,
            "matching_public_key_address_forms":[kind for kind,value in derived.items() if address and value==address],
            "transaction":tx or None,
            "private_key_present_in_source":private_detected,
            "status":"PUBLIC_ADDRESS" if address and not address_type.startswith("Invalid") else
                    ("PUBLIC_KEY" if pubkey and not pub_type.startswith("Invalid") else
                    ("TRANSACTION_ID" if tx and re.fullmatch(r"[0-9a-fA-F]{64}",tx) else "NO_RECOGNIZED_PUBLIC_DATA")),
        }
        results.append(item)
        if address and not address_type.startswith(("Invalid","Missing")): addresses.append(address)
        if pubkey and not pub_type.startswith("Invalid"): public_keys.append(pubkey)
        if tx and re.fullmatch(r"[0-9a-fA-F]{64}",tx): transactions.append(tx.lower())
    return {
        "file":source.name,"headers":headers if has_header else [],
        "detected_fields":[kind for kind in ("address","public_key","transaction","private_key") if kind in fields],
        "private_key_column_detected":private_detected,"private_key_values_processed":False,
        "rows":results,"addresses":list(dict.fromkeys(addresses)),
        "public_keys":list(dict.fromkeys(public_keys)),
        "transactions":list(dict.fromkeys(transactions)),
    }
