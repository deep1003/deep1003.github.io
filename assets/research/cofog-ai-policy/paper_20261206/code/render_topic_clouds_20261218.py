"""Korea topic contrast clouds for K01/K02/K03: 2019-2022 vs 2023-2026.
Input: data/topic_cloud_terms_20261218.csv (from extract_topic_terms_20261218.py).
share = term score / number of domain documents in the period (score = sum of domain link
weights of Korean documents whose Korean title/abstract contains the noun).
x = log2((share_P2+e)/(share_P1+e)), size = share_P1+share_P2."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from pathlib import Path
B=Path(__file__).resolve().parents[1]
plt.rcParams.update({'font.family':'AppleGothic','pdf.fonttype':42,'svg.fonttype':'none','savefig.facecolor':'white','svg.hashsalt':'cofog-topic-20261218'})
T=pd.read_csv(B/'data/topic_cloud_terms_20261218.csv')
NAME={'K01':'사회보장','K02':'보건','K03':'고용'}
BLUE='#2F6DB5'; RED='#B63A3A'; CMAP=LinearSegmentedColormap.from_list('d',[BLUE,'#8f8f8f',RED])
EPS=0.01
rows=[]
TH=0.5; NSIDE=22; NCOM=12
def cloud(ax,fig,items,x0,x1,y0,y1,placed):
    r=fig.canvas.get_renderer(); inv=ax.transData.inverted(); cx=(x0+x1)/2; cy=(y0+y1)/2; out=[]
    for term,fs,col in items:
        t=ax.text(cx,cy,term,fontsize=fs,color=col,ha='center',va='center',weight='bold' if fs>=24 else 'normal'); ok=False
        for i in range(5000):
            a=0.33*i**0.5*np.pi; rad=0.045*i**0.5
            t.set_position((cx+rad*np.cos(a)*1.25,cy+rad*np.sin(a)))
            bb=t.get_window_extent(r).expanded(1.04,1.06)
            (a0,b0),(a1,b1)=inv.transform([[bb.x0,bb.y0],[bb.x1,bb.y1]])
            if a0<x0 or a1>x1 or b0<y0 or b1>y1: continue
            if all(a1<p0 or a0>p1 or b1<q0 or b0>q1 for p0,q0,p1,q1 in placed): placed.append((a0,b0,a1,b1)); ok=True; break
        if not ok: t.remove()
        out.append((term,ok))
    return out
for k in ['K03','K01','K02']:
    g=T[T.category==k].copy(); g['share']=g.score/g.n_docs_period
    w=g.pivot_table(index='term',columns='period',values='share',fill_value=0)
    dc=g.pivot_table(index='term',columns='period',values='docs',fill_value=0)
    n=g.groupby('period').n_docs_period.first()
    w['d1']=dc.P1; w['d2']=dc.P2
    w['lr']=np.log2((w.P2+EPS)/(w.P1+EPS)); w['tot']=w.P1+w.P2
    L=w[(w.lr<-TH)&(w.d1>=3)].nlargest(NSIDE,'P1'); Rr=w[(w.lr>TH)&(w.d2>=3)].nlargest(NSIDE,'P2'); C=w[(w.lr.abs()<=TH)&(w.d1>=3)&(w.d2>=3)].nlargest(NCOM,'tot')
    fig,ax=plt.subplots(figsize=(15,7.4),dpi=200); ax.set_xlim(0,15); ax.set_ylim(0,7.4); ax.axis('off')
    ax.add_patch(plt.Rectangle((0.05,0.05),5.55,6.6,color=BLUE,alpha=.08,lw=0)); ax.add_patch(plt.Rectangle((9.4,0.05),5.55,6.6,color=RED,alpha=.08,lw=0))
    ax.text(2.83,7.0,'전기(2019~2022년)에 두드러진 토픽',ha='center',fontsize=15,color=BLUE,weight='bold')
    ax.text(12.17,7.0,'후기(2023~2026년)에 두드러진 토픽',ha='center',fontsize=15,color=RED,weight='bold')
    ax.text(7.5,7.0,'두 기간 공통 토픽',ha='center',fontsize=13,color='#555555',weight='bold')
    ax.text(2.83,6.72,f'문헌 {int(n.P1):,}건',ha='center',fontsize=10.5,color=BLUE); ax.text(12.17,6.72,f'문헌 {int(n.P2):,}건',ha='center',fontsize=10.5,color=RED)
    ax.annotate('',xy=(9.25,0.35),xytext=(5.75,0.35),arrowprops=dict(arrowstyle='-|>',color='#999999',lw=1.4,mutation_scale=16))
    ax.text(7.5,0.5,'2019~2022년 → 2023~2026년',ha='center',fontsize=10,color='#777777')
    placed=[]
    def sz(v,m): return 15+33*np.sqrt(v/m)
    mL=max(L.P1.max(),Rr.P2.max()); 
    res=cloud(ax,fig,[(t,sz(x.P1,mL),BLUE) for t,x in L.iterrows()],0.15,5.5,0.15,6.55,placed)
    res+=cloud(ax,fig,[(t,sz(x.P2,mL),RED) for t,x in Rr.iterrows()],9.5,14.85,0.15,6.55,placed)
    mC=C.tot.max() if len(C) else 1
    res+=cloud(ax,fig,[(t,13+22*np.sqrt(x.tot/mC),'#5a5a5a') for t,x in C.iterrows()],5.75,9.25,0.8,6.55,placed)
    fig.subplots_adjust(left=0,right=1,top=1,bottom=0)
    out=B/f'figures/topic_cloud_{k}_20261218'
    for ext in ['png','pdf','svg']: fig.savefig(f'{out}.{ext}',dpi=200)
    plt.close(fig); drop=[t for t,o in res if not o]; print(k,'dropped',drop)
    for grp,d in [('전기 우세',L),('후기 우세',Rr),('공통',C)]:
        for t,x in d.iterrows(): rows.append((k,grp,t,x.P1,x.P2,x.lr,t not in drop))
pd.DataFrame(rows,columns=['category','group','term','share_P1','share_P2','log2_ratio','shown']).to_csv(B/'data/topic_cloud_contrast_20261218.csv',index=False)
