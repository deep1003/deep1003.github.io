import pandas as pd,re,sys,collections
from kiwipiepy import Kiwi
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','country','title','abstract'])
r=r[r.country=='KOR']
pos=k[(k.weight>0)&k.category_id.isin(['K01','K02','K03'])][['source_row_index','period','category_id','weight']]
m=pos.merge(r,on='source_row_index')
kiwi=Kiwi()
STOP=set(open(sys.argv[1],encoding='utf-8').read().split())
def terms(t):
    out=set()
    for tok in kiwi.tokenize(t):
        if tok.tag in('NNG','NNP') and re.fullmatch('[가-힣]{2,}',tok.form) and tok.form not in STOP: out.add(tok.form)
    return out
rows=[]
for _,x in m.iterrows():
    for w in terms(f'{x.title} {x.abstract or ""}'): rows.append((x.category_id,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['category','period','term','weight','doc'])
s=t.groupby(['category','period','term']).agg(score=('weight','sum'),docs=('doc','nunique')).reset_index()
nd=m.groupby(['category_id','period']).source_row_index.nunique()
s['n_docs_period']=[nd[(c,p)] for c,p in zip(s.category,s.period)]
s=s.sort_values(['category','period','score'],ascending=[True,True,False])
s.to_csv(sys.argv[2],index=False)
for (c,p),g in s.groupby(['category','period']): print(c,p,nd[(c,p)],' '.join(g.term.head(45)))
