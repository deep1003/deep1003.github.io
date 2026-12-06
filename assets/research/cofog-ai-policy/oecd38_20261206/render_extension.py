"""Public aggregates only; data-preserving forest plots with same-row period markers."""
from pathlib import Path
import argparse,json,hashlib
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter, FuncFormatter
O=Path(__file__).resolve().parents[1];C=['C01','C02','C03','C04','C05','C06','C08','C10'];K=[f'K{i:02}' for i in range(1,7)]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'svg.fonttype':'none','pdf.fonttype':42,'svg.hashsalt':'cofog-oecd38-20261206','savefig.facecolor':'white'})
from matplotlib import font_manager
from matplotlib.ft2font import FT2Font
KIM_LABELS=dict(zip(K,['사회보장','보건','고용','돌봄','교육','주택']))
def korean_font():
 for family in ['Apple SD Gothic Neo','Noto Sans CJK KR','Noto Sans KR','NanumGothic','AppleGothic']:
  try:
   path=font_manager.findfont(family,fallback_to_default=False)
   if all(ord(c) in FT2Font(path).get_charmap() for c in '사회보장보건고용돌봄교육주택'):
    return family
  except ValueError:pass
 raise RuntimeError('Install a Korean-capable font: Noto Sans CJK KR or NanumGothic.')
plt.rcParams['font.family']=[korean_font(),'DejaVu Sans']

def main(data,out):
 global C,K
 out.mkdir(parents=True,exist_ok=True);a=pd.read_csv(data/'COMPARISON_WITH_MAIN23.csv');C=a.query("metric=='functional_composition' and period=='P2'").sort_values(['gap_welfare23','category'],ascending=[False,True]).category.tolist();K=a.query("metric=='whole_corpus_attention' and period=='P2' and category.str.startswith('K')").sort_values(['gap_welfare23','category'],ascending=[False,True]).category.tolist();names={x['category_id']:x['name_ko'] for x in json.loads(((data/'CATEGORY_CODEBOOK_FINAL.json') if (data/'CATEGORY_CODEBOOK_FINAL.json').exists() else O/'00_spec/CATEGORY_CODEBOOK_FINAL.json').read_text())};names.update(KIM_LABELS);manifest=[]
 for metric,cats,name,title in [('functional_composition',C,'01_oecd_function','정부 기능 구성비'),('whole_corpus_attention',K,'03_oecd_direct','전체 문헌 직접 관심도')]:
  fig,axes=plt.subplots(1,2,figsize=(14,7 if len(cats)<=8 else 10),sharey=True)
  for ax,suffix,label in zip(axes,['welfare23','OECD38'],['주 분석: 23개국(비교국 22개)','확장 분석: 38개국(비교국 37개)']):
   label = ('주 분석: 23개국(비교국 22개)' if suffix=='welfare23' else f'OECD 38개국 대상(유효 비교국 {int(a.query("metric==@metric").reference_countries.iloc[0])}개)')
   y=np.arange(len(cats))
   for j,period in enumerate(['P1','P2']):
    q=a.query('metric==@metric and period==@period').set_index('category').loc[cats]
    colors=np.where((q['p_holm_'+suffix]<.05)&(q['lo_'+suffix]*q['hi_'+suffix]>0),np.where(q['gap_'+suffix]>0,'#B64342','#3775BA'),'#808080')
    if j==1:ax.hlines(y,q['lo_'+suffix],q['hi_'+suffix],color=colors,lw=1.4,alpha=.9,zorder=3)
    ax.scatter(q['gap_'+suffix],y,marker=['D','o'][j],facecolors='white' if j==0 else colors,edgecolors='#808080' if j==0 else colors,linewidths=[1.5,.8][j],s=[55,36][j],label=['전기(2019~2022년)','후기(2023~2026년)'][j],zorder=4+j)
   ax.axvline(0,color='#333',lw=.8);ax.set_yticks(y,[f'{c} {names[c]}' for c in cats]);ax.set_title(label,loc='left',weight='bold');ax.set_xlabel('한국−비교국 평균(%p)');ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.3f}".rstrip("0").rstrip(".") if abs(x) > 1e-12 else "0"));ax.grid(axis='x',alpha=.15);
  axes[0].invert_yaxis();lo=min(ax.get_xlim()[0] for ax in axes);hi=max(ax.get_xlim()[1] for ax in axes)
  for ax in axes:ax.set_xlim(lo,hi)
  fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.955),ncol=2,fontsize=10);fig.suptitle(title,fontsize=14,weight='bold',y=.99);fig.text(.01,.015,'전기 빈 회색 마름모. 후기 Holm p<0.05 및 구간이 0 미포함: 양(+) 적색, 음(−) 청색; 그 외 회색.\n후기만 95% 공유 군집 부트스트랩 구간(2,000회)을 표시하며 전기 구간은 원자료에 보존하였다. 2026년은 부분연도. 음수는 상대적 공백.\n구간은 다중비교 보정 전. 범주 순서는 주 분석 후기 격차 내림차순.',fontsize=8,color='#555');fig.tight_layout(rect=(0,.08,1,.90))
  for ext in ['png','svg','pdf']:fig.savefig(out/f'{name}.{ext}',dpi=220,bbox_inches='tight',metadata={'Date':None} if ext=='svg' else {'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
  for svg in out.glob(name+'.svg'):svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
  plt.close(fig);manifest.append(dict(figure=name,metric=metric,categories=cats,input_sha256=hashlib.sha256((data/'COMPARISON_WITH_MAIN23.csv').read_bytes()).hexdigest(),period_y_offset=[0,0],markers=['D','o'],facecolors=['white','#B64342'],edgecolors=['#808080','#8F2F30'],CI_colors=[None,'#B64342'],stylistic_reference='https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_ImmunoStruct',implementation='own code; open spines and restrained palette; user-defined same-row markers'))
 (out/'FIGURE_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,default=O/'07_analysis');p.add_argument('--output',type=Path,default=O/'10_figures');a=p.parse_args();main(a.data,a.output)
