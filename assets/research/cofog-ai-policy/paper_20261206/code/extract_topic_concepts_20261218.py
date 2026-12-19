"""Concept extraction for Korean AI policy documents (K01-K06), multilingual.
Corpus: Korean documents with a positive link weight to the domain, split into 2019-2022 and 2023-2026.
Text: title + abstract, which may be in Korean, English or both.
Korean passages: Kiwi noun units (NNG/NNP, suffix 형/화/성 merged; 'AI' -> 인공지능), contiguous runs of 1-3 nouns;
  function words are excluded by the tagger and general/administrative nouns by the stoplists.
English passages: contiguous runs of 1-3 content words (function words and verbs break a run), simple singularisation;
  only concepts listed in the curated English-Korean concept glossary are kept and given their Korean label.
A concept is counted once per document whichever language(s) it appears in.
Noun units: NNG/NNP (+ suffix 형/화/성 merged, e.g. 생성형), 'AI' -> 인공지능.
Phrases: contiguous runs of noun units, n=1..3. Doc-level presence, weighted by domain link weight."""
import pandas as pd,re,sys
from kiwipiepy import Kiwi
SRC='/Users/deep1003/cofog_main_v24_20261218/source_run_41_r2'
k=pd.read_parquet(f'{SRC}/06_round2_mapping/KOREA_MAPPING_LONG.parquet')
r=pd.read_parquet(f'{SRC}/01_input_registry/SOURCE_ROW_REGISTRY.parquet',columns=['source_row_index','country','title','abstract'])
r=r[r.country=='KOR']
pos=k[(k.weight>0)&k.category_id.isin(['K01','K02','K03','K04','K05','K06'])][['source_row_index','period','category_id','weight']]
m=pos.merge(r,on='source_row_index')
kiwi=Kiwi()
STOP=set(open(sys.argv[1],encoding='utf-8').read().split())
KEEP_IN_PHRASE={'인공지능','기술','정책','디지털','데이터','서비스','정보','사회','산업','시장','경제','시스템','플랫폼','알고리즘','생성형','자동화','개인','국가','공공','일자리','노동','고용','교육','보건','의료','복지','돌봄','안전','위험','전환','대응','지원','보호','관리','개발','혁신','윤리','신뢰','차별','편향','침해','규제','책임','격차','역량','인력','근로자','노동자','기기','진단','개인정보','사각지대','안전망','코로나','감염병','방역','비대면','원격','고령','고령화','장애인','아동','노인','취약','계층','소득','빈곤','기본소득','사회보험','고용보험','플랫폼노동','직무','훈련','교육훈련','재교육','직업','대체','창출','변화','미래'}
def units(text):
    toks=kiwi.tokenize(text); seq=[];out=[]
    for i,t in enumerate(toks):
        if t.tag in('NNG','NNP') and re.fullmatch('[가-힣]+',t.form):
            seq.append(t.form)
        elif t.tag=='XSN' and t.form in('형','화','성') and seq and toks[i-1].tag in('NNG','NNP'):
            seq[-1]=seq[-1]+t.form
        elif t.tag=='SL' and t.form.upper()=='AI':
            seq.append('인공지능')
        else:
            if seq: out.append(seq); seq=[]
    if seq: out.append(seq)
    return out
def concepts(text):
    c=set()
    for seq in units(text):
        for n in (1,2,3):
            for i in range(len(seq)-n+1):
                g=seq[i:i+n]
                if n==1:
                    w=g[0]
                    if len(w)>=2 and w not in STOP: c.add(w)
                else:
                    if any(len(x)<2 for x in g): continue
                    informative=[x for x in g if x not in STOP or x in KEEP_IN_PHRASE]
                    if len(informative)<n: continue
                    if all(x in ('인공지능','기술','정책','디지털','데이터','정보') for x in g): continue
                    c.add(' '.join(g))
    return c
CODE='/Users/deep1003/gh-work/dgh_r5_claude/assets/research/cofog-ai-policy/paper_20261206/code'
import os
CD=os.path.dirname(os.path.abspath(__file__))
GL={}
for f in ['topic_glossary_en_ko_20261218.tsv','topic_glossary_en_ko_korea_add_20261218.tsv']:
    for l in open(os.path.join(CD,f),encoding='utf-8'):
        if '\t' in l and not l.startswith('KO:'): a,b=l.rstrip('\n').split('\t'); GL[a]=b
JOIN={'개인정보':'개인 정보','노동시장':'노동 시장','사회보장':'사회 보장','고용서비스':'고용 서비스','직업훈련':'직업 훈련','교육훈련':'교육 훈련','건강보험':'건강 보험','마이데이터':'마이 데이터','사회안전망':'사회 안전망','의료기기':'의료 기기','만성질환':'만성 질환','보건의료':'보건 의료','사회복지':'사회 복지','공중보건':'공중 보건'}
BRK=set(open(os.path.join(CD,'topic_breakwords_en_20261218.txt')).read().split())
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
            if (len(w)<3 and w!='ai') or w in BRK:
                if seq: runs.append(seq); seq=[]
                continue
            seq.append(sing(w))
        if seq: runs.append(seq)
        for q in runs:
            for n in (1,2,3):
                for i in range(len(q)-n+1):
                    g=' '.join(q[i:i+n])
                    if g in GL: c.add(JOIN.get(GL[g],GL[g]))
    return c
rows=[]
for _,x in m.iterrows():
    txt=f'{x.title} {x.abstract or ""}'
    for w in concepts(txt)|en_concepts(txt): rows.append((x.category_id,x.period,w,x.weight,x.source_row_index))
t=pd.DataFrame(rows,columns=['category','period','term','weight','doc'])
s=t.groupby(['category','period','term']).agg(score=('weight','sum'),docs=('doc','nunique')).reset_index()
nd=m.groupby(['category_id','period']).source_row_index.nunique()
s['n_docs_period']=[nd[(c,p)] for c,p in zip(s.category,s.period)]
s['n_words']=s.term.str.count(' ')+1
s.to_csv(sys.argv[2],index=False)
for (c,p),g in s[s.n_words>=2].groupby(['category','period']): print(c,p,' / '.join(g.nlargest(40,'docs').term))
