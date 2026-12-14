"""Read-only public blockchain portfolio explorer and wallet handoff helpers.

No seed/private-key import, signing, custody, or transaction broadcast is performed.
Transactions are prepared as standard wallet URIs / unsigned request payloads for
review and signing in a user's own wallet or hardware wallet.
"""
from __future__ import annotations
from decimal import Decimal, InvalidOperation
from urllib.parse import quote, urlencode
import json
import re
import urllib.error
import urllib.request

BTC_API = "https://mempool.space/api"
CHAINS = {
    "Ethereum": {"chain_id": 1, "symbol": "ETH", "api": "https://eth.blockscout.com/api/v2", "rpc": "https://ethereum-rpc.publicnode.com"},
    "Optimism": {"chain_id": 10, "symbol": "ETH", "api": "https://optimism.blockscout.com/api/v2", "rpc": "https://optimism-rpc.publicnode.com"},
    "BNB Smart Chain": {"chain_id": 56, "symbol": "BNB", "api": None, "rpc": "https://bsc-dataseed.bnbchain.org"},
    "Polygon": {"chain_id": 137, "symbol": "POL", "api": "https://polygon.blockscout.com/api/v2", "rpc": "https://polygon-bor-rpc.publicnode.com"},
    "Arbitrum One": {"chain_id": 42161, "symbol": "ETH", "api": "https://arbitrum.blockscout.com/api/v2", "rpc": "https://arbitrum-one-rpc.publicnode.com"},
    "Base": {"chain_id": 8453, "symbol": "ETH", "api": "https://base.blockscout.com/api/v2", "rpc": "https://base-rpc.publicnode.com"},
    "Gnosis": {"chain_id": 100, "symbol": "xDAI", "api": "https://gnosis.blockscout.com/api/v2", "rpc": "https://gnosis-rpc.publicnode.com"},
}

def _get_json(url: str, timeout: int = 18):
    req = urllib.request.Request(url, headers={"User-Agent": "ChimeraPythonGUI/2.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def _rpc(endpoint: str, method: str, params: list):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    req = urllib.request.Request(endpoint, data=body, headers={"Content-Type": "application/json", "User-Agent": "ChimeraPythonGUI/2.0"})
    with urllib.request.urlopen(req, timeout=18) as response:
        result = json.loads(response.read().decode("utf-8"))
    if result.get("error"):
        raise RuntimeError(result["error"].get("message", "RPC request failed"))
    return result.get("result")

def _valid_evm(address: str) -> str:
    value = address.strip()
    if not re.fullmatch(r"0x[0-9a-fA-F]{40}", value):
        raise ValueError("EVM address must be 0x followed by exactly 40 hexadecimal characters")
    return value

def _valid_btc(address: str) -> str:
    value = address.strip()
    if not (re.fullmatch(r"[13][1-9A-HJ-NP-Za-km-z]{25,34}", value) or re.fullmatch(r"bc1[ac-hj-np-z02-9]{11,87}", value, re.I)):
        raise ValueError("Enter a valid-looking Bitcoin mainnet address (legacy, SegWit or Taproot)")
    return value

def inspect_bitcoin_address(address: str) -> dict:
    address = _valid_btc(address)
    data = _get_json(f"{BTC_API}/address/{quote(address, safe='')}")
    chain, pending = data.get("chain_stats", {}), data.get("mempool_stats", {})
    confirmed = int(chain.get("funded_txo_sum", 0)) - int(chain.get("spent_txo_sum", 0))
    unconfirmed = int(pending.get("funded_txo_sum", 0)) - int(pending.get("spent_txo_sum", 0))
    txs = _get_json(f"{BTC_API}/address/{quote(address, safe='')}/txs")
    history = []
    for tx in txs[:50]:
        status = tx.get("status", {})
        history.append({
            "txid": tx.get("txid", ""),
            "confirmed": bool(status.get("confirmed")),
            "time": status.get("block_time"),
            "fee_sats": tx.get("fee"),
            "incoming_sats": sum(int(v.get("value", 0)) for v in tx.get("vout", []) if v.get("scriptpubkey_address") == address),
            "outgoing_sats": sum(int(v.get("value", 0)) for v in tx.get("vin", []) if v.get("prevout", {}).get("scriptpubkey_address") == address),
        })
    return {"chain": "Bitcoin", "address": address, "asset": "BTC", "confirmed_sats": confirmed,
            "pending_sats": unconfirmed, "balance_btc": str(Decimal(confirmed + unconfirmed) / Decimal(100_000_000)),
            "tx_count": int(chain.get("tx_count", 0)) + int(pending.get("tx_count", 0)), "transactions": history,
            "provider": "mempool.space", "read_only": True}


def _token_transfers(api: str, address: str) -> list:
    try:
        payload = _get_json(f"{api}/addresses/{address}/token-transfers")
        items = payload.get("items", []) if isinstance(payload, dict) else []
        out = []
        for item in items[:50]:
            token = item.get("token", {})
            out.append({"tx_hash": item.get("transaction_hash"), "from": item.get("from", {}).get("hash"),
                        "to": item.get("to", {}).get("hash"), "value": item.get("total", {}).get("value"),
                        "symbol": token.get("symbol"), "timestamp": item.get("timestamp")})
        return out
    except Exception:
        return []

def inspect_evm_address(chain_name: str, address: str) -> dict:
    if chain_name not in CHAINS:
        raise ValueError("Unsupported EVM network")
    address = _valid_evm(address)
    cfg = CHAINS[chain_name]
    if not cfg.get("api"):
        wei = int(_rpc(cfg["rpc"], "eth_getBalance", [address, "latest"]), 16)
        return {"chain": chain_name, "chain_id": cfg["chain_id"], "address": address,
                "asset": cfg["symbol"], "balance_wei": str(wei),
                "balance": str(Decimal(wei) / Decimal(10**18)), "token_balances": [],
                "token_transfers": [], "tx_count": None, "transactions": [],
                "history_available": False, "provider": "BNB Chain official public JSON-RPC",
                "read_only": True}
    data = _get_json(f"{cfg['api']}/addresses/{address}")
    wei = int(data.get("coin_balance") or "0")
    tokens = []
    try:
        raw_tokens = _get_json(f"{cfg['api']}/addresses/{address}/tokens?type=ERC-20")
        token_items = raw_tokens.get("items", []) if isinstance(raw_tokens, dict) else raw_tokens
        for item in token_items[:100]:
            token = item.get("token", {})
            value = item.get("value")
            decimals = int(token.get("decimals") or 0)
            amount = Decimal(str(value or "0")) / (Decimal(10) ** decimals)
            tokens.append({"symbol": token.get("symbol") or "?", "name": token.get("name") or "",
                           "contract": token.get("address_hash"), "balance": str(amount)})
    except Exception:
        tokens = []
    txdata = _get_json(f"{cfg['api']}/addresses/{address}/transactions")
    items = txdata.get("items", []) if isinstance(txdata, dict) else []
    history = []
    for tx in items[:50]:
        history.append({"hash": tx.get("hash"), "from": (tx.get("from") or {}).get("hash"),
                        "to": (tx.get("to") or {}).get("hash"), "value_wei": tx.get("value"),
                        "status": tx.get("status"), "timestamp": tx.get("timestamp"),
                        "fee": tx.get("fee", {}).get("value") if isinstance(tx.get("fee"), dict) else tx.get("fee")})
    return {"chain": chain_name, "chain_id": cfg["chain_id"], "address": address, "asset": cfg["symbol"],
            "balance_wei": str(wei), "balance": str(Decimal(wei) / Decimal(10**18)),
            "token_balances": tokens, "token_transfers": _token_transfers(cfg["api"], address), "tx_count": data.get("transactions_count"), "transactions": history,
            "provider": "Blockscout-compatible public API", "read_only": True}

def inspect_address(network: str, address: str) -> dict:
    if network == "Bitcoin":
        return inspect_bitcoin_address(address)
    return inspect_evm_address(network, address)

def build_payment_request(network: str, recipient: str, amount: str, *, asset_contract: str | None = None) -> dict:
    """Build a wallet handoff URI; never signs or broadcasts."""
    try:
        qty = Decimal(amount.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError("Enter a valid positive amount")
    if not qty.is_finite() or qty <= 0:
        raise ValueError("Amount must be greater than zero")
    if network == "Bitcoin":
        recipient = _valid_btc(recipient)
        uri = "bitcoin:" + recipient + "?" + urlencode({"amount": format(qty, "f")})
        return {"network": network, "recipient": recipient, "amount": format(qty, "f"), "asset": "BTC",
                "wallet_uri": uri, "signing": "Open this request in your Bitcoin wallet; review and sign there.",
                "broadcast": False}
    if network not in CHAINS:
        raise ValueError("Unsupported network")
    recipient = _valid_evm(recipient)
    cfg = CHAINS[network]
    if asset_contract:
        contract = _valid_evm(asset_contract)
        # EIP-681 ERC-20 transfer request. The wallet resolves decimals/fees and displays the token.
        uri = f"ethereum:{contract}@{cfg['chain_id']}/transfer?address={recipient}&uint256={int(qty)}"
        asset = contract
    else:
        wei = int(qty * Decimal(10**18))
        if wei <= 0:
            raise ValueError("Amount is below the network's base unit")
        uri = f"ethereum:{recipient}@{cfg['chain_id']}?value={wei}"
        asset = cfg["symbol"]
    return {"network": network, "chain_id": cfg["chain_id"], "recipient": recipient, "amount": format(qty, "f"),
            "asset": asset, "wallet_uri": uri, "signing": "Open in a compatible wallet; verify network, recipient, asset and fee, then sign there.",
            "broadcast": False}

