from pathlib import Path
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter
import pandas as pd
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'main_results.csv'
if not DATA.exists():DATA=ROOT.parent/'data/main_results.csv'
OUT=ROOT
fm.fontManager.addfont('/System/Library/Fonts/Supplemental/AppleGothic.ttf')
plt.rcParams.update({'font.family':['AppleGothic','Arial'],'font.size':11,'axes.unicode_minus':False,'pdf.fonttype':42,'svg.fonttype':'none','axes.linewidth':.7})
m=pd.read_csv(DATA);q=m.query("metric=='whole_corpus_attention' and category.str.startswith('K')");post=q.query("period=='P2'").sort_values('gap',ascending=False);pre=q.query("period=='P1'").set_index('category')
labels={'K01':'사회보장','K02':'보건','K03':'고용','K04':'돌봄','K05':'교육','K06':'주택'}
fig,ax=plt.subplots(figsize=(9.2,4.8));fig.subplots_adjust(left=.13,right=.98,top=.78,bottom=.18)
for y,(_,r) in enumerate(post.iterrows()):
 c='#31669b' if r.hi<0 else '#b64342' if r.lo>0 else '#80858b'
 ax.hlines(y,r.lo,r.hi,color=c,lw=1.6,zorder=3)
 ax.plot(r.gap,y,'o',ms=6,color=c,zorder=5)
 ax.plot(pre.loc[r.category,'gap'],y,'D',ms=6.4,mfc='white',mec='#999da1',mew=1.2,zorder=4)
ax.set_yticks(range(6),[labels[k] for k in post.category]);ax.set_ylim(5.5,-.5);ax.set_xlim(-1.9,1.06);ax.set_xticks([-1.5,-1,-.5,0,.5,1]);ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:f'{x:g}'))
ax.axvline(0,c='#565b60',lw=.9,zorder=2);ax.grid(axis='x',color='#e7e9ec',lw=.6);ax.tick_params(axis='y',length=0,pad=10);ax.tick_params(axis='x',length=3,width=.7,pad=6)
for k in ['top','right','left']:ax.spines[k].set_visible(False)
ax.spines['bottom'].set_color('#9da2a6');ax.set_xlabel('한국 − 비교 10개국 동일 가중 평균',labelpad=12)
fig.text(.98,.97,'(단위: %p)',ha='right',va='top',fontsize=10,color='#444')
handles=[Line2D([],[],marker='D',mfc='white',mec='#999da1',mew=1.2,linestyle='none',label='전기 2019~2022'),Line2D([],[],marker='o',color='#80858b',lw=1.6,label='후기 2023~2026 · 95% 구간')]
fig.legend(handles=handles,loc='upper center',bbox_to_anchor=(.55,.94),ncol=2,frameon=False,handlelength=2,columnspacing=2,fontsize=10)
for ext in ['png','pdf','svg']:fig.savefig(OUT/f'figure_06.{ext}',dpi=400,facecolor='white')
plt.close(fig)
