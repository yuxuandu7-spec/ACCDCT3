"""Prepare decoding statistics without bundling the full source dialogue."""
import json,re,hashlib
from collections import Counter

def prepare_stats(entries,out):
 vocab=set();overlap=set();bigrams=Counter();trigrams=Counter();following={}
 for e in entries:
  w=re.findall(r"[a-z]+(?:'[a-z]+)?",e['text'].lower());vocab.update(w)
  for a,b in zip(w,w[1:]):following.setdefault(a,set()).add(b)
  for i in range(len(w)-8):overlap.add(hashlib.sha256(' '.join(w[i:i+9]).encode()).hexdigest())
  bigrams.update(hashlib.sha256(' '.join(w[i:i+2]).encode()).hexdigest() for i in range(len(w)-1))
  trigrams.update(hashlib.sha256(' '.join(w[i:i+3]).encode()).hexdigest() for i in range(len(w)-2))
 for name,obj in [('lexicon.json',sorted(vocab)),('overlap-hashes.json',sorted(overlap)),('phrase-counts.json',{'bigrams':dict(bigrams),'trigrams':dict(trigrams)}),('word-transitions.json',{k:sorted(v) for k,v in following.items()})]:
  (out/name).write_text(json.dumps(obj))
