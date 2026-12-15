"""CNN/GRU learning models and safe corpus preparation for Chimera."""
from __future__ import annotations
import hashlib,json,re,secrets,zipfile
from pathlib import Path
import numpy as np
HEX64=re.compile(r"(?i)(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")
PUBKEY=re.compile(r"(?i)(?<![0-9a-f])(?:04[0-9a-f]{128}|02[0-9a-f]{64}|03[0-9a-f]{64})(?![0-9a-f])")
WIF=re.compile(r"(?<![1-9A-HJ-NP-Za-km-z])[5KL][1-9A-HJ-NP-Za-km-z]{50,51}(?![1-9A-HJ-NP-Za-km-z])")
ADDR=re.compile(r"(?i)(?<![1-9A-HJ-NP-Za-km-z])(?:[13][1-9A-HJ-NP-Za-km-z]{25,34}|bc1[ac-hj-np-z02-9]{11,71})(?![1-9A-HJ-NP-Za-km-z])")
SKIP={"btc.txt","trained.txt","training_predictions.txt","btc-mini.txt","btc-address-recieve.txt","burn-addresses-btc.txt","burn-hex.txt","burn-hex-alone.txt","generated.txt","pk.txt","private_key.txt","known_pairs.csv"}
def sanitize_text(value):
 counts={}
 for name,pat,token in [("public_key_hex",PUBKEY,"[PUBLIC_KEY_HEX_REDACTED]"),("private_key_like_hex",HEX64,"[64_HEX_REDACTED]"),("wif_like",WIF,"[WIF_REDACTED]"),("public_address",ADDR,"[PUBLIC_ADDRESS_REDACTED]")]:
  counts[name]=len(pat.findall(value));value=pat.sub(token,value)
 return value,counts
def prepare_corpus(zip_path,attachment_path=None,output_dir="data"):
 out=Path(output_dir);out.mkdir(parents=True,exist_ok=True);parts=[];included=[];excluded=[];totals={}
 def add(name,raw,source):
  clean,counts=sanitize_text(raw)
  for k,v in counts.items():totals[k]=totals.get(k,0)+v
  if clean.strip():
   parts.append(f"\n\n### SOURCE: {name} ({source})\n\n{clean.strip()}\n")
   included.append({"name":name,"source":source,"characters":len(clean),"redactions":counts})
 if zip_path:
  with zipfile.ZipFile(zip_path) as z:
   for info in z.infolist():
    if info.is_dir() or Path(info.filename).suffix.lower()!=".txt":continue
    name=Path(info.filename).name
    if name.casefold() in SKIP:
     excluded.append({"name":name,"reason":"sensitive address/key/prediction dataset excluded from language-model targets"});continue
    add(name,z.read(info).decode("utf-8",errors="replace"),"ZIP")
 if attachment_path and Path(attachment_path).is_file():
  p=Path(attachment_path);add(p.name,p.read_text(encoding="utf-8",errors="replace"),"attachment")
 kb_dir=Path(__file__).resolve().parent/"knowledge_base"
 if kb_dir.is_dir():
  for kb in sorted(kb_dir.glob("*.md")):
   add(kb.name,kb.read_text(encoding="utf-8",errors="replace"),"assistant-authored curated notes")
 corpus="".join(parts)
 if len(corpus.strip())<100:raise ValueError("Sanitized corpus is too small; add safe technical notes.")
 (out/"training_corpus.txt").write_text(corpus,encoding="utf-8")
 manifest={"schema_version":2,"corpus_file":"training_corpus.txt","characters":len(corpus),"included_sources":included,"excluded_sources":excluded,"redaction_totals":totals,"policy":"No private keys, WIFs, mnemonics, address lists or candidate predictions are language-model targets."}
 (out/"training_corpus_manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 return manifest
def _metrics(pred,y):
 tp=int(((pred==1)&(y==1)).sum());tn=int(((pred==0)&(y==0)).sum());fp=int(((pred==1)&(y==0)).sum());fn=int(((pred==0)&(y==1)).sum())
 pr=tp/max(1,tp+fp);re=tp/max(1,tp+fn);sp=tn/max(1,tn+fp);f=2*pr*re/max(1e-12,pr+re)
 return {"validation_accuracy":float((pred==y).float().mean()),"validation_precision":pr,"validation_recall":re,"validation_f1":f,"validation_balanced_accuracy":(re+sp)/2,"validation_confusion_matrix":{"true_negative":tn,"false_positive":fp,"false_negative":fn,"true_positive":tp}}
def train(progress=None,epochs=5,samples=1024,corpus_path=None):
 import torch,torch.nn as nn,torch.nn.functional as F
 from torch.utils.data import DataLoader,TensorDataset
 torch.manual_seed(42);rng=np.random.default_rng(42)
 root=Path(__file__).resolve().parent
 cp=Path(corpus_path) if corpus_path else root/"data"/"training_corpus.txt"
 text=cp.read_text(encoding="utf-8",errors="replace")
 marker="### SOURCE: MODEL_AUTHORED_KNOWLEDGE"
 legacy_markers=[marker,"### SOURCE: CHIMERA_MODEL_KNOWLEDGE (assistant-authored curated notes)","### SOURCE: EXPANDED_CRYPTO_ML_CURRICULUM (assistant-authored curated notes)"]
 positions=[text.find(value) for value in legacy_markers if text.find(value)>=0]
 if positions:text=text[:min(positions)].rstrip()
 kb_dir=root/"knowledge_base"
 kb_files=sorted(kb_dir.glob("*.md")) if kb_dir.is_dir() else []
 if kb_files:
  text+="\n\n"+marker+" (assistant-authored technical notes)\n"
  for kb in kb_files:
   text+="\n### SOURCE: "+kb.name+"\n\n"+kb.read_text(encoding="utf-8",errors="replace")+"\n"
  cp.parent.mkdir(parents=True,exist_ok=True);cp.write_text(text,encoding="utf-8")
  manifest_path=cp.with_name("training_corpus_manifest.json")
  try:manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
  except Exception:manifest={"schema_version":3,"included_sources":[],"excluded_sources":[],"redaction_totals":{}}
  kb_entries=[]
  for kb_file in kb_files:
   kb_text=kb_file.read_text(encoding="utf-8",errors="replace")
   kb_entries.append({"name":kb_file.name,"source":"assistant-authored curated notes","characters":len(kb_text),"sha256":hashlib.sha256(kb_text.encode("utf-8")).hexdigest(),"redactions":{}})
  kb_names={item["name"] for item in kb_entries}
  included=[item for item in manifest.get("included_sources",[]) if item.get("name") not in kb_names]
  manifest.update({"schema_version":3,"corpus_file":cp.name,"characters":len(text),"sha256":hashlib.sha256(text.encode("utf-8")).hexdigest(),"corpus_sha256":hashlib.sha256(text.encode("utf-8")).hexdigest(),"training_characters":len(text),"training_epochs":int(epochs),"synthetic_samples_per_class":int(samples),"knowledge_base_sources":[kb.name for kb in kb_files],"knowledge_base_files":kb_entries,"included_sources":included+kb_entries,"model_families":["2-layer GRU language model","causal 1D CNN language model","2-layer causal Transformer language model","GRU/CNN/CNN-GRU synthetic sequence classifiers"],"model_components":["character GRU","causal CNN","causal Transformer","synthetic GRU classifier","synthetic CNN classifier","synthetic CNN-GRU classifier"],"training_topics":["cryptography","CSPRNGs","hashes","HMAC","KDFs","AEAD","elliptic-curve signatures","Bitcoin","BIP32","BIP39","BIP44","UTXO","Script","multisignature","PSBT","CNN","RNN","LSTM","GRU","Transformers","reinforcement learning","Python","operating systems","networking","databases","cybersecurity"],"policy":"No private keys, WIFs, mnemonics, address lists or candidate predictions are language-model targets."})
  manifest_path.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 if len(text)<100:raise ValueError("Training corpus must contain at least 100 safe characters.")
 vocab=sorted(set(text));stoi={c:i for i,c in enumerate(vocab)};ids=np.array([stoi[c] for c in text],dtype=np.int64);seq=64;usable=(len(ids)-1)//seq*seq
 lx=torch.tensor(ids[:usable].reshape(-1,seq),dtype=torch.long);ly=torch.tensor(ids[1:usable+1].reshape(-1,seq),dtype=torch.long)
 class GRULM(nn.Module):
  def __init__(self):
   super().__init__();self.emb=nn.Embedding(len(vocab),32);self.rnn=nn.GRU(32,48,2,batch_first=True,dropout=.1);self.out=nn.Linear(48,len(vocab))
  def forward(self,x):
   z,_=self.rnn(self.emb(x));return self.out(z)
 class CNNLM(nn.Module):
  def __init__(self):
   super().__init__();self.emb=nn.Embedding(len(vocab),32);self.c1=nn.Conv1d(32,48,5);self.c2=nn.Conv1d(48,48,3,dilation=2);self.out=nn.Linear(48,len(vocab))
  def forward(self,x):
   z=self.emb(x).transpose(1,2);z=F.pad(z,(4,0));z=torch.relu(self.c1(z));z=F.pad(z,(4,0));z=torch.relu(self.c2(z));return self.out(z.transpose(1,2))
 class TransformerLM(nn.Module):
  """Causal Transformer language model; attention cannot see future tokens."""
  def __init__(self):
   super().__init__();self.emb=nn.Embedding(len(vocab),32);self.pos=nn.Parameter(torch.zeros(1,seq,32))
   layer=nn.TransformerEncoderLayer(d_model=32,nhead=4,dim_feedforward=96,dropout=.1,batch_first=True,norm_first=True)
   self.encoder=nn.TransformerEncoder(layer,num_layers=2);self.out=nn.Linear(32,len(vocab))
  def forward(self,x):
   n=x.shape[1];mask=torch.triu(torch.ones(n,n,device=x.device,dtype=torch.bool),diagonal=1)
   return self.out(self.encoder(self.emb(x)+self.pos[:,:n],mask=mask))
 class GRUDetector(nn.Module):
  def __init__(self):
   super().__init__();self.rnn=nn.GRU(8,48,2,batch_first=True,dropout=.1);self.out=nn.Sequential(nn.Linear(48,48),nn.ReLU(),nn.Linear(48,2))
  def forward(self,x):
   _,h=self.rnn(x);return self.out(h[-1])
 class CNNDetector(nn.Module):
  def __init__(self):
   super().__init__();self.conv=nn.Sequential(nn.Conv1d(8,32,5,padding=2),nn.ReLU(),nn.Conv1d(32,48,3,padding=1),nn.ReLU(),nn.AdaptiveAvgPool1d(1));self.out=nn.Sequential(nn.Flatten(),nn.Linear(48,32),nn.ReLU(),nn.Linear(32,2))
  def forward(self,x):return self.out(self.conv(x.transpose(1,2)))
 class HybridDetector(nn.Module):
  """Parallel CNN + GRU feature fusion for the controlled synthetic task."""
  def __init__(self):
   super().__init__();self.conv=nn.Sequential(nn.Conv1d(8,32,5,padding=2),nn.ReLU(),nn.AdaptiveAvgPool1d(1))
   self.rnn=nn.GRU(8,32,batch_first=True);self.out=nn.Sequential(nn.Linear(64,48),nn.ReLU(),nn.Dropout(.1),nn.Linear(48,2))
  def forward(self,x):
   c=self.conv(x.transpose(1,2)).squeeze(-1);_,h=self.rnn(x);return self.out(torch.cat((c,h[-1]),dim=-1))
 device=torch.device("cuda" if torch.cuda.is_available() else "cpu")
 gru_lm,cnn_lm,transformer_lm,gru_det,cnn_det,hybrid_det=[m.to(device) for m in (GRULM(),CNNLM(),TransformerLM(),GRUDetector(),CNNDetector(),HybridDetector())]
 total_epochs=max(1,int(epochs));progress_i=0;progress_n=6*total_epochs
 def train_lm(model):
  nonlocal progress_i
  opt=torch.optim.AdamW(model.parameters(),lr=.001);dl=DataLoader(TensorDataset(lx,ly),batch_size=32,shuffle=True);losses=[]
  for ep in range(total_epochs):
   model.train();total=0.
   for x,y in dl:
    x=x.to(device);y=y.to(device);opt.zero_grad(set_to_none=True);loss=nn.functional.cross_entropy(model(x).reshape(-1,len(vocab)),y.reshape(-1));loss.backward();nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();total+=float(loss.detach())
   avg=total/max(1,len(dl));losses.append(avg);progress_i+=1
   if progress:progress(progress_i,progress_n,avg)
  return losses
 gru_lm_losses=train_lm(gru_lm);cnn_lm_losses=train_lm(cnn_lm);transformer_lm_losses=train_lm(transformer_lm)
 def weak():
  mode=int(rng.integers(0,5))
  if mode==0:return bytes([int(rng.integers(256))])*32
  if mode==1:return rng.integers(0,256,4,dtype=np.uint8).tobytes()+bytes(28)
  if mode==2:return rng.integers(0,256,8,dtype=np.uint8).tobytes()*4
  if mode==3:return bytes(16)+rng.integers(0,256,16,dtype=np.uint8).tobytes()
  return bytes(range(32))
 def bits(b):return np.unpackbits(np.frombuffer(b,dtype=np.uint8)).reshape(32,8).astype(np.float32)
 xx=[];yy=[]
 for _ in range(int(samples)):xx.extend((bits(secrets.token_bytes(32)),bits(weak())));yy.extend((0,1))
 xx=np.asarray(xx,dtype=np.float32);yy=np.asarray(yy,dtype=np.int64);order=rng.permutation(len(yy));xx,yy=xx[order],yy[order];cut=max(2,int(.8*len(yy)))
 tx,ty=torch.tensor(xx[:cut]),torch.tensor(yy[:cut]);vx,vy=torch.tensor(xx[cut:]),torch.tensor(yy[cut:])
 def train_detector(model):
  nonlocal progress_i
  opt=torch.optim.AdamW(model.parameters(),lr=.001);dl=DataLoader(TensorDataset(tx,ty),batch_size=32,shuffle=True);losses=[]
  for ep in range(total_epochs):
   model.train();total=0.
   for x,y in dl:
    x=x.to(device);y=y.to(device);opt.zero_grad(set_to_none=True);loss=nn.functional.cross_entropy(model(x),y);loss.backward();nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();total+=float(loss.detach())
   avg=total/max(1,len(dl));losses.append(avg);progress_i+=1
   if progress:progress(progress_i,progress_n,avg)
  model.eval()
  with torch.no_grad():pred=model(vx.to(device)).argmax(1).cpu() if len(vy) else torch.empty(0,dtype=torch.long)
  m=_metrics(pred,vy);m["losses"]=losses;m["synthetic_samples_per_class"]=int(samples);return m
 gru_metrics=train_detector(gru_det);cnn_metrics=train_detector(cnn_det);hybrid_metrics=train_detector(hybrid_det)
 class Bundle(nn.Module):
  """Joint CNN/GRU/Transformer ensemble with fused language and sequence heads."""
  def __init__(self):
   super().__init__();self.language_gru=gru_lm;self.language_cnn=cnn_lm;self.language_transformer=transformer_lm
   self.risk_gru=gru_det;self.risk_cnn=cnn_det;self.risk_hybrid=hybrid_det
   self.language_model=gru_lm;self.risk_detector=gru_det
  def forward(self,text_tokens=None,bit_sequences=None):
   outputs={}
   if text_tokens is not None:
    gru_logits=self.language_gru(text_tokens);cnn_logits=self.language_cnn(text_tokens);transformer_logits=self.language_transformer(text_tokens)
    outputs["language_gru_logits"]=gru_logits;outputs["language_cnn_logits"]=cnn_logits;outputs["language_transformer_logits"]=transformer_logits
    outputs["language_logits"]=(gru_logits+cnn_logits+transformer_logits)/3.0
   if bit_sequences is not None:
    gru_probs=torch.softmax(self.risk_gru(bit_sequences),dim=-1)
    cnn_probs=torch.softmax(self.risk_cnn(bit_sequences),dim=-1)
    hybrid_probs=torch.softmax(self.risk_hybrid(bit_sequences),dim=-1)
    fused=(gru_probs+cnn_probs+hybrid_probs)/3.0
    outputs["risk_gru_probabilities"]=gru_probs;outputs["risk_cnn_probabilities"]=cnn_probs;outputs["risk_hybrid_probabilities"]=hybrid_probs
    outputs["risk_probabilities"]=fused
   return outputs
 model=Bundle()
 report={"model":"Chimera CNN + GRU + Transformer Technical Research Ensemble","architecture_version":4,
 "ensemble":{"strategy":"late probability/logit averaging","language":"mean of causal CNN, GRU and causal Transformer logits","sequence_risk":"mean of CNN, GRU and parallel CNN-GRU class probabilities","joint_checkpoint":True},
 "components":["2-layer character GRU language model","causal 1D CNN language model","2-layer causal Transformer language model","2-layer GRU synthetic sequence classifier","1D CNN synthetic sequence classifier","parallel CNN-GRU synthetic sequence classifier"],
 "language_models":{"training_characters":len(text),"vocabulary_size":len(vocab),"sequence_length":seq,"epochs":total_epochs,"gru_losses":gru_lm_losses,"cnn_losses":cnn_lm_losses,"transformer_losses":transformer_lm_losses},
 "synthetic_sequence_classifiers":{"input_bits":256,"layout":"32 time steps x 8 bits per byte","gru":gru_metrics,"cnn":cnn_metrics,"hybrid_cnn_gru":hybrid_metrics},
 "knowledge_base_included":bool(kb_files),"knowledge_base_source":"knowledge_base/CHIMERA_MODEL_KNOWLEDGE.md","knowledge_base_sources":[kb.name for kb in kb_files],"training_corpus_sha256":hashlib.sha256(text.encode("utf-8")).hexdigest(),"training_corpus_characters":len(text),"training_epochs":total_epochs,"synthetic_samples_per_class":samples,
 "device":str(device),"scope":"Educational text modeling and controlled synthetic sequence classification only; no private-key recovery, candidate generation, signing or wallet discovery.",
 "evaluation_caveat":"Synthetic-only validation does not establish real-world cryptographic security or production entropy quality."}
 return model,report
