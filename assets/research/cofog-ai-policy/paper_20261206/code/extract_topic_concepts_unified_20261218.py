"""Single-language concept extraction for all topic clouds (figures 7-12 and 16-20).

1. Corpus: Korean AI policy documents linked to a social-policy domain (K01-K06, link weight > 0) and
   comparison-country documents linked to any social-policy domain, split into 2019-2022 and 2023-2026.
2. Language: every title and abstract containing Korean text was translated into English with a local model
   (ollama qwen2.5:7b, temperature 0; translate_ko_en.py); all other records are already in English.
   Every document is therefore processed in English with one rule.
3. Exclusion: Korean records whose abstract was judged to belong to a different document than the title
   (judge_title_abstract.py; list kept for separate review) are excluded.
4. Concepts: contiguous runs of 1-3 content words (function words and verbs break a run), simple singularisation;
   only concepts listed in the curated policy-concept glossary are kept (meaningless nouns and phrases, institution
   names and generic AI terms are not listed). A concept counts once per document.
5. Korean labels: each English concept is given its glossary Korean label; English concepts sharing a label are
   pooled for the Korean-label clouds. The English clouds show the same concepts without translation.
Outputs (data/): topic_cloud_concepts_20261218.csv, topic_cloud_concepts_en_20261218.csv,
                 topic_cloud_regime_concepts_20261218.csv, topic_cloud_regime_concepts_en_20261218.csv"""
import pandas as pd, re, json, os
CD=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(CD,'..','data')
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
TR='/Users/deep1003/cofog_main_v24_20261218/topic_clouds/translation'
GL={}
for f in ['topic_glossary_en_ko_20261218.tsv','topic_glossary_en_ko_korea_add_20261218.tsv','topic_glossary_en_ko_unified_add_20261218.tsv']:
    for l in open(os.path.join(CD,f),encoding='utf-8'):
        if '\t' in l and not l.startswith('KO:'):
            a,b=l.rstrip('\n').split('\t'); GL.setdefault(a,b)
BRK=set(open(os.path.join(CD,'topic_breakwords_en_20261218.txt')).read().split())
def sing(w):
    if len(w)>4 and w.endswith('ies'): return w[:-3]+'y'
    if len(w)>4 and w.endswith('s') and not w.endswith(('ss','us','is','ics')): return w[:-1]
    return w
def concepts(t):
    t=t.lower().replace('generative a.i.','generative ai').replace('long-term','longterm')
    c=set()
    for chunk in re.split(r"[^a-z\- ]+",t):
        seq=[];runs=[]
        for w in chunk.split():
            w=w.strip('-')
            if (len(w)<3 and w!='ai') or w in BRK:
                if seq: runs.append(seq); seq=[]
                continue
            seq.append(sing(w))
        if seq: runs.append(seq)
        for s in runs:
            for n in (1,2,3):
                for i in range(len(s)-n+1):
                    g=' '.join(s[i:i+n])
                    if g in GL: c.add(g)
    return c
trans={}
for l in open(f'{TR}/translations.jsonl'):
    x=json.loads(l)
    if x['en']: trans[x['source_row_index']]=re.sub(r'^\s*(Title|Abstract):\s*','',x['en'],flags=re.M)
excl=set(pd.read_csv(f'{TR}/title_abstract_mismatch_list.csv').source_row_index) if os.path.exists(f'{TR}/title_abstract_mismatch_list.csv') else set()
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','country','title','abstract','reading_title','reading_abstract'])
HAN=re.compile('[가-힣]')
def text(x,kor):
    t,a=(x.title,x.abstract) if kor else (x.reading_title,x.reading_abstract)
    raw=f'{t or ""}. {a or ""}'
    if HAN.search(raw):
        return trans.get(int(x.source_row_index))   # None if not translated (reported below)
    return raw
CAN={}   # Korean label -> one canonical English concept, so the English and Korean clouds are one-to-one
def canon(t):
    if not CAN:
        return t
    return CAN[GL[t]]
def build_can(frames):
    a=pd.concat(frames); a['lab']=a.term.map(GL)
    c=a.groupby(['lab','term']).doc.nunique().reset_index().sort_values(['lab','doc','term'],ascending=[True,False,True])
    for lab,g in c.groupby('lab'): CAN[lab]=g.term.iloc[0]
def pool(t):
    t=t.copy(); t['term']=t.term.map(canon)
    keys=[c for c in t.columns if c not in ('weight',)]
    return t.groupby(keys).weight.first().reset_index()
def label_tables(t,keys,ndocs,name):
    s=t.groupby(['category','period','term']).agg(score=('weight','sum'),docs=('doc','nunique')).reset_index()
    s['n_docs_period']=[ndocs[(c,p)] for c,p in zip(s.category,s.period)]
    s['n_words']=s.term.str.count(' ')+1
    s.to_csv(os.path.join(DATA,f'{name}_en_20261218.csv'),index=False)
    k=t.copy(); k['term']=k.term.map(GL)
    k=k.groupby(['category','period','term','doc']).weight.first().reset_index()   # pooled label counted once per doc
    s=k.groupby(['category','period','term']).agg(score=('weight','sum'),docs=('doc','nunique')).reset_index()
    s['n_docs_period']=[ndocs[(c,p)] for c,p in zip(s.category,s.period)]
    s['n_words']=s.term.str.count(' ')+1
    s.to_csv(os.path.join(DATA,f'{name}_20261218.csv'),index=False)
# ---- Korea
k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
pos=k[(k.weight>0)&k.category_id.isin(['K01','K02','K03','K04','K05','K06'])][['source_row_index','period','category_id','weight']]
pos=pos[~pos.source_row_index.isin(excl)]
m=pos.merge(r[r.country=='KOR'],on='source_row_index')
rows=[];miss=set()
for _,x in m.iterrows():
    tx=text(x,True)
    if tx is None: miss.add(x.source_row_index); continue
    for w in concepts(tx): rows.append((x.category_id,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['category','period','term','weight','doc'])
nd=m.groupby(['category_id','period']).source_row_index.nunique()
tK=t; ndK={(c,p):nd[(c,p)] for c,p in nd.index}
print('Korea docs',m.source_row_index.nunique(),'excluded',len(excl),'untranslated',len(miss))
# ---- regimes (country-equal weighted shares)
G={'JPN':['JPN'],'NORD':['DNK','FIN','NOR','SWE'],'CONT':['AUT','BEL','CHE','DEU','FRA','LUX','NLD'],'SOUTH':['ESP','GRC','ITA','PRT'],'LIB':['AUS','CAN','GBR','IRL','NZL','USA']}
mp=pd.read_parquet(f'{SRC}/06_round2_mapping/mapping_long.parquet',columns=['source_row_index','category_id','weight','country','period'])
mp=mp[mp.category_id.isin(['K01','K02','K03','K04','K05','K06'])&(mp.country!='KOR')]
d=mp.groupby(['source_row_index','country','period']).weight.sum().reset_index(); d=d[d.weight>0]
d=d.merge(r.drop(columns=['country']),on='source_row_index')
rows=[];miss2=set()
for _,x in d.iterrows():
    tx=text(x,False)
    if tx is None: miss2.add(x.source_row_index); continue
    for w in concepts(tx): rows.append((x.country,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['country','period','term','weight','doc'])
nc=d.groupby(['country','period']).size()
def regime(t,name):
    out=[]
    for g,cs in G.items():
        for p in ['P1','P2']:
            sub=t[t.country.isin(cs)&(t.period==p)]
            sh=sub.groupby(['country','term']).weight.sum().reset_index()
            sh['s']=[w/nc[(c,p)] for c,w in zip(sh.country,sh.weight)]
            share=sh.groupby('term').s.sum()/len(cs); docs=sub.groupby('term').doc.nunique()
            N=int(sum(nc[(c,p)] for c in cs))
            o=pd.DataFrame({'share':share,'docs':docs}).reset_index(); o['category']=g;o['period']=p;o['n_docs_period']=N
            out.append(o)
    s=pd.concat(out); s['score']=s.share*s.n_docs_period; s['n_words']=s.term.str.count(' ')+1
    s[['category','period','term','score','docs','n_docs_period','n_words']].to_csv(os.path.join(DATA,name),index=False)
build_can([tK[['term','doc']],t[['term','doc']]])
tK=pool(tK); t=pool(t)
label_tables(tK,None,ndK,'topic_cloud_concepts')
regime(t,'topic_cloud_regime_concepts_en_20261218.csv')
pd.Series(CAN).rename_axis('label_ko').rename('concept_en').reset_index().to_csv(os.path.join(DATA,'topic_cloud_label_map_20261219.csv'),index=False)
print('regime docs',len(d),'untranslated',len(miss2))
