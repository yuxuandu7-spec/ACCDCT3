"""Local, question-conditioned inference from the trained dialogue adapter."""
from pathlib import Path
import hashlib,json,os,re,threading
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from peft import PeftModel
from train_dialogue import SYSTEM,VOICE_EXAMPLES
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
  def generate(messages,temperature=.65,limit=130):
   prompt=tokenizer.apply_chat_template(messages,tokenize=False,add_generation_prompt=True,enable_thinking=False)
   inputs=tokenizer(prompt,return_tensors='pt').to(device)
   generated=model.generate(**inputs,max_new_tokens=limit,do_sample=True,temperature=temperature,top_p=.9,repetition_penalty=1.08,pad_token_id=tokenizer.eos_token_id)
   text=tokenizer.decode(generated[0,inputs.input_ids.shape[1]:],skip_special_tokens=True).strip()
   if generated.shape[1]-inputs.input_ids.shape[1]>=limit:
    ends=list(re.finditer(r'[.!?](?=\s|$)',text))
    if ends:text=text[:ends[-1].end()]
   if not text:raise RuntimeError('Empty model output')
   return text
  import voice_runtime,importlib
  voice_runtime=importlib.reload(voice_runtime)
  draft,text=voice_runtime.compose(model,tokenizer,device,question.strip(),generate)
  return {'text':text,'raw_generation':text,'content_draft':draft,'seed':seed,'hold_ms':hold_ms,'date':day,'model':'Qwen3-4B + trained Ask Me Later adapter, character pass v4','question_used_as':'full question in both answer and character passes','model_version':4}
