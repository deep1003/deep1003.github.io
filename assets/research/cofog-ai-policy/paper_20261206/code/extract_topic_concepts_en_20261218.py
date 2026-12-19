"""English-language concept extraction for the topic clouds (English counterpart of the Korean clouds).
Korea (K01-K06): English text (titles/abstracts) of the same Korean documents used in the Korean clouds;
  Hangul is removed by the tokenizer, so only English passages contribute. Size = sum of domain link weights.
Regimes: English concepts from regime_concepts_raw.csv (records read in Korean, 'KO:' terms, are excluded).
Phrase rule identical to the regime extraction: contiguous runs of non-breaker tokens, n=1..3, simple singularisation.
Concepts are kept only if listed in the English concept whitelist (glossary English keys + additions)."""
import pandas as pd,re,sys
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
D='/Users/deep1003/cofog_main_v24_20261218/topic_clouds'
STOP=set(open(f'{D}/regimes/break_en.txt').read().split())
def sing(w):
    if len(w)>4 and w.endswith('ies'): return w[:-3]+'y'
    if len(w)>4 and w.endswith('s') and not w.endswith(('ss','us','is','ics')): return w[:-1]
    return w
def en_concepts(t):
    t=t.lower().replace('generative a.i.','generative ai').replace('long-term','longterm')
    c=set()
    for chunk in re.split(r"[^a-z\- ]+",t):
        seq=[];runs=[]
        for w in chunk.split():
            w=w.strip('-')
            if (len(w)<3 and w!='ai') or w in STOP:
                if seq: runs.append(seq); seq=[]
                continue
            seq.append(sing(w))
        if seq: runs.append(seq)
        for s in runs:
            for n in (1,2,3):
                for i in range(len(s)-n+1): c.add(' '.join(s[i:i+n]))
    return c
mode=sys.argv[1]
if mode=='korea':
    k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
    r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','country','title','abstract'])
    r=r[r.country=='KOR']
    pos=k[(k.weight>0)&k.category_id.isin(['K01','K02','K03','K04','K05','K06'])][['source_row_index','period','category_id','weight']]
    m=pos.merge(r,on='source_row_index')
    rows=[]
    for _,x in m.iterrows():
        for w in en_concepts(f'{x.title}. {x.abstract or ""}'): rows.append((x.category_id,x.period,w,x.weight,x.source_row_index))
    t=pd.DataFrame(rows,columns=['category','period','term','weight','doc'])
    s=t.groupby(['category','period','term']).agg(score=('weight','sum'),docs=('doc','nunique')).reset_index()
    nd=m.groupby(['category_id','period']).source_row_index.nunique()
    s['n_docs_period']=[nd[(c,p)] for c,p in zip(s.category,s.period)]
    en_docs=m[m.apply(lambda x: len(re.findall('[A-Za-z]{3,}',f'{x.title} {x.abstract or ""}'))>=20,axis=1)].groupby(['category_id','period']).source_row_index.nunique()
    print('documents with English passages (>=20 words):'); print(en_docs.unstack())
    en_docs.rename('n_en_docs').reset_index().to_csv(sys.argv[2].replace('.csv','_ndocs.csv'),index=False)
else:
    s=pd.read_csv(f'{D}/regimes/regime_concepts_raw.csv'); s=s[~s.term.str.startswith('KO:')]
s['n_words']=s.term.str.count(' ')+1
s.to_csv(sys.argv[2],index=False); print(len(s))
