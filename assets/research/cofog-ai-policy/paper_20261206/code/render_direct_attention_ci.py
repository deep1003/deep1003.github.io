"""Re-render figure 03_direct_attention only (2026-12-18 user request).
Significance colour for the late period = the uncorrected 95% interval excludes 0 (red if positive, blue if negative),
replacing the former rule (Holm p<0.05 and interval excludes 0). Other figures are untouched."""
import sys,json
from pathlib import Path
P=Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
import render_public as rp
import numpy as np,pandas as pd,matplotlib.pyplot as plt
figs=P/'figures';m=pd.read_csv(P/'main_results.csv')
ens={x['category_id']:x['name_ko'] for x in json.loads((P/'CATEGORY_CODEBOOK_FINAL.json').read_text())};ens.update(rp.KIM_LABELS)
K=m.query("metric=='whole_corpus_attention' and period=='P2' and category.str.startswith('K')").sort_values(['gap','category'],ascending=[False,True]).category.tolist()
fig,ax=plt.subplots(figsize=(11,6.5));yy=np.arange(len(K))
for j,t in enumerate(['P1','P2']):
 q=m[(m.metric=='whole_corpus_attention')&(m.period==t)].set_index('category').loc[K]
 colors=np.where(q.lo*q.hi>0,np.where(q.gap>0,'#B64342','#3775BA'),'#808080')
 if j==1:ax.hlines(yy,q.lo,q.hi,color=colors,lw=1.4,alpha=.9,zorder=3)
 ax.scatter(q.gap,yy,facecolors='white' if j==0 else colors,edgecolors='#808080' if j==0 else colors,linewidths=[1.5,.8][j],marker=['D','o'][j],label=['전기(2019~2022년)','후기(2023~2026년)'][j],s=[55,36][j],zorder=4+j)
ax.axvline(0,color='#333',lw=.9);ax.set_yticks(yy,[f'{k} {ens[k]}' for k in K]);ax.invert_yaxis();ax.set_xlabel('한국−비교국 평균(%p)')
ax.set_title('전체 문헌 기준 정책 관심도의 상대적 격차와 95% 신뢰구간',loc='left',weight='bold',pad=42);ax.grid(axis='x',alpha=.15);ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,fontsize=10)
rp.format_axes(fig)
fig.text(.01,.012,'한국−비교국 평균. 국가 동일 가중치. 2026년은 부분연도. 후기 격차 내림차순.\n후기만 보정 전 95% 구간 표시. 구간이 0을 포함하지 않으면 유의: 양(+) 적색, 음(−) 청색; 0을 걸치면 회색.',fontsize=8,color='#555')
fig.tight_layout(rect=(0,.075,1,.96))
for ext in ['png','svg','pdf']:fig.savefig(figs/f'03_direct_attention.{ext}',dpi=220,bbox_inches='tight')
svg=figs/'03_direct_attention.svg';svg.write_text('\n'.join(l.rstrip() for l in svg.read_text().splitlines())+'\n')
print(m.query("metric=='whole_corpus_attention' and period=='P2'")[['category','gap','lo','hi','p_holm']].round(3).to_string(index=False))
