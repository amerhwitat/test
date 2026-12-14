import sys,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bulk_audit import audit_dataset
from core import derive_addresses
KEY="0000000000000000000000000000000000000000000000000000000000000001"
def test_bulk_csv_verifies_known_key_and_redacts_secret(tmp_path):
 addr=derive_addresses(KEY)["compressed_p2pkh"];p=tmp_path/"pairs.csv"
 with p.open("w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=["private_key","public_address"]);w.writeheader();w.writerow({"private_key":KEY,"public_address":addr})
 r=audit_dataset(p)[0]
 assert r["status"]=="MATCH" and r["private_key_match"] is True
 assert KEY not in str(r)
def test_txt_imports_addresses_only(tmp_path):
 p=tmp_path/"addresses.txt";p.write_text("bc1qexample\\n# comment\\n")
 r=audit_dataset(p)
 assert len(r)==1 and r[0]["status"]=="ADDRESS_ONLY"
