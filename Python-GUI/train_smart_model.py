"""Train the local Smart Model and save checkpoint/report."""
import argparse,json
from pathlib import Path
from training import train
def main():
 root=Path(__file__).resolve().parent;p=argparse.ArgumentParser()
 p.add_argument("--corpus",default=str(root/"data"/"training_corpus.txt"));p.add_argument("--epochs",type=int,default=10);p.add_argument("--samples-per-class",type=int,default=1024);p.add_argument("--output-dir",default=str(root/"models"))
 a=p.parse_args();out=Path(a.output_dir);out.mkdir(parents=True,exist_ok=True)
 def cb(i,n,loss):print(f"epoch {i}/{n} loss={loss:.6f}",flush=True)
 model,report=train(cb,a.epochs,a.samples_per_class,a.corpus)
 import torch
 torch.save(model.state_dict(),out/"chimera_smart_model.pt");report["checkpoint_path"]="models/chimera_smart_model.pt"
 (out/"chimera_smart_model_report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
 print(json.dumps(report,indent=2))
if __name__=="__main__":main()
