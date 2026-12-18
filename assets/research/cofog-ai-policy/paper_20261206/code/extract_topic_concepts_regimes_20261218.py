"""Concept extraction for welfare-regime reference groups (JPN, Nordic, Continental, Southern, Liberal).
Documents: comparison-country documents with positive social-policy link weight (sum over K01-K06).
English text: contiguous runs of non-stopword tokens, n=1..3, simple singularisation.
Korean text (Korean-translated records): same Kiwi noun-phrase rule as the Korea clouds.
Size: country-equal-weighted share = mean over countries of (sum of social-policy weights of documents
containing the concept / number of social-policy documents of that country and period)."""
import pandas as pd,re,sys,importlib.util
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
G={'JPN':['JPN'],'NORD':['DNK','FIN','NOR','SWE'],'CONT':['AUT','BEL','CHE','DEU','FRA','LUX','NLD'],'SOUTH':['ESP','GRC','ITA','PRT'],'LIB':['AUS','CAN','GBR','IRL','NZL','USA']}
m=pd.read_parquet(f'{SRC}/06_round2_mapping/mapping_long.parquet',columns=['source_row_index','category_id','weight','country','period'])
m=m[m.category_id.isin(['K01','K02','K03','K04','K05','K06'])]
d=m.groupby(['source_row_index','country','period']).weight.sum().reset_index(); d=d[d.weight>0]
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','reading_title','reading_abstract'])
d=d.merge(r,on='source_row_index')
STOP=set(open(sys.argv[1]).read().split())  # phrase breakers only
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
            if len(w)<3 or w in STOP: 
                if seq: runs.append(seq); seq=[]
                continue
            seq.append(sing(w))
        if seq: runs.append(seq)
        for s in runs:
            for n in (1,2,3):
                for i in range(len(s)-n+1): c.add(' '.join(s[i:i+n]))
    return c
spec=importlib.util.spec_from_file_location('kc','/Users/deep1003/cofog_main_v24_20261218/topic_clouds/extract_concepts_lib.py')
rows=[]
ko_stop=set(open('/Users/deep1003/cofog_main_v24_20261218/topic_clouds/stopwords_ko.txt',encoding='utf-8').read().split())
from kiwipiepy import Kiwi; kiwi=Kiwi()
def ko_concepts(text):
    toks=kiwi.tokenize(text); seq=[];out=[];c=set()
    for i,t in enumerate(toks):
        if t.tag in('NNG','NNP') and re.fullmatch('[가-힣]+',t.form): seq.append(t.form)
        elif t.tag=='XSN' and t.form in('형','화','성') and seq: seq[-1]+=t.form
        elif t.tag=='SL' and t.form.upper()=='AI': seq.append('인공지능')
        else:
            if seq: out.append(seq); seq=[]
    if seq: out.append(seq)
    for s in out:
        for n in (1,2,3):
            for i in range(len(s)-n+1):
                g=s[i:i+n]
                if any(len(x)<2 for x in g): continue
                if n==1 and g[0] in ko_stop: continue
                if n>1 and all(x in ko_stop for x in g): continue
                c.add('KO:'+' '.join(g))
    return c
for _,x in d.iterrows():
    t=f'{x.reading_title or ""}. {x.reading_abstract or ""}'
    cs=ko_concepts(t) if re.search('[가-힣]',t) else en_concepts(t)
    for w in cs: rows.append((x.country,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['country','period','term','weight','doc'])
nc=d.groupby(['country','period']).size()
out=[]
for g,cs in G.items():
    for p in ['P1','P2']:
        sub=t[t.country.isin(cs)&(t.period==p)]
        sh=sub.groupby(['country','term']).weight.sum().reset_index()
        sh['s']=[w/nc[(c,p)] for c,w in zip(sh.country,sh.weight)]
        share=sh.groupby('term').s.sum()/len(cs)
        docs=sub.groupby('term').doc.nunique()
        N=int(sum(nc[(c,p)] for c in cs))
        o=pd.DataFrame({'share':share,'docs':docs}).reset_index(); o['category']=g;o['period']=p;o['n_docs_period']=N
        out.append(o)
s=pd.concat(out); s['score']=s.share*s.n_docs_period; s['n_words']=s.term.str.replace('KO:','').str.count(' ')+1
s[['category','period','term','score','docs','n_docs_period','n_words']].to_csv(sys.argv[2],index=False)
print(nc.groupby(level=1).sum())
