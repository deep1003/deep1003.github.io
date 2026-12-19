"""Open-vocabulary concept extraction for the topic clouds (figures 7-12 and 16-20), single language (English).

Step 1 (candidates): every title+abstract is in English (Korean text translated by translate_ko_en_20261219.py).
  Contiguous runs of content words between function words/verbs (breakers) give 1-3-word candidates
  (simple singularisation, British/US spelling unified). A candidate is kept when it appears in at least
  MIN_DOCS documents of the topic-cloud corpus and contains no generic token (GENERIC: AI/policy-document
  boilerplate, institutions, countries, dates, report words). Single words are kept only when they are in the
  curated glossary or in at least MIN_DOCS_UNI documents.
Step 2 (labels): each kept candidate receives one Korean label: the curated glossary label when available,
  otherwise a translation by the local model (ollama qwen2.5:7b, temperature 0), cached in
  topic_concept_labels_ko_20261219.tsv. Candidates whose Korean label is a generic Korean term are dropped.
  English candidates sharing a Korean label are merged into one canonical concept (the most frequent English form),
  so the cloud has exactly one Korean label per concept (e.g. covid, covid-19 pandemic -> 코로나).
Step 3 (tables): one row per category x period x concept with link-weight score and document count.
Outputs: data/topic_cloud_concepts_en_20261218.csv, data/topic_cloud_regime_concepts_en_20261218.csv,
         data/topic_cloud_label_map_20261219.csv (label_ko, concept_en)."""
import pandas as pd, re, json, os, sys, urllib.request, collections
from concurrent.futures import ThreadPoolExecutor
CD=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(CD,'..','data')
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
TR='/Users/deep1003/cofog_main_v24_20261218/topic_clouds/translation'
MIN_DOCS=6; MIN_DOCS_UNI=15
GL={}
for f in ['topic_glossary_en_ko_20261218.tsv','topic_glossary_en_ko_korea_add_20261218.tsv','topic_glossary_en_ko_unified_add_20261218.tsv']:
    for l in open(os.path.join(CD,f),encoding='utf-8'):
        if '\t' in l and not l.startswith('KO:'):
            a,b=l.rstrip('\n').split('\t'); GL.setdefault(a,b)
KEEP_JOIN={'health','healthcare','education','care','social','societal','society','service','services','environment',
           'communication','learning','innovation','quality','people','person','persons','security','growth','support',
           'evidence','change','development','integration','practice','practices','outcome','outcomes','monitoring'}
BRK=set(open(os.path.join(CD,'topic_breakwords_en_20261218.txt')).read().split())-KEEP_JOIN
GENERIC=set('''artificial intelligence ai a.i ai-based ai-driven ai-powered ai-enabled intelligence-based technology technologies technological
policy policies report reports ministry minister korea korean republic south japan japanese china chinese united states state us u.s america american europe european
eu uk britain british germany german france french country countries nation national government governments public-private announced announce announcement
using use used utilizing utilize utilization utilized final paper document brief briefing issue issues trend trends status overview summary case cases
example examples plan plans planning strategy strategies era project projects programme program field fields area areas sector sectors
method methods approach approaches way ways type types part parts level levels number numbers year years month months week weeks
january february march april may june july august september october november december monday tuesday wednesday thursday friday saturday sunday
one two three four five six seven eight nine ten hundred thousand percent won yen dollar usd krw first second third fourth fifth
institute institution institutions agency agencies committee commission council department office center centre foundation association university-industry
ministry-of seoul tokyo korea's japan's world global international domestic overseas foreign
system systems model models tool tools platform-based solution solutions application applications based-on purpose
title abstract article study chapter section page volume vol issue-brief
recent rapid rapidly various new latest current future key main major basic overall general specific related relevant
co ltd inc corp corporation company companies firm firms enterprise enterprises business businesses'''.split())
GENERIC_UNI={'data','information','digital','technology','system','service','services','development','support','research','analysis','industry',
             'economy','economic','market','science','scientific','innovation','growth','environment','change','practice','framework','process',
             'management','structure','operation','function','role','resource','resources','activity','activities','condition','conditions',
             'factor','factors','value','values','goal','goals','context','perspective','experience','environmental','industrial','strategic',
             'intelligent','smart','advanced','effective','efficiency','performance','improvement','enhancement','expansion','establishment',
             'introduction','implication','implications','direction','directions','recommendation','recommendations','response','measure','measures',
             'quality','people','person','persons','evidence','outcome','outcomes','integration','learning','social','societal','society','communication',
             'security','monitoring','care','health','healthcare','education','public','private','human','user','users','citizen','citizens',
             'stakeholder','stakeholders','community','communities','organisation','organization','organizations','organisations','network',
             'ecosystem','infrastructure','capacity','competitiveness','investment','cooperation','partnership','initiative','initiatives','law','act','bill'}
KO_GENERIC=set(open(os.path.join(CD,'topic_stopwords_ko_20261218.txt'),encoding='utf-8').read().split())|{'인공지능','AI','정책','기술','보고서','정부','국가','한국','일본','시스템','데이터','정보','디지털','서비스','개발','연구','분석','산업','경제','시장','혁신','성장','관리','활용','지원','체계','방안'}
US={'labour':'labor','programme':'program','centre':'center','organisation':'organization','modelling':'modeling','behaviour':'behavior','ageing':'aging','judgement':'judgment','artefact':'artifact','analyse':'analyze','defence':'defense','licence':'license','colour':'color'}
def sing(w):
    w=US.get(w,w)
    if len(w)>4 and w.endswith('ies'): return w[:-3]+'y'
    if len(w)>4 and w.endswith('s') and not w.endswith(('ss','us','is','ics','sis')): return w[:-1]
    return w
def candidates(t):
    t=t.lower().replace('generative a.i.','generative ai').replace('covid-19','covid').replace('covid 19','covid').replace('long-term','longterm')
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
                for i in range(len(s)-n+1): c.add(' '.join(s[i:i+n]))
    return c
def generic(g):
    toks=g.split()
    if g in GL: return False
    if any(x in GENERIC for x in toks): return True
    if len(toks)==1 and g in GENERIC_UNI: return True
    if toks[0] in GENERIC_UNI and len(toks)>1 and toks[-1] in GENERIC_UNI: return True   # e.g. 'data management', 'service quality'
    return False
# ---------- texts
trans={}
for l in open(f'{TR}/translations.jsonl'):
    x=json.loads(l)
    if x['en']: trans[x['source_row_index']]=re.sub(r'^\s*(Title|Abstract):\s*','',x['en'],flags=re.M)
excl=set(pd.read_csv(f'{TR}/title_abstract_mismatch_list.csv').source_row_index)
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','country','title','abstract','reading_title','reading_abstract'])
HAN=re.compile('[가-힣]')
def text(x,kor):
    t,a=(x.title,x.abstract) if kor else (x.reading_title,x.reading_abstract)
    raw=f'{t or ""}. {a or ""}'
    return trans.get(int(x.source_row_index)) if HAN.search(raw) else raw
k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
pos=k[(k.weight>0)&k.category_id.isin(['K01','K02','K03','K04','K05','K06'])][['source_row_index','period','category_id','weight']]
pos=pos[~pos.source_row_index.isin(excl)]
mK=pos.merge(r[r.country=='KOR'],on='source_row_index')
mp=pd.read_parquet(f'{SRC}/06_round2_mapping/mapping_long.parquet',columns=['source_row_index','category_id','weight','country','period'])
mp=mp[mp.category_id.isin(['K01','K02','K03','K04','K05','K06'])&(mp.country!='KOR')]
d=mp.groupby(['source_row_index','country','period']).weight.sum().reset_index(); d=d[d.weight>0]
d=d.merge(r.drop(columns=['country']),on='source_row_index')
docs={}
for _,x in mK.drop_duplicates('source_row_index').iterrows():
    tx=text(x,True)
    if tx: docs[('K',x.source_row_index)]=candidates(tx)
for _,x in d.iterrows():
    tx=text(x,False)
    if tx: docs[('F',x.source_row_index)]=candidates(tx)
# document frequency separately in the Korean and foreign corpora so Korean-only concepts survive
dfK=collections.Counter(); dfF=collections.Counter()
for (src,_),c in docs.items(): (dfK if src=='K' else dfF).update(c)
def keep(g):
    if generic(g): return False
    n=len(g.split()); dk,df=dfK[g],dfF[g]
    if g in GL: return dk>=2 or df>=3
    if n==1: return dk>=MIN_DOCS_UNI or df>=4*MIN_DOCS_UNI
    return dk>=MIN_DOCS//2 or df>=MIN_DOCS*3
cand=sorted(g for g in set(dfK)|set(dfF) if keep(g))
print('candidates',len(cand))
if os.environ.get('DRY'):
    import random; random.seed(1); print(' | '.join(random.sample(cand,250))); sys.exit()
# ---------- Korean labels: curated by the authors (topic_concept_labels_ko_20261219.tsv: english TAB korean, or DROP)
LAB=os.path.join(CD,'topic_concept_labels_ko_20261219.tsv')
lab={}
if os.path.exists(LAB):
    for l in open(LAB,encoding='utf-8'):
        if '\t' in l: x,y=l.rstrip('\n').split('\t'); lab[x.strip()]=y.strip()
if os.environ.get('NEEDED'):
    C={g:g for g in cand}
def ko(g):
    v=GL.get(g) or lab.get(g)
    return None if v in (None,'DROP') else v
if os.environ.get('NEEDED'):
    need=set()
    def tops(rows,keycols):
        t=pd.DataFrame(rows,columns=keycols+['term','weight','doc'])
        g=t.groupby(keycols+['term']).agg(w=('weight','sum'),n=('doc','nunique')).reset_index()
        g=g[g.n>=2]
        g['ph']=g.term.str.contains(' ')
        for ph,k in [(True,70),(False,30)]:
            for _,x in g[g.ph==ph].sort_values('w',ascending=False).groupby(keycols).head(k).iterrows(): need.add(x.term)
    rowsK=[(x.category_id,x.period,w,x.weight,x.source_row_index) for _,x in mK.iterrows() for w in docs.get(('K',x.source_row_index),()) if w in C]
    tops(rowsK,['c','p'])
    cmap={c:g for g,cs in {'JPN':['JPN'],'NORD':['DNK','FIN','NOR','SWE'],'CONT':['AUT','BEL','CHE','DEU','FRA','LUX','NLD'],'SOUTH':['ESP','GRC','ITA','PRT'],'LIB':['AUS','CAN','GBR','IRL','NZL','USA']}.items() for c in cs}
    rowsF=[(cmap[x.country],x.period,w,x.weight,x.source_row_index) for _,x in d.iterrows() if x.country in cmap for w in docs.get(('F',x.source_row_index),()) if w in C]
    tops(rowsF,['c','p'])
    need=sorted(g for g in need if g not in GL and g not in lab)
    open('/Users/deep1003/cofog_main_v24_20261218/topic_clouds/needed_labels.txt','w').write('\n'.join(need))
    print('needed',len(need)); sys.exit()
cand=[g for g in cand if ko(g) and ko(g) not in KO_GENERIC]
print('labelled',len(cand))
# canonical English form per Korean label (most documents)
tot=collections.Counter({g:dfK[g]+dfF[g] for g in cand})
CAN={}
for g in sorted(cand,key=lambda g:(-tot[g],g)): CAN.setdefault(ko(g),g)
C={g:CAN[ko(g)] for g in cand}
# drop a canonical concept nested inside another canonical concept with the same Korean head and almost the same documents later (layout handles nesting)
pd.Series(CAN).rename_axis('label_ko').rename('concept_en').reset_index().to_csv(os.path.join(DATA,'topic_cloud_label_map_20261219.csv'),index=False)
def concepts(key): return {C[g] for g in docs.get(key,()) if g in C}
# ---------- tables
rows=[]
for _,x in mK.iterrows():
    for w in concepts(('K',x.source_row_index)): rows.append((x.category_id,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['category','period','term','weight','doc'])
nd=mK.groupby(['category_id','period']).source_row_index.nunique()
s=t.groupby(['category','period','term']).agg(score=('weight','sum'),docs=('doc','nunique')).reset_index()
s['n_docs_period']=[nd[(c,p)] for c,p in zip(s.category,s.period)]; s['n_words']=s.term.str.count(' ')+1
s.to_csv(os.path.join(DATA,'topic_cloud_concepts_en_20261218.csv'),index=False)
G={'JPN':['JPN'],'NORD':['DNK','FIN','NOR','SWE'],'CONT':['AUT','BEL','CHE','DEU','FRA','LUX','NLD'],'SOUTH':['ESP','GRC','ITA','PRT'],'LIB':['AUS','CAN','GBR','IRL','NZL','USA']}
rows=[]
for _,x in d.iterrows():
    for w in concepts(('F',x.source_row_index)): rows.append((x.country,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['country','period','term','weight','doc'])
nc=d.groupby(['country','period']).size(); out=[]
for g,cs in G.items():
    for p in ['P1','P2']:
        sub=t[t.country.isin(cs)&(t.period==p)]
        sh=sub.groupby(['country','term']).weight.sum().reset_index()
        sh['s']=[w/nc[(c,p)] for c,w in zip(sh.country,sh.weight)]
        share=sh.groupby('term').s.sum()/len(cs); dd=sub.groupby('term').doc.nunique()
        N=int(sum(nc[(c,p)] for c in cs))
        o=pd.DataFrame({'share':share,'docs':dd}).reset_index(); o['category']=g;o['period']=p;o['n_docs_period']=N; out.append(o)
s=pd.concat(out); s['score']=s.share*s.n_docs_period; s['n_words']=s.term.str.count(' ')+1
s[['category','period','term','score','docs','n_docs_period','n_words']].to_csv(os.path.join(DATA,'topic_cloud_regime_concepts_en_20261218.csv'),index=False)
print('Korea docs',mK.source_row_index.nunique(),'excluded',len(excl),'| regime docs',len(d))
