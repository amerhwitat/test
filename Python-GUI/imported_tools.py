"""Safe public-data utilities consolidated from the supplied Python/BTC archive."""
from __future__ import annotations
import hashlib,re
from typing import Any
_B58="123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_B32="qpzry9x8gf2tvdw0s3jn54khce6mua7l"
_GEN=(0x3B6A57B2,0x26508E6D,0x1EA119FA,0x3D4233DD,0x2A1462B3)
HISTORICAL_PERIODS=[
 {"key":"paleolithic","name":"Paleolithic","parent":"prehistory","start":-2500000,"end":-40000,"notes":"Lower/Middle/Upper Paleolithic umbrella."},
 {"key":"epipaleolithic","name":"Epipaleolithic","parent":"prehistory","start":-40000,"end":-12000,"notes":"Regional transition terminology; dates vary."},
 {"key":"neolithic","name":"Neolithic","parent":"prehistory","start":-12000,"end":-6000,"notes":"Regional chronology varies."},
 {"key":"chalcolithic","name":"Chalcolithic","parent":"ancient","start":-6000,"end":-3500,"notes":"Copper/stone transition; regional chronology varies."},
 {"key":"bronze_age","name":"Bronze Age","parent":"ancient","start":-3500,"end":-1250,"notes":"Broad Near Eastern chronology."},
 {"key":"iron_age","name":"Iron Age","parent":"ancient","start":-1250,"end":-333,"notes":"Broad regional chronology."},
 {"key":"hellenistic","name":"Hellenistic / Greek","parent":"classical","start":-333,"end":-65,"notes":"Use local political and archaeological context."},
 {"key":"roman","name":"Roman","parent":"classical","start":-65,"end":324,"notes":"Roman-period Arabia and neighboring regions."},
 {"key":"byzantine","name":"Byzantine / Eastern Roman","parent":"late_antique","start":324,"end":632,"notes":"Broad eastern Roman chronology."},
 {"key":"early_islamic","name":"Early Islamic","parent":"islamic","start":632,"end":900,"notes":"Use dynasty and site metadata for precision."},
 {"key":"medieval","name":"Medieval","parent":"islamic","start":900,"end":1500,"notes":"Broad cross-regional label."},
 {"key":"early_modern","name":"Early Modern","parent":"modern_era","start":1500,"end":1800,"notes":"Broad cross-regional label."},
 {"key":"modern","name":"Modern","parent":"modern_era","start":1800,"end":None,"notes":"Modern and contemporary material."}]
def _b58decode_check(address:str)->bytes:
 n=0
 for ch in address:
  if ch not in _B58:raise ValueError("Invalid Base58 character")
  n=n*58+_B58.index(ch)
 raw=n.to_bytes((n.bit_length()+7)//8,"big") if n else b""
 raw=b"\0"*(len(address)-len(address.lstrip("1")))+raw
 if len(raw)<5:raise ValueError("Invalid Base58Check payload")
 body,check=raw[:-4],raw[-4:]
 if hashlib.sha256(hashlib.sha256(body).digest()).digest()[:4]!=check:raise ValueError("Invalid Base58Check checksum")
 return body
def _polymod(values:list[int])->int:
 chk=1
 for value in values:
  top=chk>>25;chk=((chk&0x1FFFFFF)<<5)^value
  for i,gen in enumerate(_GEN):
   if (top>>i)&1:chk^=gen
 return chk
def _convertbits(values:list[int],frombits:int,tobits:int,pad:bool)->bytes:
 acc=bits=0;result=[];maxv=(1<<tobits)-1
 for value in values:
  if value<0 or value>>frombits:raise ValueError("Invalid Bech32 data value")
  acc=(acc<<frombits)|value;bits+=frombits
  while bits>=tobits:
   bits-=tobits;result.append((acc>>bits)&maxv)
 if pad:
  if bits:result.append((acc<<(tobits-bits))&maxv)
 elif bits>=frombits or ((acc<<(tobits-bits))&maxv):raise ValueError("Invalid Bech32 padding")
 return bytes(result)
def _bech32_witness(address:str)->bytes:
 if len(address)>90 or (address.lower()!=address and address.upper()!=address):raise ValueError("Invalid Bech32 length or mixed case")
 text=address.lower();pos=text.rfind("1")
 if pos<1 or pos+7>len(text):raise ValueError("Invalid Bech32 separator")
 hrp,tail=text[:pos],text[pos+1:]
 try:data=[_B32.index(ch) for ch in tail]
 except ValueError as exc:raise ValueError("Invalid Bech32 character") from exc
 expanded=[ord(c)>>5 for c in hrp]+[0]+[ord(c)&31 for c in hrp];check=_polymod(expanded+data)
 if check not in (1,0x2BC830A3):raise ValueError("Invalid Bech32 checksum")
 payload=data[:-6]
 if not payload:raise ValueError("Missing witness version")
 version=payload[0]
 if version>16:raise ValueError("Invalid witness version")
 program=_convertbits(payload[1:],5,8,False)
 if not 2<=len(program)<=40:raise ValueError("Invalid witness program length")
 if version==0 and (check!=1 or len(program) not in (20,32)):raise ValueError("Invalid v0 witness program")
 if version!=0 and check!=0x2BC830A3:raise ValueError("Witness v1+ requires Bech32m")
 return bytes([0 if version==0 else 0x50+version,len(program)])+program
def address_to_scriptpubkey(address:str)->str:
 """Return scriptPubKey hex for Bitcoin mainnet Base58Check or Bech32/Bech32m."""
 addr=address.strip()
 if not addr:raise ValueError("Address is empty")
 if addr.lower().startswith("bc1"):return _bech32_witness(addr).hex()
 payload=_b58decode_check(addr)
 if len(payload)!=21:raise ValueError("Unexpected Base58Check payload length")
 version,h=payload[0],payload[1:]
 if version==0:return (bytes.fromhex("76a914")+h+bytes.fromhex("88ac")).hex()
 if version==5:return (bytes.fromhex("a914")+h+bytes.fromhex("87")).hex()
 raise ValueError(f"Unsupported mainnet Base58 version: {version:02x}")
def extract_public_keys_from_tx(tx:dict[str,Any])->tuple[str|None,list[str]]:
 """Extract curve-validated public keys from decoded Bitcoin transaction JSON."""
 candidates=[]
 for vin in tx.get("vin",[]) if isinstance(tx,dict) else []:
  if not isinstance(vin,dict):continue
  script=vin.get("scriptSig",{})
  if isinstance(script,dict):candidates.extend(re.findall(r"(?i)(?:02|03)[0-9a-f]{64}|04[0-9a-f]{128}",str(script.get("asm",""))+" "+str(script.get("hex",""))))
  witness=vin.get("witness",[])
  if isinstance(witness,list):candidates.extend(x for x in witness if isinstance(x,str) and re.fullmatch(r"(?i)(?:02|03)[0-9a-f]{64}|04[0-9a-f]{128}",x))
 valid=[]
 try:
  from coincurve import PublicKey
  for item in dict.fromkeys(x.lower() for x in candidates):
   try:valid.append(PublicKey(bytes.fromhex(item)).format(compressed=True).hex())
   except Exception:continue
 except ImportError as exc:raise RuntimeError("Install coincurve to validate public keys") from exc
 return (tx.get("txid") if isinstance(tx,dict) else None),valid
