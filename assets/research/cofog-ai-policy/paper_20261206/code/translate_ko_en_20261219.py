"""Translate every Korean-text social-policy document (title + abstract) into English with a local model
(ollama qwen2.5:7b, temperature 0; nothing leaves this machine). Korean corpus first, then comparison-country
records stored in Korean. Resumable: appends to translations.jsonl keyed by source_row_index."""
import pandas as pd,json,urllib.request,os,sys
from concurrent.futures import ThreadPoolExecutor
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
OUT='translations.jsonl'
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','country','title','abstract','reading_title','reading_abstract'])
k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
kid=set(k[(k.weight>0)&k.category_id.isin(['K01','K02','K03','K04','K05','K06'])].source_row_index)
m=pd.read_parquet(f'{SRC}/06_round2_mapping/mapping_long.parquet',columns=['source_row_index','category_id','weight','country'])
fid=set(m[m.category_id.isin(['K01','K02','K03','K04','K05','K06'])&(m.weight>0)&(m.country!='KOR')].source_row_index)
jobs=[]
for _,x in r[r.source_row_index.isin(kid)].iterrows():
    t,a=str(x.title or ''),str(x.abstract or '')
    if any('\uac00'<=c<='\ud7a3' for c in t+a): jobs.append((int(x.source_row_index),'KOR',t,a))
for _,x in r[r.source_row_index.isin(fid)].iterrows():
    t,a=str(x.reading_title or ''),str(x.reading_abstract or '')
    if any('\uac00'<=c<='\ud7a3' for c in t+a): jobs.append((int(x.source_row_index),'FOR',t,a))
done=set()
if os.path.exists(OUT):
    for l in open(OUT): done.add(json.loads(l)['source_row_index'])
jobs=[j for j in jobs if j[0] not in done]
print('to translate',len(jobs),flush=True)
SYS="Translate the policy document title and abstract into faithful, complete English. Keep text that is already English unchanged. Do not summarise or add anything. Output exactly two lines: 'Title: ...' and 'Abstract: ...'."
def tr(j):
    i,src,t,a=j
    body=json.dumps({"model":"qwen2.5:7b","stream":False,"keep_alive":"2h","options":{"temperature":0,"num_ctx":8192},"messages":[{"role":"system","content":SYS},{"role":"user","content":f"Title: {t}\nAbstract: {a}"}]}).encode()
    for _ in range(3):
        try:
            o=json.loads(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',body,{'Content-Type':'application/json'}),timeout=600).read())
            return {'source_row_index':i,'corpus':src,'en':o['message']['content']}
        except Exception as e: err=str(e)
    return {'source_row_index':i,'corpus':src,'en':None,'error':err}
with open(OUT,'a') as f, ThreadPoolExecutor(4) as ex:
    for n,res in enumerate(ex.map(tr,jobs),1):
        f.write(json.dumps(res,ensure_ascii=False)+'\n'); f.flush()
        if n%50==0: print(n,flush=True)
print('done',flush=True)
