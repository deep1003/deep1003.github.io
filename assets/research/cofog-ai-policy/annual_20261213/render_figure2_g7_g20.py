"""Figure 2 with G7 and G20 means (2026-12-18 user request; style follows the R5 figure 2).
Reads only public aggregates in this folder and overwrites figures/annual_total_counts.{png,pdf,svg}."""
from pathlib import Path
import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
A=Path(__file__).resolve().parent;O=A/'figures'
plt.rcParams.update({'font.family':'AppleGothic','axes.unicode_minus':False,'font.size':11,'axes.titlesize':14,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#555555','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'cofog-meeting-20261213','savefig.facecolor':'white'})
GC={'korea':'#bd4448','reference':'#444444','g7':'#b6b6b6','g20':'#93b8d8','country':'#c8c8c8'}
years=np.arange(2019,2027)
total=pd.read_csv(A/'ANNUAL_TOTAL_COUNTS.csv');cp=pd.read_csv(A/'COUNTRY_YEAR_AGGREGATES.csv')
G7=['CAN','FRA','DEU','ITA','JPN','GBR','USA']
G20_ALL=['ARG','AUS','BRA','CAN','CHN','FRA','DEU','IND','IDN','ITA','JPN','KOR','MEX','RUS','SAU','ZAF','TUR','GBR','USA']
G20=sorted(set(G20_ALL)&set(cp.country)-{'KOR'})
assert set(G7)<=set(cp.country) and G20==['AUS','CAN','DEU','FRA','GBR','ITA','JPN','USA']
g7=cp[cp.country.isin(G7)].groupby('year').documents.mean();g20=cp[cp.country.isin(G20)].groupby('year').documents.mean()
assert cp[cp.country.isin(G7)].groupby('year').country.nunique().eq(7).all() and cp[cp.country.isin(G20)].groupby('year').country.nunique().eq(8).all()
pd.DataFrame({'year':g7.index,'g7_mean_documents':g7.values,'g20_in_sample_mean_documents':g20.values}).to_csv(A/'ANNUAL_TOTAL_G7_G20_MEANS.csv',index=False)
fig,ax=plt.subplots(figsize=(11,5.8));fig.subplots_adjust(top=.77,bottom=.27,left=.09,right=.98)
for c,q in cp[~cp.country.isin(['KOR','USA'])].groupby('country'):
 q=q.sort_values('year');ax.plot(q.year,q.documents,color=GC['country'],alpha=.22,lw=.65,zorder=1)
ax.axvspan(2025.5,2026.3,color='#f0f0f0',zorder=0);ax.axvline(2022.5,color='#888888',linestyle=':',lw=.8,zorder=0)
ax.set_xticks(years);ax.grid(axis='y',color='#dedede',lw=.5);ax.set_axisbelow(True);ax.set_xlabel('연도');ax.set_xlim(2018.75,2026.45)
ax.fill_between(total.year,total.reference_ci_low,total.reference_ci_high,color=GC['reference'],alpha=.13,lw=0,zorder=3)
ax.plot(g7.index,g7.values,color=GC['g7'],ls='--',lw=1.7,zorder=4)
ax.plot(g20.index,g20.values,color=GC['g20'],lw=1.7,zorder=4)
ax.plot(total.year,total.reference_mean_documents,color=GC['reference'],lw=1.8,marker='s',ms=3.5,zorder=5)
ax.plot(total.year,total.korea_documents,color=GC['korea'],lw=2,marker='o',ms=4,zorder=6)
upper=max(total.korea_documents.max(),total.reference_ci_high.max(),g7.max(),g20.max(),cp[~cp.country.isin(['KOR','USA'])].documents.max())*1.10
ax.set_ylim(0,upper);ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'));ax.set_ylabel('전체 AI 정책 문헌 수(건)')
for r in total.itertuples():ax.annotate(f'{r.korea_documents:,}',(r.year,r.korea_documents),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9,color=GC['korea'])
handles=[Line2D([],[],color=GC['korea'],marker='o',lw=2,label='한국'),Line2D([],[],color=GC['reference'],marker='s',lw=1.8,label='22개 비교국 평균'),Patch(facecolor='#444444',alpha=.13,label='22개국 평균의 95% 신뢰구간'),Line2D([],[],color=GC['g20'],lw=1.7,label='G20 평균(표본 내 8개국)'),Line2D([],[],color=GC['g7'],ls='--',lw=1.7,label='G7 평균(7개국)'),Line2D([],[],color=GC['country'],alpha=.3,lw=.65,label='개별 비교국(미국 제외)')]
fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.53,.975),ncol=3,frameon=False,fontsize=9.5,handlelength=2.4,columnspacing=1.5,labelspacing=1.0)
fig.text(.09,.165,'미국 개별 선은 생략하되 평균에는 포함. 평균은 국가 동일 가중. G7은 캐나다·프랑스·독일·이탈리아·일본·영국·미국.\nG20은 표본 내 회원국(한국 제외) 8개국: G7 + 호주.',fontsize=10,color='#555555',va='top',linespacing=1.6)
fig.text(.09,.07,'띠는 22개국 평균의 보정 전 95% 군집 부트스트랩 구간이며 G7·G20 평균선에는 적용되지 않음. 2026년은 부분연도.',fontsize=10,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(O/f'annual_total_counts.{ext}',dpi=230)
print(pd.read_csv(A/'ANNUAL_TOTAL_G7_G20_MEANS.csv').round(1))
