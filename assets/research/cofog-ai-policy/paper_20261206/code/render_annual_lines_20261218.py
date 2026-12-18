"""Figure 2 (total AI policy documents) and figure 5 (six social policy domains), 2026-12-18 user request.
Lines: Korea, 22-country mean (+95% band), G20 mean (in-sample members excl. Korea), Liberal regime mean (6 countries),
individual comparison countries including the USA. The y axis is capped from the non-USA series; USA values above the cap
are clipped and marked at the top edge with their values. No EU, OECD or G7 lines. Public aggregates only."""
from pathlib import Path
import json,numpy as np,pandas as pd,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import ticker
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
P=Path(__file__).resolve().parents[1];R=P.parent
plt.rcParams.update({'font.family':'AppleGothic','axes.unicode_minus':False,'font.size':11,'axes.titlesize':14,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#555555','pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'cofog-annual-lines-20261218','savefig.facecolor':'white'})
C={'korea':'#bd4448','ref':'#444444','g20':'#5b8fc7','lib':'#2e8b57','usa':'#8c8c8c','country':'#c8c8c8'}
years=list(range(2019,2027));K=[f'K{i:02}' for i in range(1,7)];KL=['사회보장','보건','고용','돌봄','교육','주택']
cp=pd.read_csv(R/'annual_20261213'/'COUNTRY_YEAR_AGGREGATES.csv').set_index(['country','year'])
ref22=json.loads((P/'data'/'annual_group_membership.json').read_text())['reference22']
LIB=json.loads((P/'data'/'annual_welfare'/'GROUPS.json').read_text())['Liberal']
G20_ALL=['ARG','AUS','BRA','CAN','CHN','FRA','DEU','IND','IDN','ITA','JPN','KOR','MEX','RUS','SAU','ZAF','TUR','GBR','USA']
G20=sorted(set(G20_ALL)&set(ref22))
assert len(ref22)==22 and G20==['AUS','CAN','DEU','FRA','GBR','ITA','JPN','USA'] and LIB==['AUS','CAN','GBR','IRL','NZL','USA']
tot=pd.read_csv(R/'annual_20261213'/'ANNUAL_TOTAL_COUNTS.csv');lev=pd.read_csv(R/'annual_20261213'/'ANNUAL_LEVELS.csv')
SRC=[cp]
def series(col,members):return np.array([SRC[0].loc[[(c,y) for c in members],col].mean() for y in years])
def ser1(col,c):return np.array([SRC[0].loc[(c,y),col] for y in years],float)
out=[]
def panel(ax,col,kr,mean,lo,hi,label_fs):
 ax.axvspan(2025.5,2026.3,color='#f2f2f2',zorder=0);ax.axvline(2022.5,color='#999999',ls=':',lw=.8,zorder=0)
 others=[c for c in ref22 if c!='USA']
 for c in others:ax.plot(years,ser1(col,c),color=C['country'],alpha=.45,lw=.7,zorder=1)
 g20=series(col,G20);lib=series(col,LIB);usa=ser1(col,'USA')
 top=max(np.max(kr),np.max(hi),g20.max(),max(ser1(col,c).max() for c in others))*1.15
 ax.fill_between(years,lo,hi,color=C['ref'],alpha=.13,lw=0,zorder=3)
 ax.plot(years,np.minimum(usa,top*1.5),color=C['usa'],lw=1.1,ls='-',zorder=2,clip_on=True)
 for y,v in zip(years,usa):
  if v>top:
   ax.plot(y,top,marker='^',color=C['usa'],ms=5,clip_on=False,zorder=7)
   ax.annotate(f'{v:,.0f}',(y,top),xytext=(0,5),textcoords='offset points',ha='center',fontsize=label_fs,color='#666666',annotation_clip=False)
 ax.plot(years,g20,color=C['g20'],lw=1.6,zorder=4)
 ax.plot(years,mean,color=C['ref'],lw=1.8,marker='s',ms=3.5,zorder=5)
 ax.plot(years,kr,color=C['korea'],lw=2,marker='o',ms=4,zorder=6)
 ax.set_ylim(0,top);ax.set_xlim(2018.7,2026.45);ax.set_xticks(years);ax.grid(axis='y',color='#e3e3e3',lw=.5);ax.set_axisbelow(True)
 ax.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
 out.append(dict(series=col,**{f'{y}':None for y in []}))
 return g20,lib,usa

def topof(col,kr,hi):
 others=[c for c in ref22 if c!='USA']
 return max(np.max(kr),np.max(hi),series(col,G20).max(),max(ser1(col,c).max() for c in others))*1.15
def bpanel(fig,ss,col,kr,mean,lo,hi,fs,title):
 """Broken y axis as in figure 2: lower 80% common scale, upper 20% the USA line, // marks at the break."""
 usa=ser1(col,'USA');top=topof(col,kr,hi)
 if usa.max()<=top:
  ax=fig.add_subplot(ss);r=panel(ax,col,kr,mean,lo,hi,fs);ax.set_title(title,loc='left',pad=8);return ax,r
 sub=ss.subgridspec(2,1,height_ratios=[1,4],hspace=.1);axu=fig.add_subplot(sub[0]);ax=fig.add_subplot(sub[1],sharex=axu)
 r=panel(ax,col,kr,mean,lo,hi,fs)
 for t in list(ax.texts):t.remove()
 for l in [l for l in ax.lines if l.get_marker()=='^' or (l.get_color()==C['usa'] and l.get_linewidth()==1.1)]:l.remove()
 axu.axvspan(2025.5,2026.3,color='#f2f2f2',zorder=0);axu.axvline(2022.5,color='#999999',ls=':',lw=.8,zorder=0)
 axu.plot(years,usa,color=C['usa'],lw=1.3,marker='o',ms=2.6,zorder=3)
 for y,v in zip(years,usa):
  axu.annotate(f'{v:,.0f}',(y,v),xytext=(0,4),textcoords='offset points',ha='center',fontsize=fs-.5,color='#555555')
 axu.set_ylim(usa.min()*0.7,usa.max()*1.35);axu.yaxis.set_major_locator(ticker.MaxNLocator(nbins=2,integer=True));axu.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
 axu.spines['bottom'].set_visible(False);axu.tick_params(axis='x',bottom=False,labelbottom=False);axu.tick_params(axis='y',labelsize=8);axu.grid(axis='y',color='#e3e3e3',lw=.5)
 d=.012
 axu.plot((-d,+d),(-d*4,+d*4),transform=axu.transAxes,color='#555555',clip_on=False,lw=1)
 ax.plot((-d,+d),(1-d,1+d),transform=ax.transAxes,color='#555555',clip_on=False,lw=1)
 axu.set_title(title,loc='left',pad=8);return ax,r
def handles():
 return [Line2D([],[],color=C['korea'],marker='o',lw=2,label='한국'),Line2D([],[],color=C['ref'],marker='s',lw=1.8,label='22개 비교국 평균'),Patch(facecolor=C['ref'],alpha=.13,label='22개국 평균의 95% 신뢰구간'),Line2D([],[],color=C['g20'],lw=1.6,label='G20 평균(표본 내 8개국)'),Line2D([],[],color=C['usa'],lw=1.3,marker='o',ms=2.6,label='미국(상단 분리 축)'),Line2D([],[],color=C['country'],alpha=.7,lw=.7,label='개별 비교국')]
NOTE1='평균은 국가 동일 가중. G20은 표본 내 회원국 8개국(호주·캐나다·독일·프랑스·영국·이탈리아·일본·미국).'
NOTE2='세로축은 미국을 뺀 선의 최댓값에 맞춤. 미국이 그 위로 넘는 연도는 상단 ▲와 실제 값으로 표시. 띠는 22개국 평균의 보정 전 95% 군집 부트스트랩 구간. 2026년은 부분연도.'
rows=[]
# Figure 2: broken y axis. Lower panel (80% of height) keeps the common scale; upper panel (20%) shows the USA line.
fig=plt.figure(figsize=(11,6.6));gs=fig.add_gridspec(2,1,height_ratios=[1,4],hspace=.06);fig.subplots_adjust(top=.80,bottom=.24,left=.09,right=.98)
axu=fig.add_subplot(gs[0]);ax=fig.add_subplot(gs[1],sharex=axu)
g20,lib,usa=panel(ax,'documents',tot.korea_documents.values,tot.reference_mean_documents.values,tot.reference_ci_low.values,tot.reference_ci_high.values,8.5)
for ln in list(ax.texts):ln.remove()
for ln in [l for l in ax.lines if l.get_marker()=='^']:ln.remove()
top=ax.get_ylim()[1]
axu.axvspan(2025.5,2026.3,color='#f2f2f2',zorder=0);axu.axvline(2022.5,color='#999999',ls=':',lw=.8,zorder=0)
axu.plot(years,usa,color=C['usa'],lw=1.4,marker='o',ms=3,zorder=3)
for y,v in zip(years,usa):axu.annotate(f'{v:,.0f}',(y,v),xytext=(0,6),textcoords='offset points',ha='center',fontsize=8.5,color='#555555')
lo_u=np.floor(usa.min()*0.8/500)*500;axu.set_ylim(lo_u,usa.max()*1.18);axu.yaxis.set_major_locator(ticker.MaxNLocator(nbins=2,integer=True));axu.yaxis.set_major_formatter(ticker.StrMethodFormatter('{x:,.0f}'))
axu.spines['bottom'].set_visible(False);axu.tick_params(axis='x',bottom=False,labelbottom=False);axu.grid(axis='y',color='#e3e3e3',lw=.5)
axu.text(2018.75,usa.max()*1.12,'미국',fontsize=9.5,color='#555555',va='center')
d=.006
for yy,axx in [(0,axu),(1,ax)]:
 kw=dict(transform=axx.transAxes,color='#555555',clip_on=False,lw=1)
 y0=0 if axx is axu else 1
 axx.plot((-d,+d),(y0-d*4,y0+d*4),**kw)
ax.set_xlabel('연도');ax.set_ylabel('전체 AI 정책 문헌 수(건)');ax.yaxis.set_label_coords(-.065,.6)
for y,v in zip(years,tot.korea_documents):ax.annotate(f'{v:,}',(y,v),xytext=(0,8),textcoords='offset points',ha='center',fontsize=9,color=C['korea'])
H=handles();H[4]=Line2D([],[],color=C['usa'],lw=1.4,marker='o',ms=3,label='미국(상단 분리 축)')
fig.legend(handles=H,loc='upper center',bbox_to_anchor=(.53,.985),ncol=3,frameon=False,fontsize=9.2,handlelength=2.2,columnspacing=1.3,labelspacing=.9)
fig.text(.09,.09,NOTE1,fontsize=8.6,color='#555555');fig.text(.09,.045,'세로축은 분리 축. 아래 80%는 미국을 뺀 선의 범위, 위 20%는 미국 값 범위를 다른 눈금으로 표시. 띠는 22개국 평균의 보정 전 95% 군집 부트스트랩 구간. 2026년은 부분연도.',fontsize=8.6,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(R/'annual_20261213'/'figures'/f'annual_total_counts.{ext}',dpi=230)
plt.close(fig)
rows+= [dict(figure='2',series='documents',year=y,korea=k,mean22=m,g20=a,liberal=b,usa=u) for y,k,m,a,b,u in zip(years,tot.korea_documents,tot.reference_mean_documents,g20,lib,usa)]
# Figure 5
fig=plt.figure(figsize=(11.5,12.4));gsx=fig.add_gridspec(3,2,wspace=.2,hspace=.42);fig.subplots_adjust(top=.905,bottom=.12,left=.08,right=.97)
for j in range(6):
 k=K[j];q=lev[lev.category.eq(k)].sort_values('year')
 ax,(g20,lib,usa)=bpanel(fig,gsx[j//2,j%2],f'{k}_count',q.korea_count.values,q.reference_mean_count.values,q.count_lo.values,q.count_hi.values,7.5,f'{k} {KL[j]}')
 ax.tick_params(labelbottom=True,labelsize=9);ax.set_ylabel('문헌 수(건)');ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5,integer=True))
 rows+= [dict(figure='5',series=k,year=y,korea=a,mean22=b,g20=c,liberal=d,usa=e) for y,a,b,c,d,e in zip(years,q.korea_count,q.reference_mean_count,g20,lib,usa)]
fig.legend(handles=handles(),loc='upper center',bbox_to_anchor=(.53,.99),ncol=3,frameon=False,fontsize=9.2,handlelength=2.2,columnspacing=1.3,labelspacing=.9)
fig.text(.08,.06,'연결 가중치가 0보다 큰 문헌을 분야별 1건으로 집계. 분야별 세로축 범위가 다름. '+NOTE1[:NOTE1.index('G20')],fontsize=8.6,color='#555555')
fig.text(.08,.04,NOTE1[NOTE1.index('G20'):],fontsize=8.6,color='#555555');fig.text(.08,.02,'세로축은 분리 축(// 표시). 아래 80%는 미국을 뺀 선의 범위, 위 20%는 미국 값을 다른 눈금으로 표시. 띠는 22개국 평균의 95% 구간. 2026년은 부분연도.',fontsize=8.6,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/f'annual_domain_counts_groups.{ext}',dpi=230)
plt.close(fig)

# Figure 3: eight government functions, same line set as figure 5 (counts from the annual government-function aggregates).
gcp=pd.read_csv(P/'data'/'annual_government'/'COUNTRY_YEAR_COUNTS.csv').set_index(['country','year']);glev=pd.read_csv(P/'data'/'annual_government'/'ANNUAL_LEVELS.csv')
assert all((gcp.loc[('KOR',y)][k]==glev.query('year==@y and category==@k').korea_count.iloc[0]) for y in years for k in ['C01','C10'])
SRC[0]=gcp
CK=['C01','C02','C03','C04','C05','C06','C08','C10'];CN=['일반 공공행정','국방','공공질서 및 안전','경제업무','환경보호','주택 및 지역사회 시설','여가·문화·종교','사회정책']
fig=plt.figure(figsize=(11.5,15.8));gsx=fig.add_gridspec(4,2,wspace=.2,hspace=.42);fig.subplots_adjust(top=.925,bottom=.09,left=.08,right=.97)
for j in range(8):
 k=CK[j];q=glev[glev.category.eq(k)].sort_values('year')
 ax,(g20,_,usa)=bpanel(fig,gsx[j//2,j%2],k,q.korea_count.values,q.reference_mean_count.values,q.count_lo.values,q.count_hi.values,7.5,f'{k} {CN[j]}')
 ax.tick_params(labelbottom=True,labelsize=9);ax.set_ylabel('문헌 수(건)');ax.yaxis.set_major_locator(ticker.MaxNLocator(nbins=5,integer=True))
 rows.extend(dict(figure='3',series=k,year=y,korea=a,mean22=b,g20=c,usa=e) for y,a,b,c,e in zip(years,q.korea_count,q.reference_mean_count,g20,usa))
fig.legend(handles=handles(),loc='upper center',bbox_to_anchor=(.53,.99),ncol=3,frameon=False,fontsize=9.2,handlelength=2.2,columnspacing=1.3,labelspacing=.9)
fig.text(.08,.045,'연결 가중치가 0보다 큰 문헌을 기능별 1건으로 집계. 기능별 세로축 범위가 다름. 평균은 국가 동일 가중. '+NOTE1[NOTE1.index('G20'):],fontsize=8.6,color='#555555')
fig.text(.08,.028,'세로축은 분리 축(// 표시). 아래 80%는 미국을 뺀 선의 범위, 위 20%는 미국 값을 다른 눈금으로 표시. 띠는 22개국 평균의 95% 구간. 2026년은 부분연도.',fontsize=8.6,color='#555555')
for ext in ['png','pdf','svg']:fig.savefig(P/'figures'/f'annual_government_function_lines.{ext}',dpi=230)
plt.close(fig);SRC[0]=cp
pd.DataFrame(rows).to_csv(P/'data'/'annual_lines_20261218.csv',index=False)
print(pd.DataFrame(rows).query("figure=='2'").round(1).to_string(index=False))
