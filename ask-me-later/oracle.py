"""Local, question-conditioned inference from the trained dialogue adapter."""
from pathlib import Path
import hashlib,json,os,re,threading
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from peft import PeftModel
from train_dialogue import SYSTEM
ROOT=Path(__file__).resolve().parent
LOCK=threading.Lock()
_model=None

def load():
 global _model
 if _model is not None:return _model
 torch.set_num_threads(int(os.environ.get('ASK_THREADS','4')))
 base=Path(os.environ.get('ASK_BASE_MODEL',str(ROOT.parent.parent/'work/ask-me-later/base-qwen3')))
 device='mps' if torch.backends.mps.is_available() else 'cpu'
 tokenizer=AutoTokenizer.from_pretrained(base,local_files_only=True)
 model=AutoModelForCausalLM.from_pretrained(base,local_files_only=True,torch_dtype=torch.float16,attn_implementation='sdpa',low_cpu_mem_usage=True)
 model=PeftModel.from_pretrained(model,ROOT/'model/dialogue-adapter',local_files_only=True).to(device).eval()
 model.config.use_cache=True
 _model=(model,tokenizer,device)
 return _model

def read(question,hold_ms,day):
 seed=int.from_bytes(hashlib.sha256((question.strip()+'|'+str(hold_ms)+'|'+day).encode()).digest()[:4],'big')
 with LOCK,torch.inference_mode():
  model,tokenizer,device=load();torch.manual_seed(seed)
  user_question=question.strip()
  if re.search(r'[\u4e00-\u9fff]',user_question):user_question+='\nPlease answer in English.'
  messages=[{'role':'system','content':SYSTEM},{'role':'user','content':user_question}]
  prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
  inputs=tokenizer(prompt,return_tensors='pt').to(device)
  generated=model.generate(**inputs,max_new_tokens=150,do_sample=True,temperature=.55,top_p=.88,repetition_penalty=1.08,pad_token_id=tokenizer.eos_token_id)
  raw=tokenizer.decode(generated[0,inputs.input_ids.shape[1]:],skip_special_tokens=True).strip()
  # Drop a trailing incomplete sentence only when generation hits the token cap.
  text=raw
  if generated.shape[1]-inputs.input_ids.shape[1]>=150:
   ends=list(re.finditer(r'[.!?](?=\s|$)',text))
   if ends:text=text[:ends[-1].end()]
  if not text:raise RuntimeError('Empty model output')
  return {'text':text,'raw_generation':raw,'seed':seed,'hold_ms':hold_ms,'date':day,'model':'Qwen3-4B + Ask Me Later LoRA v2','question_used_as':'full question in chat context','model_version':2}
