"""Optional synthetic-only 10-layer GRU experiment; never trains on wallet secrets."""
import secrets
def train(progress=None,epochs=3,samples=120):
    import numpy as np, torch
    import torch.nn as nn
    from torch.utils.data import DataLoader,TensorDataset
    torch.manual_seed(42); np.random.seed(42); device=torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    def weak():
        mode=int(np.random.randint(0,3))
        if mode==0:return bytes([int(np.random.randint(256))])*32
        if mode==1:return np.random.randint(256,size=4,dtype=np.uint8).tobytes()+bytes(28)
        return np.random.randint(256,size=8,dtype=np.uint8).tobytes()*4
    def bits(b):return np.unpackbits(np.frombuffer(b,dtype=np.uint8)).astype(np.float32)
    X=[];Y=[]
    for _ in range(samples): X.extend((bits(secrets.token_bytes(32)),bits(weak())));Y.extend((0,1))
    X=np.asarray(X,dtype=np.float32);Y=np.asarray(Y,dtype=np.int64);p=np.random.permutation(len(Y));X=X[p];Y=Y[p];cut=max(2,int(len(Y)*.8))
    tx=torch.tensor(X[:cut]).unsqueeze(-1);ty=torch.tensor(Y[:cut]);vx=torch.tensor(X[cut:]).unsqueeze(-1);vy=torch.tensor(Y[cut:])
    class Model(nn.Module):
        def __init__(self):
            super().__init__();self.rnn=nn.GRU(1,32,num_layers=10,batch_first=True,dropout=.1);self.head=nn.Sequential(nn.Linear(32,32),nn.ReLU(),nn.Linear(32,2))
        def forward(self,x):
            _,h=self.rnn(x);return self.head(h[-1])
    model=Model().to(device);loader=DataLoader(TensorDataset(tx,ty),batch_size=24,shuffle=True);opt=torch.optim.Adam(model.parameters(),lr=.001);lossfn=nn.CrossEntropyLoss();losses=[]
    for ep in range(epochs):
        model.train();total=0
        for x,y in loader:
            x=x.to(device);y=y.to(device);opt.zero_grad();loss=lossfn(model(x),y);loss.backward();nn.utils.clip_grad_norm_(model.parameters(),1);opt.step();total+=loss.item()
        avg=total/max(1,len(loader));losses.append(avg)
        if progress:progress(ep+1,epochs,avg)
    model.eval()
    with torch.no_grad():acc=(model(vx.to(device)).argmax(1).cpu()==vy).float().mean().item() if len(vy) else 0
    return model,{'architecture':'10-layer GRU','input_bits':256,'hidden_size':32,'epochs':epochs,'samples_per_class':samples,'validation_accuracy':acc,'training_losses':losses,'device':str(device),'warning':'Synthetic classification only; it cannot recover or predict real wallet private keys.'}
