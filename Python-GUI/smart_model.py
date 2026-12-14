"""Safe local RNN language model and synthetic weak-generator research policy."""
from __future__ import annotations
import json,re,secrets,zipfile
from pathlib import Path
HEX64=re.compile(r"(?i)(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
PUBKEY=re.compile(r"(?i)(?<![0-9a-f])(?:04[0-9a-f]{128}|02[0-9a-f]{64}|03[0-9a-f]{64})(?![0-9a-f])")
WIF=re.compile(r"(?<![1-9A-HJ-NP-Za-km-z])[5KL][1-9A-HJ-NP-Za-km-z]{50,51}(?![1-9A-HJ-NP-Za-km-z])")
ADDR=re.compile(r"(?i)(?<![1-9A-HJ-NP-Za-km-z])(?:[13][1-9A-HJ-NP-Za-km-z]{25,34}|bc1[ac-hj-np-z02-9]{11,71})(?![1-9A-HJ-NP-Za-km-z])")
SKIP={"btc.txt","trained.txt","training_predictions.txt","btc-mini.txt","btc-address-recieve.txt","burn-addresses-btc.txt","burn-hex.txt","burn-hex-alone.txt","pk.txt","private_key.txt","known_pairs.csv"}
def sanitize_text(value):
 counts={}
 for name,pattern,token in [("public_key_hex",PUBKEY,"[PUBLIC_KEY_HEX_REDACTED]"),("private_key_like_hex",HEX64,"[64_HEX_REDACTED]"),("wif_like",WIF,"[WIF_REDACTED]"),("public_address",ADDR,"[PUBLIC_ADDRESS_REDACTED]")]:
  counts[name]=len(pattern.findall(value));value=pattern.sub(token,value)
 return value,counts
def prepare_corpus(zip_path,attachment_path=None,output_dir="data"):
 out=Path(output_dir);out.mkdir(parents=True,exist_ok=True);parts=[];included=[];excluded=[];totals={}
 def add(name,raw,source):
  clean,counts=sanitize_text(raw)
  for k,v in counts.items():totals[k]=totals.get(k,0)+v
  if clean.strip():
   parts.append(f"\n\n### SOURCE: {name} ({source})\n\n{clean.strip()}\n")
   included.append({"name":name,"source":source,"characters":len(clean),"redactions":counts})
 with zipfile.ZipFile(zip_path) as z:
  for info in z.infolist():
   if info.is_dir() or Path(info.filename).suffix.lower()!=".txt":continue
   name=Path(info.filename).name
   if name.casefold() in SKIP:
    excluded.append({"name":name,"reason":"address/key/prediction dataset excluded from generative training"});continue
   add(name,z.read(info).decode("utf-8",errors="replace"),"ZIP")
 if attachment_path and Path(attachment_path).is_file():
  p=Path(attachment_path);add(p.name,p.read_text(encoding="utf-8",errors="replace"),"attachment")
 knowledge_path=Path(__file__).resolve().parent/"knowledge_base"/"CHIMERA_MODEL_KNOWLEDGE.md"
 if knowledge_path.is_file():
  notes=knowledge_path.read_text(encoding="utf-8",errors="replace")
  parts.append("\n\n### SOURCE: MODEL_AUTHORED_KNOWLEDGE (assistant-authored curated reference notes)\n\n"+notes+"\n")
  included.append({"name":knowledge_path.name,"source":"assistant-authored curated reference notes","characters":len(notes),"redactions":{}})
 corpus="".join(parts)
 if len(corpus.strip())<100:raise ValueError("Sanitized corpus is too small; add research text notes.")
 (out/"training_corpus.txt").write_text(corpus,encoding="utf-8")
 manifest={"schema_version":1,"corpus_file":"training_corpus.txt","characters":len(corpus),"included_sources":included,"excluded_sources":excluded,"redaction_totals":totals,"policy":"No private-key/WIF/mnemonic values, candidate-key predictions or address lists are language-model targets."}
 (out/"training_corpus_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 return manifest
def train(progress=None,epochs=10,samples=1024,corpus_path=None):
 import numpy as np,torch
 import torch.nn as nn
 from torch.utils.data import DataLoader,TensorDataset
 torch.manual_seed(42);rng=np.random.default_rng(42)
 if corpus_path is None:corpus_path=Path(__file__).resolve().parent/"data"/"training_corpus.txt"
 text=Path(corpus_path).read_text(encoding="utf-8",errors="replace")
 knowledge_path=Path(__file__).resolve().parent/"knowledge_base"/"CHIMERA_MODEL_KNOWLEDGE.md"
 knowledge_marker="### SOURCE: MODEL_AUTHORED_KNOWLEDGE"
 knowledge_included=False
 if knowledge_path.is_file() and knowledge_marker not in text:
  notes=knowledge_path.read_text(encoding="utf-8",errors="replace")
  text += "\n\n"+knowledge_marker+" (assistant-authored curated reference notes)\n\n"+notes+"\n"
  knowledge_included=True
 elif knowledge_marker in text: knowledge_included=True
 if len(text)<100:raise ValueError("Need at least 100 sanitized text characters.")
 vocab=sorted(set(text));stoi={c:i for i,c in enumerate(vocab)};seq=min(96,max(24,len(text)//16));ids=np.array([stoi[c] for c in text],dtype=np.int64);usable=(len(ids)-1)//seq*seq
 lx=torch.tensor(ids[:usable].reshape(-1,seq),dtype=torch.long);ly=torch.tensor(ids[1:usable+1].reshape(-1,seq),dtype=torch.long)
 class LM(nn.Module):
  def __init__(self):
   super().__init__();self.emb=nn.Embedding(len(vocab),32);self.rnn=nn.GRU(32,48,num_layers=2,batch_first=True,dropout=.1);self.out=nn.Linear(48,len(vocab))
  def forward(self,x):
   y,_=self.rnn(self.emb(x));return self.out(y)
 class Detector(nn.Module):
  def __init__(self):
   super().__init__();self.rnn=nn.GRU(8,48,num_layers=2,batch_first=True,dropout=.1);self.out=nn.Sequential(nn.Linear(48,48),nn.ReLU(),nn.Linear(48,2))
  def forward(self,x):
   _,h=self.rnn(x);return self.out(h[-1])
 class Bundle(nn.Module):
  def __init__(self):
   super().__init__();self.language_model=LM();self.risk_detector=Detector()
 model=Bundle();device=torch.device("cuda" if torch.cuda.is_available() else "cpu");model.to(device)
 ce=nn.CrossEntropyLoss();opt=torch.optim.AdamW(model.language_model.parameters(),lr=.001);loader=DataLoader(TensorDataset(lx,ly),batch_size=16,shuffle=True);lm_losses=[]
 for ep in range(max(1,epochs)):
  model.language_model.train();total=0.
  for x,y in loader:
   x=x.to(device);y=y.to(device);opt.zero_grad(set_to_none=True);loss=ce(model.language_model(x).reshape(-1,len(vocab)),y.reshape(-1));loss.backward();nn.utils.clip_grad_norm_(model.language_model.parameters(),1);opt.step();total+=float(loss.detach())
  avg=total/max(1,len(loader));lm_losses.append(avg)
  if progress:progress(ep+1,max(1,epochs)*2,avg)
 def weak():
  mode=int(rng.integers(0,4))
  if mode==0:return bytes([int(rng.integers(256))])*32
  if mode==1:return rng.integers(0,256,4,dtype=np.uint8).tobytes()+bytes(28)
  if mode==2:return rng.integers(0,256,8,dtype=np.uint8).tobytes()*4
  return bytes(16)+rng.integers(0,256,16,dtype=np.uint8).tobytes()
 def bits(b):return np.unpackbits(np.frombuffer(b,dtype=np.uint8)).reshape(32,8).astype(np.float32)
 xx=[];yy=[]
 for _ in range(samples):xx.extend((bits(secrets.token_bytes(32)),bits(weak())));yy.extend((0,1))
 xx=np.asarray(xx,dtype=np.float32);yy=np.asarray(yy,dtype=np.int64);order=rng.permutation(len(yy));xx=xx[order];yy=yy[order];cut=max(2,int(.8*len(yy)))
 tx=torch.tensor(xx[:cut]);ty=torch.tensor(yy[:cut]);vx=torch.tensor(xx[cut:]);vy=torch.tensor(yy[cut:])
 opt=torch.optim.AdamW(model.risk_detector.parameters(),lr=.001);dl=DataLoader(TensorDataset(tx,ty),batch_size=24,shuffle=True);baseline=0.;losses=[];rewards=[]
 for ep in range(max(1,epochs)):
  model.risk_detector.train();total=0.;reward_sum=0.
  for x,y in dl:
   x=x.to(device);y=y.to(device);opt.zero_grad(set_to_none=True);logits=model.risk_detector(x);sup=ce(logits,y);dist=torch.distributions.Categorical(logits=logits);action=dist.sample();reward=torch.where(action.eq(y),1.,-1.);policy=-(dist.log_prob(action)*(reward-baseline).detach()).mean();loss=sup+.1*policy
   loss.backward();nn.utils.clip_grad_norm_(model.risk_detector.parameters(),1);opt.step();r=float(reward.mean().detach());baseline=.9*baseline+.1*r;reward_sum+=r;total+=float(loss.detach())
  avg=total/max(1,len(dl));losses.append(avg);rewards.append(reward_sum/max(1,len(dl)))
  if progress:progress(max(1,epochs)+ep+1,max(1,epochs)*2,avg)
 model.eval()
 with torch.no_grad():
  pred=model.risk_detector(vx.to(device)).argmax(1).cpu() if len(vy) else torch.empty(0,dtype=torch.long)
  acc=float((pred==vy).float().mean()) if len(vy) else 0.
  tp=int(((pred==1)&(vy==1)).sum());tn=int(((pred==0)&(vy==0)).sum())
  fp=int(((pred==1)&(vy==0)).sum());fn=int(((pred==0)&(vy==1)).sum())
  precision=tp/max(1,tp+fp);recall=tp/max(1,tp+fn);specificity=tn/max(1,tn+fp)
  f1=2*precision*recall/max(1e-12,precision+recall);balanced=(recall+specificity)/2
 report={"model":"Chimera Smart Research Model","components":["2-layer character-level GRU language model","2-layer synthetic weak-RNG detector","REINFORCE reward policy"],"language_model":{"training_characters":len(text),"vocabulary_size":len(vocab),"epochs":max(1,epochs),"losses":lm_losses},"risk_detector":{"input_bits":256,"layout":"32 time steps x 8 bits per byte","synthetic_samples_per_class":samples,"validation_accuracy":acc,"validation_precision":precision,"validation_recall":recall,"validation_f1":f1,"validation_balanced_accuracy":balanced,"validation_confusion_matrix":{"true_negative":tn,"false_positive":fp,"false_negative":fn,"true_positive":tp},"losses":losses,"mean_epoch_reward":rewards},"device":str(device),"scope":"Text modeling and synthetic weak-generator classification only; no cryptographic inversion or wallet-key recovery.","evaluation_caveat":"Synthetic-only validation does not establish real-world key security or detect arbitrary weak generators.","knowledge_base_included":knowledge_included,"knowledge_base_source":"knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md" if knowledge_included else None}
 return model,report
