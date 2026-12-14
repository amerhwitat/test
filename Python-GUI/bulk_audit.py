"""Safe bulk public Bitcoin dataset audit and read-only balance lookup."""
from __future__ import annotations
import json, time, urllib.request, urllib.error
from pathlib import Path
from wallet_dataset import inspect_wallet_dataset

def audit_dataset(path):
    report=inspect_wallet_dataset(path)
    # Compatibility fields consumed by the existing GUI; no private-key contents
    # are read or passed to a derivation routine.
    return [{
        "row":item["row"],"address":item.get("address") if not item["address_type"].startswith(("Invalid","Missing")) else None,"status":item["status"],
        "address_type":item["address_type"],"public_key":item.get("public_key"),
        "public_key_type":item["public_key_type"],"transaction":item.get("transaction"),
        "private_key_present_in_source":item["private_key_present_in_source"],
        "private_key_values_processed":False,
    } for item in report["rows"]]

def check_balances(addresses,progress=None,delay_seconds=0.25):
    unique=list(dict.fromkeys(a.strip() for a in addresses if a and a.strip()));out=[]
    for i,address in enumerate(unique,1):
        if progress: progress(i,len(unique),address)
        item={"address":address,"balance_sats":None,"balance_btc":None,"confirmed_sats":None,"unconfirmed_sats":None,"tx_count":None,"funded_sats":None,"spent_sats":None,"address_type":None,"status":"ERROR"}
        try:
            req=urllib.request.Request("https://mempool.space/api/address/"+address,headers={"User-Agent":"Chimera-Python-GUI/2.0"})
            with urllib.request.urlopen(req,timeout=15) as response:data=json.loads(response.read().decode("utf-8"))
            chain=data.get("chain_stats",{});pending=data.get("mempool_stats",{})
            confirmed=int(chain.get("funded_txo_sum",0))-int(chain.get("spent_txo_sum",0))
            unconfirmed=int(pending.get("funded_txo_sum",0))-int(pending.get("spent_txo_sum",0))
            sats=confirmed+unconfirmed
            from wallet_dataset import classify_btc_address
            item.update(balance_sats=sats,balance_btc=sats/100_000_000,confirmed_sats=confirmed,
                        unconfirmed_sats=unconfirmed,tx_count=int(chain.get("tx_count",0))+int(pending.get("tx_count",0)),
                        confirmed_tx_count=int(chain.get("tx_count",0)),mempool_tx_count=int(pending.get("tx_count",0)),
                        funded_sats=int(chain.get("funded_txo_sum",0))+int(pending.get("funded_txo_sum",0)),
                        spent_sats=int(chain.get("spent_txo_sum",0))+int(pending.get("spent_txo_sum",0)),
                        address_type=classify_btc_address(address),status="OK",provider="mempool.space",read_only=True)
        except urllib.error.HTTPError as exc:item["error"]=f"HTTP {exc.code}"
        except Exception as exc:item["error"]=str(exc)[:180]
        out.append(item)
        if i<len(unique) and delay_seconds:time.sleep(delay_seconds)
    return out
