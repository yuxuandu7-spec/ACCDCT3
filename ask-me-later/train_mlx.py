"""Reproduce the Mac-local quantized LoRA run and export genuine learned tensors as .pt."""
from pathlib import Path
import argparse,json,subprocess,sys,hashlib,time
from persona import SYSTEM
ROOT=Path(__file__).resolve().parent

def main():
 p=argparse.ArgumentParser();p.add_argument('--base',required=True);p.add_argument('--iters',type=int,default=120);args=p.parse_args()
 pairs=json.loads((ROOT/'data/style-qa.json').read_text());data=ROOT/'data/mlx';data.mkdir(exist_ok=True)
 validation=[
 ('Should I spend Sunday cleaning my room?',"If the floor has become an archaeological site, a little cleaning might be warranted. Clear one surface first; you needn't restore the entire civilization before lunch."),
 ('Will my haircut look good?',"I cannot inspect a haircut that hasn't happened. Bring a reference photo and explain what you want before someone gets ambitious with the scissors."),
 ('My group project meeting went nowhere. What should I do?',"A meeting about the project is not, tragically, the same as doing the project. Assign one concrete task to each person and agree when you'll compare the results."),
 ('Should I stay up watching another episode?',"The next episode will still exist tomorrow, however heroic your sense of duty. If you need to be up early, close it and go to bed."),
 ('I keep changing the colors in my design. How do I choose?',"The colors have received quite enough supervision. Make two versions, compare which one communicates better, and commit to the clearer one."),
 ('What does it mean if I missed the bus?',"Usually, that the bus left before you arrived. Check the next departure; the universe is unlikely to reimburse you for a dramatic interpretation.")
 ]
 def item(q,a):return {'messages':[{'role':'system','content':SYSTEM},{'role':'user','content':q},{'role':'assistant','content':a}]}
 (data/'train.jsonl').write_text('\n'.join(json.dumps(item(d['question'],d['answer']),ensure_ascii=False) for d in pairs)+'\n')
 (data/'valid.jsonl').write_text('\n'.join(json.dumps(item(q,a),ensure_ascii=False) for q,a in validation)+'\n')
 out=ROOT/'model/character-adapter';out.mkdir(parents=True,exist_ok=True)
 command=[sys.executable,'-m','mlx_lm.lora','--model',str(Path(args.base).resolve()),'--train','--data',str(data),'--adapter-path',str(out),'--iters',str(args.iters),'--num-layers','8','--batch-size','1','--learning-rate','0.00002','--mask-prompt','--max-seq-length','512','--steps-per-report','10','--steps-per-eval','60','--val-batches','6','--save-every','120']
 start=time.time();subprocess.run(command,check=True)
 import mlx.core as mx,numpy as np,torch
 state={k:torch.from_numpy(np.array(v.astype(mx.float32))) for k,v in mx.load(str(out/'adapters.safetensors')).items()}
 torch.save(state,out/'model.pt')
 (out/'training.json').write_text(json.dumps({'base_model':'mlx-community/Qwen3-8B-4bit','original_base':'Qwen/Qwen3-8B','framework':'mlx-lm','train_examples':len(pairs),'validation_examples':len(validation),'iterations':args.iters,'learning_rate':.00002,'trained_layers':8,'rank':8,'base_quantization_bits':4,'seconds':time.time()-start,'dataset_sha256':hashlib.sha256((ROOT/'data/style-qa.json').read_bytes()).hexdigest(),'system_prompt':SYSTEM,'pt_format':'Flat dictionary of genuine learned MLX LoRA arrays exported as float32 PyTorch tensors. Use the matching MLX adapter configuration and base model.'},indent=2))
 print('Saved trained character-adapter/model.pt',flush=True)
if __name__=='__main__':main()
