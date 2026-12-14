import sys,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smart_model import sanitize_text,prepare_corpus
def test_sanitize_redacts_keylike_hex_and_address():
 s,c=sanitize_text("key "+("a"*64)+" address 1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
 assert "a"*64 not in s and "1BoatSLRHtKNngkdXEeobR76b53LETtpyT" not in s
 assert c["private_key_like_hex"]==1 and c["public_address"]==1
def test_zip_import_excludes_candidate_files(tmp_path):
 zpath=tmp_path/"x.zip"
 with zipfile.ZipFile(zpath,"w") as z:
  z.writestr("Generated.txt","note "+("b"*64));z.writestr("training_predictions.txt","candidate outputs");z.writestr("btc.txt","1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
 m=prepare_corpus(zpath,None,tmp_path/"out");s=(tmp_path/"out"/"training_corpus.txt").read_text()
 assert "candidate outputs" not in s and "1BoatSLRHtKNngkdXEeobR76b53LETtpyT" not in s and "b"*64 not in s
 assert any(x["name"]=="training_predictions.txt" for x in m["excluded_sources"])
