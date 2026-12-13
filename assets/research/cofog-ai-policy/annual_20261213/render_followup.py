"""Render public aggregate CSV files; no private document text or model calls."""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker
parser=argparse.ArgumentParser();parser.add_argument('--data',type=Path);parser.add_argument('--output',type=Path);args=parser.parse_args()
R=Path(__file__).resolve().parents[1];A=args.data or R/'analysis';O=args.output or R/'figures';O.mkdir(exist_ok=True,parents=True)
plt.rcParams.update({'font.family':'AppleGothic','axes.unicode_minus':False,'font.size':11,'axes.titlesize':14,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#555555','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'cofog-meeting-20261213','savefig.facecolor':'white'})
COLORS={'korea':'#bd4448','reference':'#444444','country':'#d1d1d1','usa':'#999999'}
K=[f'K{i:02}' for i in range(1,7)];labels=['사회보장','보건','고용','돌봄','교육','주택'];years=np.arange(2019,2027)
s=pd.read_csv(A/'ANNUAL_LEVELS.csv');g=pd.read_csv(A/'ANNUAL_GAPS_EXPLORATORY.csv');total=pd.read_csv(A/'ANNUAL_TOTAL_COUNTS.csv');cp=pd.read_csv(A/'COUNTRY_YEAR_AGGREGATES.csv')
def export(fig,name):
 for ext in ['png','pdf','svg']:fig.savefig(O/f'{name}.{ext}',dpi=230)
 plt.close(fig)
def decorate(ax):
 ax.axvspan(2025.5,2026.3,color='#f0f0f0',zorder=0)
 ax.axvline(2022.5,color='#888888',linestyle=':',lw=.8,zorder=0)
 ax.set_xticks(years);ax.set_xlim(2018.8,2026.25);ax.grid(axis='y',color='#dedede',lw=.5);ax.set_axisbelow(True);ax.set_xlabel('연도')
def level_lines(ax,x,kr,ref,lo,hi):
 ax.fill_between(x,lo,hi,color=COLORS['reference'],alpha=.14,linewidth=0,label='평균의 95% 신뢰구간')
 ax.plot(x,ref,color=COLORS['reference'],marker='s',lw=1.8,ms=4.5,label='22개 비교 국가 평균')
 ax.plot(x,kr,color=COLORS['korea'],marker='o',lw=2,ms=4.5,label='한국')
def legend(fig,ax,y):
 h,l=ax.get_legend_handles_labels();fig.legend([h[2],h[1],h[0]],[l[2],l[1],l[0]],loc='upper center',bbox_to_anchor=(.53,y),ncol=3,frameon=False,fontsize=10)
for kind in ['counts','attention']:
 fig,axs=plt.subplots(3,2,figsize=(11.5,10.6),sharex=True,sharey=kind=='counts')
 fig.subplots_adjust(top=.88,bottom=.12,left=.08,right=.97,wspace=.18,hspace=.43)
 upper=max(s.korea_count.max(),s.count_hi.max())*1.10
 for j,ax in enumerate(axs.flat):
  q=s[s.category.eq(K[j])].sort_values('year');decorate(ax)
  if kind=='counts':
   level_lines(ax,q.year,q.korea_count,q.reference_mean_count,q.count_lo,q.count_hi);ax.set_ylim(0,upper);ax.set_ylabel('문헌 수(건)');ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5,integer=True))
  else:
   level_lines(ax,q.year,q.korea_attention_pct,q.reference_attention_pct,q.attention_lo,q.attention_hi);ax.set_ylim(bottom=0);ax.set_ylabel('정책 관심도(%)');ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5))
  ax.set_title(f'{K[j]} {labels[j]}',loc='left',pad=8)
  ax.tick_params(labelbottom=True,labelsize=10)
  ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v,p:f'{v:,.2f}'.rstrip('0').rstrip('.')))
 legend(fig,axs.flat[0],.975)
 fig.text(.08,.06,'연결 가중치 > 0인 문헌을 분야별 1건으로 집계. 여섯 패널의 세로축 범위는 동일함.' if kind=='counts' else '전체 문헌에 대한 분야별 연결 가중치 평균 × 100. 세로축 범위는 분야별로 다름.',fontsize=10,color='#555555')
 fig.text(.08,.025,'띠는 문서·정책 군집 부트스트랩의 보정 전 95% 신뢰구간. 회색 배경은 부분연도인 2026년.',fontsize=10,color='#555555')
 export(fig,'annual_domain_'+kind)
fig,ax=plt.subplots(figsize=(11,5.8));fig.subplots_adjust(top=.77,bottom=.23,left=.09,right=.98)
for c,q in cp[cp.country.ne('KOR')].groupby('country'):
 q=q.sort_values('year');ax.plot(q.year,q.documents,color=COLORS['usa'] if c=='USA' else COLORS['country'],alpha=.85 if c=='USA' else .50,lw=1.2 if c=='USA' else .8,zorder=1)
decorate(ax);ax.set_xlim(2018.75,2026.65);level_lines(ax,total.year,total.korea_documents,total.reference_mean_documents,total.reference_ci_low,total.reference_ci_high)
ax.set_ylim(0,cp.documents.max()*1.10);ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'));ax.set_ylabel('전체 AI 정책 문헌 수(건)')
usa=cp[cp.country.eq('USA')&cp.year.eq(2026)].documents.iloc[0];ax.annotate('미국',(2026,usa),xytext=(9,0),textcoords='offset points',color='#777777',va='center',fontsize=11)
for r in total.itertuples():ax.annotate(f'{r.korea_documents:,}',(r.year,r.korea_documents),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9,color=COLORS['korea'])
legend(fig,ax,.955)
fig.text(.09,.12,'옅은 회색 선은 개별 비교 국가, 미국은 중간 회색. 짙은 회색은 22개국 동일 가중 평균.',fontsize=10,color='#555555')
fig.text(.09,.065,'띠는 보정 전 95% 군집 부트스트랩 신뢰구간. 2026년은 부분연도.',fontsize=10,color='#555555')
export(fig,'annual_total_counts')
fig,axs=plt.subplots(3,2,figsize=(11.5,10.6),sharex=True,sharey=True);fig.subplots_adjust(top=.91,bottom=.12,left=.08,right=.97,wspace=.18,hspace=.43)
ylim=max(abs(g.lo).max(),abs(g.hi).max())*1.08
for j,ax in enumerate(axs.flat):
 q=g[g.category.eq(K[j])].sort_values('year');decorate(ax);ax.axhline(0,color='#555555',lw=.8)
 colors=['#bd4448' if p<.05 and v>0 else '#397db7' if p<.05 and v<0 else '#999999' for p,v in zip(q.p_holm_48,q.gap)]
 ax.bar(q.year,q.gap,color=colors,width=.60,alpha=.9)
 ax.errorbar(q.year,q.gap,yerr=np.array([q.gap-q.lo,q.hi-q.gap]),fmt='none',ecolor='#666666',elinewidth=.8,capsize=2)
 ax.set_ylim(-ylim,ylim);ax.set_title(f'{K[j]} {labels[j]}',loc='left');ax.set_ylabel('정책 관심도 격차(%p)');ax.tick_params(labelbottom=True,labelsize=10)
fig.text(.08,.06,'연도별 가중 정책 관심도 격차. 구간은 보정 전 95%, 색은 48개 탐색 검정의 Holm 보정 기준.',fontsize=10,color='#555555')
fig.text(.08,.025,'유의한 양의 격차는 적색, 음의 격차는 청색, 비유의는 회색. 2026년은 부분연도.',fontsize=10,color='#555555')
export(fig,'annual_gaps_exploratory')
print('Rendered 4 figures in PNG/PDF/SVG')
