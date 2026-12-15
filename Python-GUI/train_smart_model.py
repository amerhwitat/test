"""Train the local Smart Model and save checkpoint/report."""
import argparse,json,hashlib
from pathlib import Path
from training import train
def main():
 root=Path(__file__).resolve().parent;p=argparse.ArgumentParser()
 p.add_argument("--corpus",default=str(root/"data"/"training_corpus.txt"));p.add_argument("--epochs",type=int,default=5);p.add_argument("--samples-per-class",type=int,default=1024);p.add_argument("--output-dir",default=str(root/"models"))
 a=p.parse_args();out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
 def cb(i,n,loss):print(f"epoch {i}/{n} loss={loss:.6f}",flush=True)
 model,report=train(cb,a.epochs,a.samples_per_class,a.corpus)
 import torch
 model.eval()
 vocab_size=model.language_gru.emb.num_embeddings
 with torch.no_grad():
  smoke=model(text_tokens=torch.randint(0,vocab_size,(2,64)),bit_sequences=torch.rand(2,32,8))
 if smoke["language_logits"].shape!=(2,64,vocab_size) or smoke["risk_probabilities"].shape!=(2,2):
  raise RuntimeError("Integrated CNN/GRU ensemble forward-pass validation failed.")
 if not torch.allclose(smoke["risk_probabilities"].sum(dim=-1),torch.ones(2),atol=1e-5):
  raise RuntimeError("Fused sequence-risk probabilities are not normalized.")
 report["ensemble_smoke_test"]={"passed":True,"language_logits_shape":list(smoke["language_logits"].shape),"risk_probabilities_shape":list(smoke["risk_probabilities"].shape),"language_components":["GRU","causal CNN","causal Transformer"],"risk_components":["GRU","CNN","hybrid CNN-GRU"],"fused_probability_sums":smoke["risk_probabilities"].sum(dim=-1).cpu().tolist()}
 torch.save(model.state_dict(),out/"chimera_smart_model.pt");checkpoint=out/"chimera_smart_model.pt";report["checkpoint_path"]="models/chimera_smart_model.pt";report["checkpoint_sha256"]=hashlib.sha256(checkpoint.read_bytes()).hexdigest();report["checkpoint_bytes"]=checkpoint.stat().st_size
 (out/"chimera_smart_model_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print(json.dumps(report,indent=2))
if __name__=="__main__":main()
