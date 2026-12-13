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
K=['C01','C02','C03','C04','C05','C06','C08','C10'];names=['일반 공공행정','국방','공공질서 및 안전','경제업무','환경보호','주택 및 지역사회 시설','여가·문화·종교','사회정책'];colors=['#bd4448','#444444','#377EB8','#009E73','#9467bd','#b58a18'];markers=['o','s','^','D','v','P'];gn={'Korea':'한국','Japan':'일본','Nordic':'북유럽형','Continental':'대륙유럽형','Liberal':'자유주의형','Southern':'남유럽형'}
plt.rcParams.update({'font.family':'AppleGothic','axes.unicode_minus':False,'font.size':11,'axes.titlesize':14,'axes.spines.top':False,'axes.spines.right':False,'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'welfare-domain-panels-20261213','savefig.facecolor':'white'})
fig,axs=plt.subplots(4,2,figsize=(11.5,14.4),sharex=True);fig.subplots_adjust(top=.89,bottom=.10,left=.09,right=.98,hspace=.43,wspace=.23)
for ax,k,name in zip(axs.flat,K,names):
 q=d[d.category.eq(k)];upper=max(q[q.countries.gt(1)].hi.max(),q[q.countries.eq(1)].mean_count.max())*1.12
 ax.axvspan(2025.5,2026.3,color='#f5f5f5',zorder=0);ax.axvline(2022.5,color='#bbbbbb',lw=.7,ls=':',zorder=0)
 for (group,members),clr,mk in zip(groups.items(),colors,markers):
  z=q[q.group.eq(group)].sort_values('year');n=len(members)
  if n>1:ax.fill_between(z.year,z.lo,z.hi,color=clr,alpha=.075,lw=0,zorder=1)
  ax.plot(z.year,z.mean_count,color=clr,lw=2 if group=='Korea' else 1.5,marker=mk,ms=4 if group=='Korea' else 3.4,zorder=5 if group=='Korea' else 3)
 ax.set_title(k+' '+name,loc='left',pad=9);ax.set_ylim(0,upper);ax.set_xlim(2018.8,2026.3);ax.set_xticks(range(2019,2027));ax.tick_params(labelbottom=True,labelsize=9);ax.set_xlabel('연도');ax.set_ylabel('문헌 수(건)');ax.yaxis.set_major_locator(MaxNLocator(nbins=5,integer=True));ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'));ax.grid(axis='y',color='#e7e7e7',lw=.5);ax.set_axisbelow(True)
handles=[Line2D([],[],color=c,marker=m,lw=1.65,label=gn[g]+(f' ({len(ms)}개국 평균)' if len(ms)>1 else '')) for (g,ms),c,m in zip(groups.items(),colors,markers)]
fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.53,.98),ncol=3,frameon=False,fontsize=10.2,columnspacing=1.7,labelspacing=1.2)
fig.text(.09,.057,'각 패널은 정부 기능 한 분야, 각 선은 비교 집단. 한국·일본은 실제 건수, 복수 국가 집단은 국가 평균.',fontsize=9,color='#555555')
fig.text(.09,.035,'띠는 복수 국가 집단 평균의 보정 전 95% 공유 군집 부트스트랩 구간. 2026년은 부분연도.',fontsize=9,color='#555555')
fig.text(.09,.013,'연결 가중치가 0보다 큰 문헌을 1건으로 집계. 다중 분야 연결 허용. 분야별 세로축 범위가 다름.',fontsize=9,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(a.output/f'annual_government_welfare_counts.{ext}',dpi=260)
plt.close(fig)
