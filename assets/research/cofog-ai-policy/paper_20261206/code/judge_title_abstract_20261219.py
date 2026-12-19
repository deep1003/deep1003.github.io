"""Flag Korean social-policy documents whose abstract appears to belong to a different document than the title.
Local model (ollama qwen2.5:7b, temperature 0) answers MATCH or MISMATCH; the e5 title-abstract similarity is kept
alongside. Output: title_abstract_check.csv (all judged docs) and title_abstract_mismatch_list.csv (MISMATCH only)."""
import pandas as pd,json,urllib.request
from concurrent.futures import ThreadPoolExecutor
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','dataset_id','year','title','abstract'])
k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
ids=k[(k.weight>0)&k.category_id.isin(['K01','K02','K03','K04','K05','K06'])].source_row_index.unique()
x=r[r.source_row_index.isin(ids)&r.abstract.fillna('').str.len().gt(50)].copy()
sim=pd.read_csv('kor_title_abstract_similarity.csv')[['source_row_index','sim']]
x=x.merge(sim,on='source_row_index',how='left')
SYS="You check bibliographic records. Decide whether the abstract describes the same document as the title (same topic and subject). Minor generality is fine. Answer with one word: MATCH or MISMATCH."
def j(row):
    body=json.dumps({"model":"qwen2.5:7b","stream":False,"options":{"temperature":0},"messages":[{"role":"system","content":SYS},{"role":"user","content":f"Title: {row.title}\nAbstract: {str(row.abstract)[:1200]}"}]}).encode()
    o=json.loads(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',body,{'Content-Type':'application/json'}),timeout=300).read())
    return 'MISMATCH' if 'MISMATCH' in o['message']['content'].upper() else 'MATCH'
with ThreadPoolExecutor(4) as ex: x['verdict']=list(ex.map(j,[r for _,r in x.iterrows()]))
x.to_csv('title_abstract_check.csv',index=False)
mm=x[x.verdict=='MISMATCH'].sort_values('sim')
mm[['source_row_index','dataset_id','year','sim','title','abstract']].to_csv('title_abstract_mismatch_list.csv',index=False)
print(len(x),'judged',len(mm),'mismatch'); print(mm.dataset_id.value_counts())
