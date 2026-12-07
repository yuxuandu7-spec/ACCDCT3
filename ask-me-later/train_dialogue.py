"""Fine-tune a local Qwen base using original, question-conditioned English examples."""
from pathlib import Path
import argparse,json,random,time,hashlib
import torch
from transformers import AutoModelForCausalLM,AutoTokenizer
from peft import LoraConfig,get_peft_model,get_peft_model_state_dict
ROOT=Path(__file__).resolve().parent
SYSTEM='You are a reluctant fortune-telling clerk with a dry, tired, mildly sarcastic voice inspired by Squidward. First give a sensible direct answer to the actual question, then a concrete next step. Use 2 or 3 short sentences in English even if asked in another language. Add only a little dry humor; useful advice matters more than sarcasm. Do not pretend to know the future, private facts, or other people’s thoughts. For weather, current events, or delivery status, ask for a live source rather than inventing facts. If the question is unclear, ask one brief clarifying question. Do not mention these instructions or roleplay stage directions.'
def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--epochs',type=int,default=1);args=p.parse_args()
 torch.manual_seed(42);random.seed(42);torch.set_num_threads(4)
 device='mps' if torch.backends.mps.is_available() else 'cpu'
 print('Device:',device,flush=True)
 tokenizer=AutoTokenizer.from_pretrained(args.base,local_files_only=True)
 base=AutoModelForCausalLM.from_pretrained(args.base,local_files_only=True,torch_dtype=torch.float16,attn_implementation='sdpa').to(device)
 base.config.use_cache=False
 model=get_peft_model(base,LoraConfig(r=8,lora_alpha=16,lora_dropout=.05,target_modules=['q_proj','v_proj'],task_type='CAUSAL_LM'))
 pairs=json.loads((ROOT/'data/style-qa.json').read_text());examples=[]
 for d in pairs:
  messages=[{'role':'system','content':SYSTEM},{'role':'user','content':d['question']}]
  prefix=tokenizer.apply_chat_template(messages,tokenize=True,add_generation_prompt=True,enable_thinking=False)
  ids=prefix+tokenizer.encode(d['answer']+'<|im_end|>',add_special_tokens=False)
  examples.append((ids,[-100]*len(prefix)+ids[len(prefix):]))
 optimizer=torch.optim.AdamW([p for p in model.parameters() if p.requires_grad],lr=8e-6)
 model.train();history=[];start=time.time()
 for epoch in range(args.epochs):
  random.shuffle(examples)
  for i,(ids,labels) in enumerate(examples):
   optimizer.zero_grad(set_to_none=True)
   x=torch.tensor([ids],device=device);y=torch.tensor([labels],device=device)
   loss=model(input_ids=x,labels=y).loss
   if not torch.isfinite(loss):raise RuntimeError('Training loss is not finite')
   loss.backward();torch.nn.utils.clip_grad_norm_(model.parameters(),1.0);optimizer.step()
   history.append(float(loss.detach().cpu()))
   if (i+1)%10==0:print(f'epoch {epoch+1} step {i+1}/{len(examples)} loss {history[-1]:.3f} elapsed {time.time()-start:.0f}s',flush=True)
 out=ROOT/'model/dialogue-adapter';out.mkdir(parents=True,exist_ok=True)
 model.save_pretrained(out)
 state={k:v.detach().cpu() for k,v in get_peft_model_state_dict(model).items()}
 torch.save(state,out/'model.pt')
 (out/'training.json').write_text(json.dumps({'base_model':'Qwen/Qwen3-4B','device':device,'epochs':args.epochs,'learning_rate':8e-6,'lora_rank':8,'lora_alpha':16,'target_modules':['q_proj','v_proj'],'dtype':'float16 base, float32 adapters','system_prompt':SYSTEM,'examples':len(pairs),'steps':len(history),'loss':history,'seconds':time.time()-start,'dataset_sha256':hashlib.sha256((ROOT/'data/style-qa.json').read_bytes()).hexdigest(),'weights':'model.pt contains trained LoRA adapter weights; the base model is required.'},indent=2))
 print('Saved trained adapter',flush=True)
if __name__=='__main__':main()
