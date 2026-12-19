"""English-concept topic clouds placed under each Korean cloud (figures 7-12 and 16-20), to compare Korean- and English-language concepts.
Usage: python3 render_topic_clouds_en_20261218.py korea|regime
Input: data/topic_cloud_concepts_en_20261218.csv or data/topic_cloud_regime_concepts_en_20261218.csv
(extract_topic_concepts_en_20261218.py + whitelist topic_whitelist_en_20261218.txt). Same selection, contrast and colour rules as the Korean clouds."""
import sys
MODE=sys.argv[1]
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.font_manager import FontProperties
FD=Path('/Users/deep1003/Library/Fonts')
FP={w:FontProperties(fname=str(FD/f'NotoSansCJKkr-{w}.otf')) for w in ['Black','Bold','Regular','Light']}
B=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'AppleGothic','pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white','svg.hashsalt':'cofog-topic-20261218'})
T=pd.read_csv(B/('data/topic_cloud_concepts_en_20261218.csv' if MODE=='korea' else 'data/topic_cloud_regime_concepts_en_20261218.csv'))
NE=pd.read_csv(B/'data/topic_cloud_en_ndocs_20261218.csv').set_index(['category_id','period']).n_en_docs if MODE=='korea' else None
PSTOP=set(l.strip() for l in open(B/'code/topic_phrase_stop_ko_20261218.txt',encoding='utf-8') if l.strip())
JOIN={'개인 정보':'개인정보','개인 정보 보호':'개인정보 보호','개인 정보 침해':'개인정보 침해','식품 의약품':'식품의약품','의료 기기':'의료기기','사회 안전망':'사회안전망','노동 시장':'노동시장','사회 보장':'사회보장','고용 서비스':'고용서비스','직업 훈련':'직업훈련','교육 훈련':'교육훈련','건강 보험':'건강보험','인력 양성':'인력 양성','한국판 뉴딜':'한국판 뉴딜','마이 데이터':'마이데이터','자율 주행':'자율주행','복지 사각지대':'복지 사각지대','사이버 보안':'사이버보안','만성 질환':'만성질환','신약 개발':'신약 개발','보건 의료':'보건의료','보건 복지':'보건복지','사회 복지':'사회복지','인권 침해':'인권 침해'}
def label(t): return t
NPH=22; NUNI=12
def pick(w,p,dcol,mind=3):
    c=w[w[dcol]>=mind].sort_values(p,ascending=False)
    ph=[]
    for t,x in c[c.n_words>=2].iterrows():
        # drop a phrase nested in / containing an already chosen one unless clearly distinct
        if any((t in q or q in t) for q in ph): continue
        ph.append(t)
        if len(ph)==NPH: break
    comps=set(' '.join(ph).split())
    uni=[t for t in c[c.n_words==1].index if t not in comps][:NUNI]
    return c.loc[ph+uni]
BLUE='#0B3D91'; RED='#8E1B1B'; GREY='#6b6b6b'
STRONG={'P1':'#0B3D91','P2':'#8E1B1B'}; MID={'P1':'#4F86C6','P2':'#CF5C5C'}; TOP=40; K0=10; ZC=1.96
def logodds(w,a0=500):
    # Monroe, Colaresi and Quinn (2008): multinomial log-odds with informative Dirichlet prior
    n1,n2=w.d1.sum(),w.d2.sum(); a=a0*(w.d1+w.d2)/(n1+n2)
    d=np.log((w.d2+a)/(n2+a0-w.d2-a))-np.log((w.d1+a)/(n1+a0-w.d1-a))
    return d/np.sqrt(1/(w.d2+a)+1/(w.d1+a))
def layout(ax,fig,items,W=10,H=6.4):
    ax.set_xlim(0,W);ax.set_ylim(0,H);ax.axis('off')
    r=fig.canvas.get_renderer();inv=ax.transData.inverted();placed=[];res=[]
    for term,fs,col,emph in items:
        wt='Black' if col in STRONG.values() else 'Bold' if col in MID.values() else 'Regular' if col=='#6e6e6e' else 'Light'
        kw=dict(fontsize=fs,color=col,ha='center',va='center',fontproperties=FP[wt])
        if emph and col in STRONG.values(): kw['bbox']=dict(boxstyle='round,pad=0.2',fc=col,ec='none',alpha=0.12)
        t=ax.text(W/2,H/2,term,**kw); ok=False
        for i in range(6000):
            a=0.35*i**0.5*np.pi; rad=0.05*i**0.5
            t.set_position((W/2+rad*np.cos(a)*1.45,H/2+rad*np.sin(a)))
            bb=t.get_window_extent(r).expanded(1.03,1.06)
            (x0,y0),(x1,y1)=inv.transform([[bb.x0,bb.y0],[bb.x1,bb.y1]])
            if x0<0.05 or x1>W-0.05 or y0<0.05 or y1>H-0.05: continue
            if all(x1<p0 or x0>p1 or y1<q0 or y0>q1 for p0,q0,p1,q1 in placed): placed.append((x0,y0,x1,y1)); ok=True; break
        if not ok: t.remove()
        res.append((term,ok))
    return res
rows=[]
KEYS=['K03','K05','K01','K06','K04','K02'] if MODE=='korea' else ['JPN','NORD','CONT','SOUTH','LIB']
for k in KEYS:
    g=T[T.category==k].copy(); g['share']=g.score/g.n_docs_period
    n=g.groupby('period').n_docs_period.first(); n1,n2=int(n.P1),int(n.P2)
    w=g.pivot_table(index='term',columns='period',values='share',fill_value=0)
    dc=g.pivot_table(index='term',columns='period',values='docs',fill_value=0)
    w['d1']=dc.P1; w['d2']=dc.P2; w['z']=logodds(w)
    w['n_words']=w.index.str.count(' ')+1
    md=2 if MODE=='korea' else 3
    sel={'P1':pick(w,'P1','d1',md),'P2':pick(w,'P2','d2',md)}
    mx=np.nanmax([sel['P1'].P1.max() if len(sel['P1']) else np.nan,sel['P2'].P2.max() if len(sel['P2']) else np.nan,1e-9])
    fig,axs=plt.subplots(1,2,figsize=(15,7.6),dpi=200)
    for ax,p,col,lab,nn in [(axs[0],'P1',BLUE,'전기(2019~2022년)',n1),(axs[1],'P2',RED,'후기(2023~2026년)',n2)]:
        s=sel[p]; items=[]
        for term,x in s.iterrows():
            zz=-x.z if p=='P1' else x.z
            rel=x[p]/mx; fs=6+29*rel**0.9
            shared=term in sel['P2' if p=='P1' else 'P1'].index
            if not shared and zz>=ZC: c,e=STRONG[p],True; fs=max(fs,17)
            elif not shared and zz>=1.0: c,e=MID[p],True; fs=max(fs,13)
            elif rel>=0.25: c,e='#6e6e6e',False
            else: c,e='#b9b9b9',False
            items.append((label(term),fs,c,e))
        res=layout(ax,fig,items)
        if not items: ax.text(5,3.2,'2건 이상의 문헌에 나타난 영어 개념 없음',ha='center',va='center',fontsize=14,color='#888888',fontproperties=FP['Regular'])
        ax.set_title((f'{lab}  ·  문헌 {nn:,}건 중 영어 텍스트 {int(NE.get((k,p),0)):,}건' if MODE=='korea' else f'{lab}  ·  문헌 {nn:,}건' + ('' if k=='JPN' else '  ·  국가 동일 가중')),fontsize=16,color=col,fontproperties=FP['Bold'],pad=8); ax.title.set_fontsize(17)
        for (term,ok),(orig,x) in zip(res,s.iterrows()): rows.append((k,p,term,x[p],x.z,ok))
    fig.add_artist(plt.Line2D([.5,.5],[.07,.9],color='#c8c8c8',lw=1))
    fig.text(.5,.025,'짙은 색·굵은 글씨·색 상자: 한 기간에만 나타나며 그 기간을 대표하는 개념(로그 오즈비 z≥1.96)     중간 색·굵은 글씨: 한 기간에만 나타나며 상대적으로 많은 개념(1≤z<1.96)     회색: 두 기간 모두에 나타난 개념(짙을수록 비중이 큼)     옅은 회색: 주변 개념',ha='center',fontsize=10,color='#555555',fontproperties=FP['Regular']).set_fontsize(10)
    fig.subplots_adjust(left=.01,right=.99,top=.92,bottom=.06,wspace=.04)
    out=B/(f'figures/topic_cloud_en_{k}_20261218' if MODE=='korea' else f'figures/topic_cloud_regime_en_{k}_20261218')
    for ext in ['png','pdf','svg']: fig.savefig(f'{out}.{ext}',dpi=200)
    plt.close(fig); print(k,'dropped',[r[2] for r in rows if r[0]==k and not r[5]])
pd.DataFrame(rows,columns=['category','period','term','share','z_log_odds_P2_vs_P1','shown']).to_csv(B/('data/topic_cloud_contrast_en_20261218.csv' if MODE=='korea' else 'data/topic_cloud_regime_contrast_en_20261218.csv'),index=False)
