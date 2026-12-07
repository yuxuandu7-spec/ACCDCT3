from pathlib import Path
import urllib.request,urllib.parse,json,re,concurrent.futures,hashlib,html,subprocess
root=Path(__file__).resolve().parent/'private-data';root.mkdir(parents=True,exist_ok=True)
def fetch(n):
 page=f'SpongeBob SquarePants/Season {n}'
 url='https://en.wikiquote.org/w/api.php?'+urllib.parse.urlencode({'action':'parse','page':page,'prop':'wikitext','format':'json'})
 req=urllib.request.Request(url,headers={'User-Agent':'StudentDivinationProject/1.0 (educational local text analysis)'})
 data=json.loads(subprocess.run(['curl','-fLsS','--max-time','35',url],capture_output=True,text=True,check=True).stdout)
 raw=data['parse']['wikitext']['*'];(root/f'season-{n}.wiki').write_text(raw)
 entries=[];episode=''
 for l in raw.splitlines():
  if l.startswith('==='):episode=re.sub(r'[=\[\]]','',l).strip()
  m=re.match(r"^[*:]+\s*'''Squidward(?: Tentacles)?(?:\s*\([^)]*\))?'''\s*:\s*(.*)",l)
  if not m:continue
  t=m.group(1)
  t=re.sub(r'\[\[([^]|]+)\|([^]]+)\]\]',r'\2',t);t=re.sub(r'\[\[([^]]+)\]\]',r'\1',t)
  t=re.sub(r'\[[^\]]*\]','',t);t=re.sub(r'<[^>]+>','',t);t=t.replace("'''",'').replace("''",'')
  t=html.unescape(re.sub(r'\s+',' ',t)).strip()
  t=t.translate(str.maketrans({'’':"'",'‘':"'",'“':'"','”':'"','…':'...','—':' - ','–':' - '}))
  if 15<=len(t)<=700 and not any(x in t for x in ['{{','}}','http']):entries.append({'text':t,'season':n,'episode':episode})
 return {'season':n,'url':'https://en.wikiquote.org/wiki/'+page.replace(' ','_'),'revision':data['parse'].get('revid'),'entries':entries}
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
 for fut in concurrent.futures.as_completed([pool.submit(fetch,n) for n in range(1,9)]):
  try:
   r=fut.result();results.append(r);print('Season',r['season'],'lines',len(r['entries']),flush=True)
  except Exception as e:print(type(e).__name__,str(e)[:150],flush=True)
results.sort(key=lambda x:x['season']);seen=set();entries=[]
for r in results:
 for e in r['entries']:
  if e['text'].lower() not in seen:seen.add(e['text'].lower());entries.append(e)
(root/'entries.json').write_text(json.dumps(entries,indent=2))
(root/'sources.json').write_text(json.dumps([{k:v for k,v in r.items() if k!='entries'} for r in results],indent=2))
print('TOTAL',len(entries),'lines',sum(len(e['text']) for e in entries),'characters')
