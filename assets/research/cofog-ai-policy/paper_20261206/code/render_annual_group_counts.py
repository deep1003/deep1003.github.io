from pathlib import Path
import argparse
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
import json
parser=argparse.ArgumentParser();parser.add_argument('--data',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);args=parser.parse_args();A=args.data;OUTPUT=args.output;OUTPUT.mkdir(parents=True,exist_ok=True)
K=[f'K{i:02}' for i in range(1,7)];years=list(range(2019,2027))
t=pd.read_csv(A/'annual_country_counts_OECD38.csv').set_index(['country','year']);s=pd.read_csv(A/'annual_reference22_CI.csv');rows=pd.read_csv(A/'annual_group_means.csv').to_dict('records');refs=json.loads((A/'annual_group_membership.json').read_text())['reference22']
plt.rcParams.update({'font.family':'AppleGothic','axes.unicode_minus':False,'font.size':11,'axes.titlesize':14,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#555555','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'cofog-group-lines-20261213','savefig.facecolor':'white'})
labels=['사회보장','보건','고용','돌봄','교육','주택'];color={'korea':'#bd4448','reference':'#444444','oecd':'#93b8d8','eu':'#b6b6b6','usa':'#b5b5b5','country':'#c8c8c8'}
fig,axs=plt.subplots(3,2,figsize=(11.5,11.4),sharex=True,sharey=True);fig.subplots_adjust(top=.85,bottom=.13,left=.08,right=.96,wspace=.18,hspace=.43)
upper=t.loc[[(c,y) for c in refs+['KOR'] for y in years],K].to_numpy().max()*1.10
for j,ax in enumerate(axs.flat):
 k=K[j];q=s[s.category.eq(k)].sort_values('year');ax.axvspan(2025.5,2026.3,color='#f5f5f5',zorder=0)
 ax.axvline(2022.5,color='#bbbbbb',lw=.7,ls=':',zorder=0)
 for c in refs:
  if c!='USA':ax.plot(years,t.loc[[(c,y) for y in years],k],color=color['country'],alpha=.22,lw=.65,zorder=1)
 ax.plot(years,t.loc[[('USA',y) for y in years],k],color=color['usa'],lw=.85,alpha=.85,zorder=2)
 ax.fill_between(q.year,q.count_lo,q.count_hi,color=color['reference'],alpha=.13,lw=0,zorder=3)
 for group,clr,ls in [('EU_available22',color['eu'],'--'),('OECD_excluding_Korea',color['oecd'],'-')]:
  v=pd.DataFrame(rows).query('group==@group and category==@k').sort_values('year');ax.plot(years,v.mean_count,color=clr,lw=1.7,ls=ls,zorder=4)
 ax.plot(q.year,q.reference_mean_count,color=color['reference'],lw=1.8,marker='s',ms=3.5,zorder=5)
 ax.plot(q.year,q.korea_count,color=color['korea'],lw=2,marker='o',ms=4,zorder=6)
 ax.annotate('미국',(2026,t.loc[('USA',2026),k]),xytext=(5,3),textcoords='offset points',color='#a3a3a3',fontsize=8,zorder=2)
 ax.set_title(f'{k} {labels[j]}',loc='left',pad=8);ax.set_xlim(2018.8,2026.45);ax.set_ylim(0,upper);ax.set_xticks(years);ax.tick_params(labelbottom=True,labelsize=9);ax.set_xlabel('연도');ax.set_ylabel('문헌 수(건)');ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5,integer=True));ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'));ax.grid(axis='y',color='#e7e7e7',lw=.5);ax.set_axisbelow(True)
handles=[Line2D([],[],color=color['korea'],marker='o',lw=2,label='한국'),Line2D([],[],color=color['reference'],marker='s',lw=1.8,label='22개 비교국 평균'),Patch(facecolor='#444444',alpha=.13,label='22개국 평균의 95% 신뢰구간'),Line2D([],[],color=color['oecd'],lw=1.7,label='OECD 평균(한국 제외 37개국)'),Line2D([],[],color=color['eu'],ls='--',lw=1.7,label='EU 평균(자료 확보 22개국)'),Line2D([],[],color=color['usa'],lw=.85,label='미국'),Line2D([],[],color=color['country'],alpha=.3,lw=.65,label='개별 비교국(미국 제외)')]
fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.53,.985),ncol=3,frameon=False,fontsize=9.5,handlelength=2.4,columnspacing=1.5,labelspacing=1.0)
fig.text(.08,.065,'연결 가중치가 0보다 큰 문헌을 1건으로 집계. 모든 패널의 세로축 범위는 동일함.',fontsize=9,color='#555555')
fig.text(.08,.04,'평균은 국가 동일 가중. EU는 고정된 27개 회원국 중 동일 매핑 자료가 있는 22개국. 2026년은 부분연도.',fontsize=9,color='#555555')
fig.text(.08,.015,'신뢰구간은 기존 22개 비교국 평균의 보정 전 95% 군집 부트스트랩 구간이며, 새 평균선에는 적용되지 않음.',fontsize=9,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(OUTPUT/f'annual_domain_counts_groups.{ext}',dpi=260)
plt.close(fig)
