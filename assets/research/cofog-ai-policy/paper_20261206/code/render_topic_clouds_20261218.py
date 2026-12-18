"""Korea topic clouds for K01/K02/K03, 2019-2022 vs 2023-2026.
Input: data/topic_cloud_terms_20261218.csv (from extract_topic_terms_20261218.py).
Term score = sum of the document's domain link weight over Korean documents whose
Korean title/abstract contains the noun (Kiwi NNG/NNP, Hangul only, stopwords removed)."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from pathlib import Path
B=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'AppleGothic','pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white','svg.hashsalt':'cofog-topic-20261218'})
T=pd.read_csv(B/'data/topic_cloud_terms_20261218.csv')
NAME={'K01':'사회보장','K02':'보건','K03':'고용'}; PER={'P1':'전기(2019~2022년)','P2':'후기(2023~2026년)'}
TOP=45; RED='#B64342'; BLUE='#3775BA'; GREY='#4a4a4a'
def layout(ax,fig,words,sizes,colors,W=10,H=6):
    ax.set_xlim(0,W);ax.set_ylim(0,H);ax.axis('off')
    r=fig.canvas.get_renderer();placed=[];inv=ax.transData.inverted()
    for w,s,c in zip(words,sizes,colors):
        t=ax.text(W/2,H/2,w,fontsize=s,color=c,ha='center',va='center')
        ok=False
        for i in range(6000):
            a=0.35*i**0.5*np.pi; rad=0.018*i**0.5*3
            x=W/2+rad*np.cos(a)*1.6; y=H/2+rad*np.sin(a)
            t.set_position((x,y)); bb=t.get_window_extent(r).expanded(1.04,1.08)
            (x0,y0),(x1,y1)=inv.transform([[bb.x0,bb.y0],[bb.x1,bb.y1]])
            if x0<0.05 or x1>W-0.05 or y0<0.05 or y1>H-0.05: continue
            if all(x1<p0 or x0>p1 or y1<q0 or y0>q1 for p0,q0,p1,q1 in placed):
                placed.append((x0,y0,x1,y1)); ok=True; break
        if not ok: t.remove()
for k in ['K03','K01','K02']:
    sub={p:T[(T.category==k)&(T.period==p)].nlargest(TOP,'score') for p in ['P1','P2']}
    fig,axs=plt.subplots(1,2,figsize=(14,6.2),dpi=200)
    for ax,p in zip(axs,['P1','P2']):
        g=sub[p]; other=set(sub['P2' if p=='P1' else 'P1'].term)
        mx=g.score.max(); sizes=10+30*np.sqrt(g.score/mx)
        cols=[GREY if w in other else (BLUE if p=='P1' else RED) for w in g.term]
        layout(ax,fig,list(g.term),list(sizes),cols)
        n=int(g.n_docs_period.iloc[0])
        ax.set_title(f'{PER[p]}  ·  문헌 {n:,}건',fontsize=13,pad=6)
    fig.subplots_adjust(left=.02,right=.98,top=.92,bottom=.03,wspace=.06)
    fig.add_artist(plt.Line2D([.5,.5],[.06,.9],color='#cccccc',lw=.8))
    out=B/f'figures/topic_cloud_{k}_20261218'
    for ext in ['png','pdf','svg']: fig.savefig(f'{out}.{ext}',dpi=200)
    plt.close(fig); print('saved',out)
