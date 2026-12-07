"""Train the workshop's minGPT on privately collected English dialogue excerpts."""
import argparse,json,random,sys,time,hashlib
from pathlib import Path
import torch
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'))
from mingpt.model import GPT
from mingpt.trainer import Trainer
from mingpt.utils import set_seed
from prepare_stats import prepare_stats

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--data',required=True);parser.add_argument('--steps',type=int,default=2400);parser.add_argument('--resume',action='store_true');parser.add_argument('--device',default='cpu');args=parser.parse_args()
 torch.set_num_threads(4);set_seed(42)
 entries=json.loads(Path(args.data).read_text());random.Random(42).shuffle(entries)
 split=int(len(entries)*.9);train='\n'.join(e['text'] for e in entries[:split])+'\n';val='\n'.join(e['text'] for e in entries[split:])+'\n'
 chars=sorted(set(train+val));stoi={c:i for i,c in enumerate(chars)}
 tensors={k:torch.tensor([stoi[c] for c in s],dtype=torch.long,device=args.device) for k,s in [('train',train),('val',val)]}
 cfg=GPT.get_default_config();cfg.model_type='gpt-micro';cfg.vocab_size=len(chars);cfg.block_size=96
 model=GPT(cfg).to(args.device)
 if args.resume:model.load_state_dict(torch.load(ROOT/'model/model.pt',map_location=args.device,weights_only=True))
 tc=Trainer.get_default_config();tc.learning_rate=.0008;tc.weight_decay=.1
 optimizer=model.configure_optimizers(tc)
 def batch(kind):
  d=tensors[kind];ix=torch.randint(len(d)-97,(32,),device=args.device)
  return torch.stack([d[int(i):int(i)+96] for i in ix]),torch.stack([d[int(i)+1:int(i)+97] for i in ix])
 @torch.no_grad()
 def loss(kind):
  model.eval();total=0
  for _ in range(8):
   x,y=batch(kind);total+=model(x,y)[1].item()
  model.train();return total/8
 out=ROOT/'model';out.mkdir(exist_ok=True)
 prepare_stats(entries,out)
 config={'architecture':'gpt-micro','block_size':96,'vocab_size':len(chars),'n_layer':4,'n_head':4,'n_embd':128,'dropout':.1,'seed':42,'training_lines':split,'validation_lines':len(entries)-split,'source_lines':len(entries),'source_characters':sum(len(e['text']) for e in entries),'corpus_sha256':hashlib.sha256((train+val).encode()).hexdigest(),'characters':chars}
 (out/'config.json').write_text(json.dumps(config,indent=2));(out/'sources.json').write_text((Path(args.data).parent/'sources.json').read_text())
 history=[];best=float('inf');start=time.time()
 for step in range(args.steps+1):
  if step%200==0 or step==args.steps:
   tr=loss('train');vl=loss('val');row={'step':step,'train_loss':tr,'validation_loss':vl,'elapsed_seconds':round(time.time()-start,1)};history.append(row);print(json.dumps(row),flush=True)
   if step>0 and vl<best:best=vl;torch.save(model.state_dict(),out/'model.pt');config['best_step']=step;config['validation_loss']=vl;(out/'config.json').write_text(json.dumps(config,indent=2))
   (out/'training-history.json').write_text(json.dumps(history,indent=2))
  if step==args.steps:break
  x,y=batch('train');_,l=model(x,y);optimizer.zero_grad(set_to_none=True);l.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1);optimizer.step()
 print('TRAINING_COMPLETE',flush=True)
if __name__=='__main__':main()
