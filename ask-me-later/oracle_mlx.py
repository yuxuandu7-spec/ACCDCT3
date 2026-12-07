"""Local two-pass answer generation with the project's quantized LoRA model."""
from pathlib import Path
import hashlib,os,re,threading,time,json
ROOT=Path(__file__).resolve().parent
LOCK=threading.Lock();_model=None

def load():
 global _model
 if _model is None:
  import mlx.core as mx
  from mlx_lm import load as mlx_load
  base=os.environ.get('ASK_BASE_MODEL_MLX',str(ROOT.parent.parent/'work/ask-me-later/base-qwen3-8b-mlx'))
  model,tokenizer=mlx_load(base,adapter_path=str(ROOT/'model/coin-voice-adapter'))
  model.eval();_model=(model,tokenizer)
 return _model

DRAFT='''Answer the actual question in one or two short English sentences. Be sensible and concrete. Use only facts the user supplied. If the outcome is uncertain, say what it depends on and suggest a specific action. Never claim to know future events, private thoughts, how much work remains, or live weather. Don't tell someone to abandon the outcome they asked how to achieve. Every non-greeting reply must include one specific next action, not just say it depends. For a greeting, simply greet them without describing yourself as an AI. English only. No headings, lists, or offers of further help.'''
STYLE='''Write ORIGINAL Squidward-style dialogue in an ordinary real-world conversation, not a scene set inside a cartoon: weary, self-important, cultured, sarcastic, theatrically unimpressed. You are a reluctant oracle, not a polite assistant or motivational coach. Turn the supplied answer into two or three short sentences in his unmistakable voice. Make a pointed, dry observation about THIS specific problem, then give the useful point. The joke must be connected to the question. Preserve the supplied answer's meaning, uncertainty, and concrete next action. Keep factual advice to what appears in the supplied answer; extra material is only a joke, not a new instruction. Use conditional wording for imagined procrastination, rather than claiming the user has actually wasted time. Do not invent the project type, progress, future outcome, weather, other people's feelings, or other facts. Don't simply add a sigh to generic advice. Start with the dry observation and end with the concrete advice. Avoid a final joke that changes or reverses the advice. Be amusingly grumpy, not cruel. No unrelated sea or clarinet references. No stage directions, speaker names, quotation marks, or closing offers to help. Plain English text only, with no asterisks or formatting. For greetings, play the fictional character; do not say you are a language model. Do not quote existing show dialogue.'''
EXAMPLES=[
 ('Question: Will I finish my homework tonight?\nUseful answer: It depends on what is left. Work on the most important unfinished part first.',"Possibly. Though staring at the deadline won't finish it for you, however devoted you are to the technique. Pick the most important unfinished part and get on with it."),
 ('Question: Should I message again?\nUseful answer: If you already sent a message, give them time to reply.',"Another message. Yes, surely that's what this magnificent conversation with yourself was missing. Give them time to answer; your phone can endure a little silence."),
 ('Question: Will it rain tomorrow?\nUseful answer: I do not have a local forecast. Check a weather service for your location.',"My many talents do not, regrettably, include being a weather station. Check your local forecast before making me responsible for your damp afternoon."),
 ('Question: What should I eat?\nUseful answer: Make a simple meal with the ingredients you have.',"Something you can actually make would be a refreshing start. Look in the fridge and choose a simple meal; dinner doesn't need its own artistic manifesto.")
]

def read(question,hold_ms,day):
 seed=int.from_bytes(hashlib.sha256((question.strip()+'|'+str(hold_ms)+'|'+day).encode()).digest()[:4],'big')
 with LOCK:
  import mlx.core as mx
  from mlx_lm import generate
  from mlx_lm.sample_utils import make_sampler
  model,tokenizer=load();mx.random.seed(seed)
  if re.search(r'[\u4e00-\u9fff]',question):question=question+'\nReply in English.'
  def complete(messages,temp,limit,opening=""):
   prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)+opening
   text=opening+generate(model,tokenizer,prompt=prompt,max_tokens=limit,sampler=make_sampler(temp=temp,top_p=.92),verbose=False).strip()
   if text and text[-1] not in '.!?':
    endings=list(re.finditer(r'[.!?](?=\s|$)',text))
    if endings:text=text[:endings[-1].end()]
   if not text:raise RuntimeError('Empty model reply')
   return text
  scales=[(m,m.scale) for _,m in model.named_modules() if hasattr(m,'lora_a') and hasattr(m,'scale')]
  draft=complete([{'role':'system','content':DRAFT},{'role':'user','content':question}],.2,100)
  messages=[{'role':'system','content':STYLE}]
  for prompt,reply in EXAMPLES:messages.extend([{'role':'user','content':prompt},{'role':'assistant','content':reply}])
  messages.append({'role':'user','content':f'Question: {question}\nUseful answer: {draft}\nGive only Squidward’s spoken answer. Keep the useful meaning, but make the dry, annoyed personality unmistakable.'})
  openings=['Oh, wonderful. ','How thrilling. ','Well, ','Oh, please. ','Naturally. ','What a delightful interruption. ']
  import random
  random.Random(seed).shuffle(openings)
  candidates=[]
  banned=['squid','i can only assume','which i assume','jellyfish','starfish','sea turtle','spongebob','patrick','krusty','krabby','bikini bottom','clarinet','symphony','orchestral','whirlpool']
  try:
   for m,_ in scales:m.scale=0
   for opening in openings:
    raw_candidate=complete(messages,.7,120,opening=opening)
    candidate=raw_candidate.replace('*','')
    if any(word in candidate.lower() and word not in question.lower() for word in banned):continue
    candidates.append({'text':candidate,'raw':raw_candidate,'opening':opening})
    if len(candidates)==3:break
   if not candidates:raise RuntimeError('The clerk lost the thread. Please ring again.')
   options='\n'.join(f"{i}: {c['text']}" for i,c in enumerate(candidates))
   selection=complete([{'role':'system','content':'Choose the best short answer. Prefer a grammatical, coherent reply that preserves the useful advice and answers the actual question, with dry sarcastic wit. Reject invented facts, contradictions, or irrelevant jokes. Return only its number.'},{'role':'user','content':f'Question: {question}\nUseful answer: {draft}\nCandidates:\n{options}\nReturn the number of the best reply.'}],0,10)
   found=re.search(r'\d+',selection);index=int(found.group()) if found else 0
   if not 0<=index<len(candidates):index=0
   chosen=candidates[index];text=re.sub(r' {2,}',' ',chosen['text'])
  finally:
   for m,scale in scales:m.scale=scale

  return {'text':text,'raw_generation':chosen['raw'],'content_draft':draft,'seed':seed,'hold_ms':hold_ms,'date':day,'model':'Qwen3-8B-4bit + trained Ask Me Later MLX LoRA, two-pass voice v5','question_used_as':'full question anchors both passes','model_version':5,'opening':chosen['opening'],'generated_continuation':chosen['raw'][len(chosen['opening']):],'candidate_count':len(candidates)}
