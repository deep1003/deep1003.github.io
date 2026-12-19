"""Topic clouds for figures 7-12 (Korea, by social-policy domain) and 16-20 (Japan and welfare-regime groups).
Usage: python3 render_topic_clouds_bilingual_20261219.py korea|regime

One selection, one contrast and one colour/size assignment per panel; the Korean figure is the same cloud with each
English concept replaced by its Korean label (data/topic_cloud_label_map_20261219.csv, one-to-one), so both figures
always show the same concepts in the same colour and size (e.g. covid <-> 코로나).

Colour rule (professor's specification, 2026-12-19):
  shared by both periods ................................ grey; the prominent ones (large share) dark grey
  earlier period only, representative (z>=1) ........... blue; the most representative (z>=1.96) blue on light-blue background
  later period only, representative (z>=1) ............. red;  the most representative (z>=1.96) red on light-red background
  A concept shown in one panel whose rate barely differs between periods (z<1) is treated as shared (grey).
z is the Monroe, Colaresi and Quinn (2008) log-odds with an informative Dirichlet prior (a0=500) on document counts."""
import sys
MODE=sys.argv[1]
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
from matplotlib.font_manager import FontProperties
FD=Path('/Users/deep1003/Library/Fonts')
FP={w:FontProperties(fname=str(FD/f'NotoSansCJKkr-{w}.otf')) for w in ['Black','Bold','Regular','Light']}
B=Path(__file__).resolve().parents[1]
plt.rcParams.update({'pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white','svg.hashsalt':'cofog-topic-20261219'})
T=pd.read_csv(B/('data/topic_cloud_concepts_en_20261218.csv' if MODE=='korea' else 'data/topic_cloud_regime_concepts_en_20261218.csv'))
KO=pd.read_csv(B/'data/topic_cloud_label_map_20261219.csv').set_index('concept_en').label_ko.to_dict()
NPH,NUNI=(30,14) if MODE=='korea' else (26,14)
LANGS=['ko']
def pick(w,p,dcol,mind):
    c=w[w[dcol]>=mind].sort_values(p,ascending=False); ph=[]
    for t,x in c[c.n_words>=2].iterrows():
        if any((t in q or q in t) for q in ph): continue
        ph.append(t)
        if len(ph)==NPH: break
    comps=set(' '.join(ph).split())
    uni=[t for t in c[c.n_words==1].index if t not in comps][:NUNI]
    return c.loc[ph+uni]
COL={'P1':'#1F4E9E','P2':'#B3261E'}; BG={'P1':'#DCE7F7','P2':'#F7DEDB'}
DARK='#4D4D4D'; GREY='#A6A6A6'; ZC=1.96
def logodds(w,a0=500):
    n1,n2=w.d1.sum(),w.d2.sum(); a=a0*(w.d1+w.d2)/(n1+n2)
    d=np.log((w.d2+a)/(n2+a0-w.d2-a))-np.log((w.d1+a)/(n1+a0-w.d1-a))
    return d/np.sqrt(1/(w.d2+a)+1/(w.d1+a))
def layout(ax,fig,items,W=10,H=6.4):
    ax.set_xlim(0,W);ax.set_ylim(0,H);ax.axis('off')
    r=fig.canvas.get_renderer();inv=ax.transData.inverted();placed=[];ok_all=True
    for term,fs,col,wt,bg in items:
        kw=dict(fontsize=fs,color=col,ha='center',va='center',fontproperties=FP[wt])
        if bg: kw['bbox']=dict(boxstyle='round,pad=0.22',fc=bg,ec='none')
        t=ax.text(W/2,H/2,term,**kw); ok=False
        for i in range(6000):
            a=0.35*i**0.5*np.pi; rad=0.05*i**0.5
            t.set_position((W/2+rad*np.cos(a)*1.45,H/2+rad*np.sin(a)))
            bb=t.get_window_extent(r).expanded(1.04,1.10)
            if bg: px=0.3*fs*fig.dpi/72; bb=bb.padded(px)
            (x0,y0),(x1,y1)=inv.transform([[bb.x0,bb.y0],[bb.x1,bb.y1]])
            if x0<0.05 or x1>W-0.05 or y0<0.05 or y1>H-0.05: continue
            if all(x1<p0 or x0>p1 or y1<q0 or y0>q1 for p0,q0,p1,q1 in placed): placed.append((x0,y0,x1,y1)); ok=True; break
        if not ok: t.remove(); ok_all=False
    return ok_all
LEG={'en':'청색·옅은 청색 배경: 전기에만 나타나며 전기를 가장 대표하는 개념(z≥1.96)    청색: 전기를 대표하는 개념(1≤z<1.96)\n적색·옅은 적색 배경: 후기에만 나타나며 후기를 가장 대표하는 개념(z≥1.96)    적색: 후기를 대표하는 개념(1≤z<1.96)    회색: 두 기간에 함께 나타난 개념(짙은 회색은 비중이 큰 개념)'}
LEG['ko']=LEG['en']
rows=[]
KEYS=['K03','K05','K01','K06','K04','K02'] if MODE=='korea' else ['JPN','NORD','CONT','SOUTH','LIB']
for k in KEYS:
    g=T[T.category==k].copy(); g['share']=g.score/g.n_docs_period
    n=g.groupby('period').n_docs_period.first(); n1,n2=int(n.P1),int(n.P2)
    w=g.pivot_table(index='term',columns='period',values='share',fill_value=0)
    dc=g.pivot_table(index='term',columns='period',values='docs',fill_value=0)
    w['d1']=dc.P1; w['d2']=dc.P2; w['z']=logodds(w); w['n_words']=w.index.str.count(' ')+1
    md=(2 if n1<30 else 3) if MODE=='korea' else 3
    sel={'P1':pick(w,'P1','d1',md),'P2':pick(w,'P2','d2',md)}
    mx=np.nanmax([sel['P1'].P1.max() if len(sel['P1']) else np.nan,sel['P2'].P2.max() if len(sel['P2']) else np.nan,1e-9])
    spec={}
    for p in ['P1','P2']:
        L=[]
        for term,x in sel[p].iterrows():
            zz=-x.z if p=='P1' else x.z; rel=x[p]/mx; fs=6+25*rel**0.9
            shared=term in sel['P2' if p=='P1' else 'P1'].index
            if not shared and zz>=ZC: c,wt,bg,cls=COL[p],'Black',BG[p],'most'; fs=max(fs,17)
            elif not shared and zz>=1.0: c,wt,bg,cls=COL[p],'Bold',None,'rep'; fs=max(fs,13)
            elif rel>=0.25: c,wt,bg,cls=DARK,'Bold',None,'shared_prominent'
            else: c,wt,bg,cls=GREY,'Regular',None,'shared'
            L.append([term,fs,c,wt,bg,cls,x[p],x.z])
        spec[p]=L
    scale=1.0
    while True:   # shrink both languages together until every concept fits in both figures
        figs={}; fit=True
        for lang in LANGS:
            fig,axs=plt.subplots(1,2,figsize=(15,7.6),dpi=200)
            for ax,p,lab,nn in [(axs[0],'P1','전기(2019~2022년)',n1),(axs[1],'P2','후기(2023~2026년)',n2)]:
                items=[((t if lang=='en' else KO[t]),fs*scale,c,wt,bg) for t,fs,c,wt,bg,*_ in spec[p]]
                fit&=layout(ax,fig,items)
                if not items: ax.text(5,3.2,'표시할 개념 없음',ha='center',va='center',fontsize=14,color='#888888',fontproperties=FP['Regular'])
                ax.set_title(f'{lab}  ·  문헌 {nn:,}건'+('' if MODE=='korea' or k=='JPN' else '  ·  국가 동일 가중'),fontsize=17,color=COL[p],fontproperties=FP['Bold'],pad=8); ax.title.set_fontsize(17)
            fig.add_artist(plt.Line2D([.5,.5],[.1,.9],color='#c8c8c8',lw=1))
            fig.text(.5,.012,LEG[lang],ha='center',va='bottom',linespacing=1.5,fontsize=10,color='#555555',fontproperties=FP['Regular'])
            fig.subplots_adjust(left=.01,right=.99,top=.92,bottom=.09,wspace=.04)
            figs[lang]=fig
        if fit or scale<0.6: break
        for f in figs.values(): plt.close(f)
        scale*=0.93
    for lang,fig in figs.items():
        stem=('topic_cloud_' if MODE=='korea' else 'topic_cloud_regime_')+('en_' if lang=='en' else '')+k+'_20261218'
        for ext in ['png','pdf','svg']: fig.savefig(B/f'figures/{stem}.{ext}',dpi=200)
        plt.close(fig)
    for p in ['P1','P2']:
        for t,fs,c,wt,bg,cls,sh,z in spec[p]: rows.append((k,p,t,KO[t],cls,sh,z))
    print(k,'scale',round(scale,2),'fit',fit)
pd.DataFrame(rows,columns=['category','period','concept_en','label_ko','colour_class','share','z_log_odds_P2_vs_P1']).to_csv(
    B/('data/topic_cloud_contrast_20261219.csv' if MODE=='korea' else 'data/topic_cloud_regime_contrast_20261219.csv'),index=False)
