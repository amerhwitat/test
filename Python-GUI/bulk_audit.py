"""Bulk local verification and read-only Bitcoin public-address balance lookup."""
from __future__ import annotations
import csv,json,time,urllib.request,urllib.error
from pathlib import Path
from coincurve import PublicKey
from core import derive_addresses,hash160,base58check,segwit
def _pubkey_addresses(pubhex:str)->dict:
 raw=bytes.fromhex(pubhex.strip())
 if len(raw) not in (33,65):raise ValueError("Public key must be 33-byte compressed or 65-byte uncompressed secp256k1 hex")
 pub=PublicKey(raw);comp=pub.format(compressed=True);uncomp=pub.format(compressed=False);h=hash160(comp)
 return {"compressed_p2pkh":base58check(0,h),"uncompressed_p2pkh":base58check(0,hash160(uncomp)),"native_segwit_p2wpkh":segwit(h)}
def _get(row,*names):
 for n in names:
  if row.get(n) is not None and str(row[n]).strip():return str(row[n]).strip()
 return ""
def audit_dataset(path):
 p=Path(path);rows=[]
 if p.suffix.lower()==".csv":
  with p.open("r",encoding="utf-8-sig",newline="") as f:
   reader=csv.DictReader(f)
   if not reader.fieldnames:raise ValueError("CSV must have a header row")
   for i,row in enumerate(reader,2):rows.append((i,{str(k).strip().lower():v for k,v in row.items() if k}))
 else:
  with p.open("r",encoding="utf-8-sig") as f:
   for i,line in enumerate(f,1):
    val=line.strip()
    if val and not val.startswith("#"):rows.append((i,{"address":val}))
 results=[]
 for line,row in rows:
  address=_get(row,"public_address","address","btc_address");pubhex=_get(row,"public_key","public_key_hex","pubkey");privhex=_get(row,"private_key","private_key_hex","wif")
  result={"row":line,"address":address or None,"status":"ADDRESS_ONLY","public_key_match":None,"private_key_match":None,"derived_addresses":{}}
  try:
   if pubhex:
    dp=_pubkey_addresses(pubhex);result["derived_addresses"]=dp
    if address:result["public_key_match"]=address in dp.values()
   if privhex:
    derived=derive_addresses(privhex);result["derived_addresses"]=derived
    if pubhex:
     from coincurve import PrivateKey
     result["public_key_match"]=PrivateKey(bytes.fromhex(privhex)).public_key.format(compressed=True)==PublicKey(bytes.fromhex(pubhex)).format(compressed=True)
    if address:result["private_key_match"]=address in derived.values()
    result["status"]="MATCH" if address and result["private_key_match"] and result["public_key_match"] is not False else ("MISMATCH" if address else "PRIVATE_KEY_DERIVED")
   elif pubhex:result["status"]="PUBLIC_KEY_MATCH" if result["public_key_match"] else ("PUBLIC_KEY_MISMATCH" if address else "PUBLIC_KEY_DERIVED")
   elif address:result["status"]="ADDRESS_ONLY"
   else:result["status"]="EMPTY_ROW"
  except Exception as exc:result["status"]="INVALID_INPUT";result["error"]=str(exc)[:180]
  results.append(result)
 return results
def check_balances(addresses,progress=None,delay_seconds=0.25):
 unique=list(dict.fromkeys(a.strip() for a in addresses if a and a.strip()));out=[]
 for i,address in enumerate(unique,1):
  if progress:progress(i,len(unique),address)
  item={"address":address,"balance_sats":None,"balance_btc":None,"status":"ERROR"}
  try:
   req=urllib.request.Request("https://mempool.space/api/address/"+address,headers={"User-Agent":"Chimera-Python-GUI/1.0"})
   with urllib.request.urlopen(req,timeout=15) as response:data=json.loads(response.read().decode("utf-8"))
   chain=data.get("chain_stats",{});mempool=data.get("mempool_stats",{})
   sats=int(chain.get("funded_txo_sum",0))-int(chain.get("spent_txo_sum",0))+int(mempool.get("funded_txo_sum",0))-int(mempool.get("spent_txo_sum",0))
   item.update(balance_sats=sats,balance_btc=sats/100_000_000,status="OK")
  except urllib.error.HTTPError as e:item["error"]=f"HTTP {e.code}"
  except Exception as e:item["error"]=str(e)[:180]
  out.append(item)
  if i<len(unique) and delay_seconds:time.sleep(delay_seconds)
 return out
