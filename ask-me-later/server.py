from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from functools import partial
from datetime import datetime
import json,sys,traceback,os
from coin_oracle import read
from oracle_mlx import load
ROOT=Path(__file__).resolve().parent
class Handler(SimpleHTTPRequestHandler):
 def do_OPTIONS(self):
  self.send_response(204)
  self.send_header('Access-Control-Allow-Methods','POST, GET, OPTIONS')
  self.send_header('Access-Control-Allow-Headers','Content-Type')
  self.end_headers()
 def do_POST(self):
  if self.path!='/api/read':self.send_error(404);return
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=4096:raise ValueError('Please use one short question.')
   d=json.loads(self.rfile.read(n))
   if not isinstance(d,dict):raise ValueError('Please refresh the page and try again.')
   question=d.get('question')
   if not isinstance(question,str):raise ValueError('Write a short question.')
   q=question.strip()
   if not 3<=len(q)<=240:raise ValueError('Write a question between 3 and 240 characters.')
   hold=d.get('hold_ms')
   if type(hold) is not int:raise ValueError('Hold the coins briefly, then release them.')
   if not 100<=hold<=6000:raise ValueError('Hold the coins briefly, then release them.')
   day=d.get('date','')
   if not isinstance(day,str):raise ValueError('Please refresh the page and try again.')
   try:datetime.strptime(day,'%Y-%m-%d')
   except ValueError:raise ValueError('Please refresh the page and try again.')
   coins=d.get('coins')
   if coins is not None and (not isinstance(coins,list) or len(coins)!=3 or any(type(x) is not int or x not in (0,1) for x in coins)):raise ValueError('Please cast three coins.')
   result=read(q,hold,day,coins);payload=json.dumps(result).encode();self.send_response(200)
  except (ValueError,TypeError,json.JSONDecodeError) as e:
   payload=json.dumps({'error':str(e)}).encode();self.send_response(400)
  except Exception:
   traceback.print_exc()
   payload=json.dumps({'error':'The model is not ready. Please try again in a moment.'}).encode();self.send_response(503)
  self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(payload)));self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(payload)
 def end_headers(self):
  origin=self.headers.get('Origin','')
  allowed={v.strip() for v in os.environ.get('ASK_ALLOWED_ORIGINS','').split(',') if v.strip()}
  if origin in allowed:
   self.send_header('Access-Control-Allow-Origin',origin)
   self.send_header('Vary','Origin')
  if self.command=="GET":self.send_header("Cache-Control","no-store")
  super().end_headers()
 def do_GET(self):
  if self.path=='/api/status':
   body=b'{"ready":true,"model_version":7}';self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body);return
  if self.path.startswith(('/.git','/vendor','/__pycache__')):self.send_error(404);return
  super().do_GET()
if __name__=='__main__':
 port=int(sys.argv[1]) if len(sys.argv)>1 else int(os.environ.get('PORT','8771'))
 print(f'Ask Me Later: http://127.0.0.1:{port}',flush=True)
 ThreadingHTTPServer((os.environ.get('ASK_HOST','127.0.0.1'),port),partial(Handler,directory=str(ROOT))).serve_forever()
