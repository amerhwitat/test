import sys
from pathlib import Path
import zipfile
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from smart_model import sanitize_text,prepare_corpus,train

def test_sanitize_redacts_keylike_hex_and_address():
    s,c=sanitize_text("key "+("a"*64)+" address 1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
    assert "a"*64 not in s and "1BoatSLRHtKNngkdXEeobR76b53LETtpyT" not in s
    assert c["private_key_like_hex"]==1 and c["public_address"]==1

def test_zip_import_excludes_candidate_files(tmp_path):
    zpath=tmp_path/"x.zip"
    with zipfile.ZipFile(zpath,"w") as z:
        z.writestr("Generated.txt","synthetic target "+("b"*64))
        z.writestr("training_predictions.txt","candidate outputs")
        z.writestr("btc.txt","1BoatSLRHtKNngkdXEeobR76b53LETtpyT")
        z.writestr("safe.txt","safe machine learning notes "*20)
    m=prepare_corpus(zpath,None,tmp_path/"out")
    s=(tmp_path/"out"/"training_corpus.txt").read_text()
    assert "candidate outputs" not in s and "1BoatSLRHtKNngkdXEeobR76b53LETtpyT" not in s
    assert any(x["name"]=="training_predictions.txt" for x in m["excluded_sources"])

def test_train_creates_cnn_and_gru_models(tmp_path):
    pytest.importorskip("torch")
    corpus=tmp_path/"corpus.txt"
    corpus.write_text(("CNN GRU cryptography sequence learning Python security.\n"*80),encoding="utf-8")
    model,report=train(None,epochs=1,samples=24,corpus_path=corpus)
    assert hasattr(model,"language_gru") and hasattr(model,"language_cnn")
    assert hasattr(model,"risk_gru") and hasattr(model,"risk_cnn")
    assert "cnn" in report["synthetic_sequence_classifiers"]
    assert "gru" in report["synthetic_sequence_classifiers"]
