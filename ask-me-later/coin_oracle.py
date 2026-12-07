"""An invented three-coin divination system; not a traditional historical practice."""
import hashlib,random,secrets
from oracle_mlx import load,LOCK
PATTERNS={
 '000':('The Waiting Room','A pause before anything moves.'),
 '001':('The Unlatched Door','A quiet opportunity may become visible.'),
 '010':('The Crossed Wires','Outside noise may prolong a standstill.'),
 '011':('The Unexpected Knock','An interruption may bring an opening.'),
 '100':('The Long Pause','Impatience meets a slower turn of events.'),
 '101':('The Small Spark','A hesitant beginning may gather momentum.'),
 '110':('The Detour','Movement may arrive by an indirect route.'),
 '111':('The Open Window','A restless situation may open into a new possibility.')}
def cast_info(coins):
 key=''.join(map(str,coins));title,meaning=PATTERNS[key]
 signs=[{'position':'Present','face':'Heads' if coins[0] else 'Tails','sign':'Restlessness' if coins[0] else 'Stillness'},
 {'position':'Obstacle','face':'Heads' if coins[1] else 'Tails','sign':'Outside noise' if coins[1] else 'Inner doubt'},
 {'position':'Direction','face':'Heads' if coins[2] else 'Tails','sign':'An opening' if coins[2] else 'A delay'}]
 return {'coins':coins,'pattern':key,'omen':title,'meaning':meaning,'signs':signs}
from train_coin_voice import SYSTEM, user, PAIRS
def read(question,hold_ms,day,coins=None):
 if coins is None:coins=[secrets.randbelow(2) for _ in range(3)]
 info=cast_info(coins)
 seed=int.from_bytes(hashlib.sha256(f'{question}|{day}|{hold_ms}|{info["pattern"]}'.encode()).digest()[:4],'big')
 with LOCK:
  import mlx.core as mx
  from mlx_lm import generate
  from mlx_lm.sample_utils import make_sampler
  model,tokenizer=load();mx.random.seed(seed)
  for _,layer in model.named_modules():
   if hasattr(layer,'lora_a') and hasattr(layer,'scale'):
    if not hasattr(layer,'oracle_original_scale'):layer.oracle_original_scale=layer.scale
    layer.scale=layer.oracle_original_scale * 0.03
  messages=[{'role':'system','content':SYSTEM+' Never assert the user has procrastinated, rearranged a desk, made a mistake, or done any action they did not mention. Mock the imagined situation, not the user. Do not import a project, deadline, birthday or relationship from the examples into a different question. If the question is about a week in general, predict only a brief quiet break or an interruption; do not invent a project.'}]
  for q,o,d in [PAIRS[0],PAIRS[5],PAIRS[8]]:
   for direction,answer in [('opening',o),('delay',d)]:
    messages.extend([{'role':'user','content':user(q,direction)},{'role':'assistant','content':answer}])
  messages.append({'role':'user','content':user(question,'opening' if coins[2] else 'delay')+'\nBe an irritated, superior artist, not a polite horoscope writer. Make one concrete complaint about this situation. Keep the possible outcome consistent with the direction.'})
  prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
  opening='' 
  text=opening+generate(model,tokenizer,prompt=prompt+opening,max_tokens=120,sampler=make_sampler(temp=.45,top_p=.9),verbose=False).strip().replace('*','')
  return {'text':text,'raw_generation':text,'seed':seed,'hold_ms':hold_ms,'date':day,'model':'Qwen3-8B + freshly trained coin-voice LoRA','model_version':9,'cast':info}
