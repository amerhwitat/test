"""Cryptographic primitives and safe, local CSV verification for Chimera GUI."""
import csv, hashlib, re
from collections import Counter
from coincurve import PrivateKey

ORDER=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
ALPHABET='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
CHARSET='qpzry9x8gf2tvdw0s3jn54khce6mua7l'
def sha256(b): return hashlib.sha256(b).digest()
def hash160(b):
    h=hashlib.new('ripemd160'); h.update(sha256(b)); return h.digest()
def base58(b):
    n=int.from_bytes(b,'big'); out=''
    while n: n,r=divmod(n,58); out=ALPHABET[r]+out
    return '1'*(len(b)-len(b.lstrip(b'\0')))+(out or '')
def base58check(ver,payload):
    body=bytes([ver])+payload; return base58(body+sha256(sha256(body))[:4])
def polymod(v):
    gen=(0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3); chk=1
    for x in v:
        top=chk>>25; chk=((chk&0x1ffffff)<<5)^x
        for i,g in enumerate(gen):
            if (top>>i)&1: chk^=g
    return chk
def convertbits(data,fb,tb,pad=True):
    acc=bits=0; out=[]; maxv=(1<<tb)-1
    for v in data:
        if v<0 or v>>fb: raise ValueError('Invalid bit group')
        acc=(acc<<fb)|v; bits+=fb
        while bits>=tb: bits-=tb; out.append((acc>>bits)&maxv)
    if pad and bits: out.append((acc<<(tb-bits))&maxv)
    elif not pad and (bits>=fb or ((acc<<(tb-bits))&maxv)): raise ValueError('Invalid padding')
    return out
def segwit(program,hrp='bc'):
    if len(program) not in (20,32): raise ValueError('Witness-v0 program must be 20 or 32 bytes')
    data=[0]+convertbits(program,8,5); expand=[ord(c)>>5 for c in hrp]+[0]+[ord(c)&31 for c in hrp]
    pm=polymod(expand+data+[0]*6)^1; check=[(pm>>(5*(5-i)))&31 for i in range(6)]
    return hrp+'1'+''.join(CHARSET[x] for x in data+check)
def derive_addresses(keyhex):
    if not re.fullmatch(r'[0-9a-fA-F]{64}',keyhex.strip()): raise ValueError('Private key must be 64 hex characters')
    secret=bytes.fromhex(keyhex.strip()); scalar=int.from_bytes(secret,'big')
    if not 1<=scalar<ORDER: raise ValueError('Private key outside secp256k1 range')
    pub=PrivateKey(secret).public_key
    c=pub.format(compressed=True); u=pub.format(compressed=False); hc=hash160(c)
    nested_script=b'\\x00\\x14'+hc
    return {'compressed_p2pkh':base58check(0,hc),
            'uncompressed_p2pkh':base58check(0,hash160(u)),
            'nested_segwit_p2sh_p2wpkh':base58check(5,hash160(nested_script)),
            'native_segwit_p2wpkh':segwit(hc)}
def audit_csv(path):
    out={'total_records':0,'valid_matches':0,'mismatches':0,'invalid_records':0,'duplicate_keys':0,'duplicate_addresses':0,'records':[]}
    keys=Counter(); addresses=Counter()
    with open(path,newline='',encoding='utf-8-sig') as f:
        rd=csv.DictReader(f)
        if not rd.fieldnames or not {'private_key','address'}.issubset(rd.fieldnames): raise ValueError('CSV needs private_key,address columns')
        for line,row in enumerate(rd,2):
            out['total_records']+=1; key=(row.get('private_key') or '').strip(); addr=(row.get('address') or '').strip()
            if key: keys[hashlib.sha256(key.encode()).hexdigest()]+=1
            if addr: addresses[addr]+=1
            try:
                match=addr in derive_addresses(key).values(); status='MATCH' if match else 'ADDRESS_MISMATCH'
                out['valid_matches' if match else 'mismatches']+=1
            except Exception as e: status=str(e)[:120]; out['invalid_records']+=1; match=False
            out['records'].append({'line':line,'match':match,'status':status})
    out['duplicate_keys']=sum(n-1 for n in keys.values() if n>1); out['duplicate_addresses']=sum(n-1 for n in addresses.values() if n>1)
    out['match_rate']=out['valid_matches']/out['total_records'] if out['total_records'] else 0
    out['security_note']='Private-key values are excluded from this report.'
    return out
