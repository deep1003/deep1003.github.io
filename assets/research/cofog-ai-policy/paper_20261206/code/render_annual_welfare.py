from pathlib import Path
import argparse,json
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import MaxNLocator,StrMethodFormatter
p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
d=pd.read_csv(a.data/'ANNUAL_WELFARE_COUNTS.csv');groups=json.loads((a.data/'GROUPS.json').read_text())
K=[f'K{i:02}' for i in range(1,7)];names=['사회보장','보건','고용','돌봄','교육','주택'];colors=['#7B3294','#377EB8','#D55E00','#009E73','#C98200','#777777'];markers=['o','s','^','D','v','P'];gn={'Korea':'한국','Japan':'일본','Nordic':'북유럽형','Continental':'대륙유럽형','Liberal':'자유주의형','Southern':'남유럽형'}
plt.rcParams.update({'font.family':'AppleGothic','axes.unicode_minus':False,'font.size':11,'axes.titlesize':14,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'welfare-counts-20261213','savefig.facecolor':'white'})
fig,axs=plt.subplots(3,2,figsize=(11.5,11.5),sharex=True);fig.subplots_adjust(top=.86,bottom=.13,left=.09,right=.98,hspace=.43,wspace=.23)
for ax,(group,members) in zip(axs.flat,groups.items()):
 q=d[d.group.eq(group)&d.category.isin(K)];n=len(members);upper=(q.hi.max() if n>1 else q.mean_count.max())*1.12
 ax.axvspan(2025.5,2026.3,color='#f5f5f5',zorder=0);ax.axvline(2022.5,color='#bbbbbb',lw=.7,ls=':',zorder=0)
 for k,clr,mk in zip(K,colors,markers):
  z=q[q.category.eq(k)].sort_values('year')
  if n>1:ax.fill_between(z.year,z.lo,z.hi,color=clr,alpha=.075,lw=0,zorder=1)
  ax.plot(z.year,z.mean_count,color=clr,lw=1.65,marker=mk,ms=3.6,zorder=3)
 ax.set_title(gn[group]+(f' ({n}개국 평균)' if n>1 else ' (단일 국가)'),loc='left',pad=9)
 ax.set_ylim(0,upper);ax.set_xlim(2018.8,2026.3);ax.set_xticks(range(2019,2027));ax.tick_params(labelbottom=True,labelsize=9);ax.set_xlabel('연도');ax.set_ylabel('문헌 수(건)' if n==1 else '국가 평균 문헌 수(건)');ax.yaxis.set_major_locator(MaxNLocator(nbins=5,integer=True));ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'));ax.grid(axis='y',color='#e7e7e7',lw=.5);ax.set_axisbelow(True)
handles=[Line2D([],[],color=c,marker=m,lw=1.65,label=f'{k} {name}') for k,name,c,m in zip(K,names,colors,markers)]
fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.53,.98),ncol=3,frameon=False,fontsize=10.5,columnspacing=2.1,labelspacing=1.2)
fig.text(.09,.067,'분야별 연결 가중치가 0보다 큰 문헌을 1건으로 집계. 다중 분야 연결 허용. 2026년은 부분연도.',fontsize=9,color='#555555')
fig.text(.09,.043,'복수 국가 집단은 국가 동일 가중 평균과 보정 전 95% 군집 부트스트랩 구간. 한국·일본은 건수만 표시.',fontsize=9,color='#555555')
fig.text(.09,.019,'패널별 세로축 범위가 다르므로 눈금으로 비교. 일본 분리 참조 분류를 사용하며 제도 변화의 지표는 아님.',fontsize=9,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(a.output/f'annual_welfare_group_counts.{ext}',dpi=260)
plt.close(fig)
