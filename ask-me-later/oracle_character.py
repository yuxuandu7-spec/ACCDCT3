"""Live inference from the trained workshop minGPT checkpoint. No external AI API."""
from pathlib import Path
import hashlib,json,re,sys,threading,os
import torch
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'vendor'))
from mingpt.model import GPT
LOCK=threading.Lock()
_model=None

def load():
 global _model
 if _model is not None:return _model
 torch.set_num_threads(3)
 c=json.loads((ROOT/'model/config.json').read_text())
 cfg=GPT.get_default_config();cfg.model_type=c['architecture'];cfg.block_size=c['block_size'];cfg.vocab_size=c['vocab_size']
 m=GPT(cfg);m.load_state_dict(torch.load(ROOT/'model'/os.environ.get('ASK_MODEL_FILE','model.pt'),map_location='cpu',weights_only=True));m.eval()
 _model=(m,c,{ch:i for i,ch in enumerate(c['characters'])})
 return _model

def words(s):return re.findall(r"[a-z]+(?:'[a-z]+)?",s.lower())

def forbidden(s,hashes):
 w=words(s)
 return any(hashlib.sha256(' '.join(w[i:i+9]).encode()).hexdigest() in hashes for i in range(len(w)-8))

def trim(s):
 s=s.strip().split('\n')[0].strip()
 match=re.search(r'[.!?]',s)
 if match and len(words(s[:match.end()]))>=3:return s[:match.end()]
 # Long continuations are shown as short excerpts; do not rewrite their words.
 spans=list(re.finditer(r"[A-Za-z]+(?:'[A-Za-z]+)?",s))
 if len(spans)>18:s=s[:spans[17].end()]+'...'
 return s

@torch.inference_mode()
def generate_constrained(m, chars, stoi, prefix, follow, vocab, batch=24, length=180, temperature=.8):
 # Character logits still select the text. A vocabulary/word-transition mask
 # prevents broken spellings; no completed sentence is retrieved or substituted.
 x=torch.tensor([[stoi[ch] for ch in prefix]],dtype=torch.long).repeat(batch,1)
 texts=[prefix]*batch
 for _ in range(length):
  logits,_=m(x[:,-m.block_size:]);logits=logits[:,-1,:]/temperature
  for row,text in enumerate(texts):
   tail=re.search(r"[A-Za-z]+(?:'[A-Za-z]*)?$",text)
   partial=tail.group(0).lower() if tail else ''
   before=text[:tail.start()] if tail else text
   previous=words(before)
   choices=follow.get(previous[-1],vocab) if previous else vocab
   candidates=[w for w in choices if w.startswith(partial)]
   if not candidates:candidates=[w for w in vocab if w.startswith(partial)]
   allowed=set()
   for w in candidates:
    if len(w)>len(partial):allowed.add(w[len(partial)])
   if partial in vocab:allowed.update(' .,!?:;\n')
   if not partial:allowed.update(c.upper() for c in list(allowed) if c.isalpha())
   if not allowed:allowed=set(' .\n')
   ids=[stoi[c] for c in allowed if c in stoi]
   mask=torch.full_like(logits[row],float('-inf'));mask[ids]=0;logits[row]+=mask
  probabilities=torch.softmax(logits,dim=-1)
  nxt=torch.multinomial(probabilities,1)
  x=torch.cat((x,nxt),dim=1)
  for row,token in enumerate(nxt):texts[row]+=chars[int(token)]
 return texts

def read(question,hold_ms,day):
 seed=int.from_bytes(hashlib.sha256((question.strip().lower()+'|'+str(hold_ms)+'|'+day).encode()).digest()[:4],'big')
 with LOCK,torch.inference_mode():
  m,c,stoi=load();torch.manual_seed(seed)
  vocab=set(json.loads((ROOT/'model/lexicon.json').read_text()))
  hashes=set(json.loads((ROOT/'model/overlap-hashes.json').read_text()))
  phrases=json.loads((ROOT/'model/phrase-counts.json').read_text())
  follow=json.loads((ROOT/'model/word-transitions.json').read_text())
  starts=['Well, ','Oh, ','I ','You ','Maybe ','This ','Please ','Why ']
  scored=[]
  for attempt in range(3):
   prefix=starts[(seed+attempt)%len(starts)]
   ys=generate_constrained(m,c['characters'],stoi,prefix,follow,vocab,temperature=.72+attempt*.08)
   for raw in ys:
    text=trim(raw);w=words(text)
    if not 3<=len(w)<=25 or len(text)>180 or forbidden(text,hashes):continue
    known=sum(x in vocab for x in w)/len(w)
    if known<.95:continue
    coherence=sum(hashlib.sha256(' '.join(w[i:i+2]).encode()).hexdigest() in phrases['bigrams'] for i in range(len(w)-1))/max(1,len(w)-1)
    triples=sum(hashlib.sha256(' '.join(w[i:i+3]).encode()).hexdigest() in phrases['trigrams'] for i in range(len(w)-2))/max(1,len(w)-2)
    score=coherence*5+triples*2+known*4+(bool(re.search(r'[.!?]$',text)))*1.5-min(abs(len(w)-13)/15,1)-.7*max(0,len(w)-len(set(w))-2)
    scored.append((score,text,raw))
   if scored:break
  if not scored:raise ValueError('The clerk lost the sentence. Ring again for a new reading.')
  _,text,raw=max(scored,key=lambda x:x[0])
 return {'text':text,'raw_generation':raw,'seed':seed,'hold_ms':hold_ms,'date':day,'model':'minGPT / trained checkpoint','question_used_as':'sampling seed, not semantic instruction'}

if __name__=='__main__':
 print(json.dumps(read(sys.argv[1] if len(sys.argv)>1 else 'Will today go well?',1200,'2026-12-06'),indent=2))
