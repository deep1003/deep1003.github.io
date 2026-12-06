"""Regenerate all seven paper figures from public aggregate CSVs only."""
import argparse,json
from pathlib import Path
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter, FuncFormatter
import re
plt.rcParams["svg.hashsalt"]="cofog-display-20261206"
def format_axes(fig):
 from matplotlib.ticker import ScalarFormatter
 for ax in fig.axes:
  if isinstance(ax.xaxis.get_major_formatter(),ScalarFormatter):ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.3f}".rstrip("0").rstrip(".") if abs(x) > 1e-12 else "0"))
  if isinstance(ax.yaxis.get_major_formatter(),ScalarFormatter):ax.yaxis.set_major_formatter(FuncFormatter(lambda x, pos: f"{x:,.3f}".rstrip("0").rstrip(".") if abs(x) > 1e-12 else "0"))
C=['C01','C02','C03','C04','C05','C06','C08','C10'];K=[f'K{i:02}' for i in range(1,7)]
COLORS=['#3775BA','#B64342','#357A63','#89528E']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'legend.frameon':False,'svg.fonttype':'none','pdf.fonttype':42,'savefig.facecolor':'white'})
from matplotlib import font_manager
from matplotlib.ft2font import FT2Font
KIM_LABELS=dict(zip(K,['사회보장','보건','고용','돌봄','교육','주택']))
def display_signed(v):
 return '0.00' if abs(v)<.005 else f'{v:+.2f}'

def contrast_text(rgba):
 rgb=np.asarray(rgba[:3]);linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4);lum=float(linear@np.array([.2126,.7152,.0722]));return '#000000' if (lum+.05)/.05>=1.05/(lum+.05) else '#ffffff'

def korean_font():
 for family in ['Apple SD Gothic Neo','Noto Sans CJK KR','Noto Sans KR','NanumGothic','AppleGothic']:
  try:
   path=font_manager.findfont(family,fallback_to_default=False)
   if all(ord(c) in FT2Font(path).get_charmap() for c in '사회보장보건고용돌봄교육주택'):
    return family
  except ValueError:pass
 raise RuntimeError('Install a Korean-capable font: Noto Sans CJK KR or NanumGothic.')
plt.rcParams['font.family']=[korean_font(),'DejaVu Sans']

REGIME_LABELS={'Nordic':'북유럽형','Continental':'대륙형','Liberal':'자유주의형','Southern':'남유럽형','Japan':'일본'}
def test_label(t):
 if t in REGIME_LABELS:return REGIME_LABELS[t]
 if t=='baseline':return '기준 분석'
 if t.startswith('drop_'):return '무작위 삭제 '+f'{100*float(t[5:]):g}%'
 if t.startswith('sigma_'):return '강도 교란 표준편차 '+f'{float(t[6:]):.2f}'
 if t.startswith('disagreement_ge_'):return '판독 차이 ≥'+f'{float(t[16:]):.2f}'+' 제외'
 return t

def main(assets,figs):
 global C,K
 figs.mkdir(parents=True,exist_ok=True)
 ens={x['category_id']:x['name_ko'] for x in json.loads((assets/'CATEGORY_CODEBOOK_FINAL.json').read_text())};ens.update(KIM_LABELS)
 m=pd.read_csv(assets/'main_results.csv');C=m.query("metric=='functional_composition' and period=='P2'").sort_values(['gap','category']).category.tolist();K=m.query("metric=='whole_corpus_attention' and period=='P2' and category.str.startswith('K')").sort_values(['gap','category']).category.tolist();cm=pd.read_csv(assets/'country_metrics.csv');balance=assets;noise=pd.read_csv(assets/'robustness_results.csv');w=pd.read_csv(assets/'welfare_similarity.csv')
 manifest=[];geometry=[]
 def save(fig,name,inputs):
  note = ('거리가 작을수록 구성이 유사함. 후기 RMSE 오름차순 공통 정렬. 2026년은 부분연도.\n전기: 점추정만 표시. 후기: 95% 공유 군집 구간. 전후기 전체 구간은 표 4 참조.' if name=='06_welfare_similarity' else '표본 균형 진단의 분위수 구간이며 주 분석 신뢰구간과 다름.\n한국−비교 국가 평균. 비교 국가보다 낮으면 상대적 정책 공백, 높으면 상대적 정책 집중. 2026년은 부분연도.' if name=='04_balanced_sampling' else '한국−비교 국가 평균. 비교 국가보다 낮으면 상대적 정책 공백, 높으면 상대적 정책 집중. 국가별 동일 가중치. 2026년은 부분연도.\n가중치는 정책 문헌의 분야별 연결 강도를 나타냄.')
  if name in ['01_function_gaps','03_direct_attention']:note+='\n전기: 점추정만 표시. 후기: 95% 공유 군집 구간. 전기의 신뢰구간은 표 3 참조.'
  format_axes(fig)
  fig.text(.01,.012,note,fontsize=8,color='#555')
  fig.tight_layout(rect=(0,.075,1,.87 if name=='06_welfare_similarity' else .96))
  for ext in ['png','svg','pdf']:fig.savefig(figs/f'{name}.{ext}',dpi=220,bbox_inches='tight')
  for svg in figs.glob(name+'.svg'):svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
  from matplotlib.collections import PathCollection,LineCollection
  if name in ['01_function_gaps','02_social_composition','03_direct_attention','06_welfare_similarity']:
   axes_geometry=[]
   for ax in fig.axes:
    axes_geometry.append(dict(points=[dict(label=c.get_label(),xy=c.get_offsets().tolist(),face=c.get_facecolors().tolist(),edge=c.get_edgecolors().tolist(),marker_vertices=c.get_paths()[0].vertices.tolist()) for c in ax.collections if isinstance(c,PathCollection)],intervals=[c.get_segments() for c in ax.collections if isinstance(c,LineCollection)]))
   geometry.append(dict(figure=name,axes=axes_geometry))
  plt.close(fig);manifest.append(dict(figure=name,inputs=inputs,stylistic_reference='https://github.com/ChenLiu-1996/figures4papers/tree/main/figure_ImmunoStruct',adaptation='own code; restrained palette, open spines, horizontal interval markers, vector export'))
 def gapplot(metric,cats,name,title):
  fig,ax=plt.subplots(figsize=(11,6.5));yy=np.arange(len(cats))
  for j,t in enumerate(['P1','P2']):
   q=m[(m.metric==metric)&(m.period==t)].set_index('category').loc[cats];pos=yy
   if j==1:ax.hlines(pos,q.lo,q.hi,color='#B64342',lw=1.4,alpha=.9,zorder=3)
   ax.scatter(q.gap,pos,facecolors=['white','#B64342'][j],edgecolors=['#808080','#8F2F30'][j],linewidths=[1.5,.8][j],marker=['D','o'][j],label=['전기(2019~2022년)','후기(2023~2026년)'][j],s=[55,36][j],zorder=4+j)
  ax.axvline(0,color='#333',lw=.9);ax.set_yticks(yy,[f'{k} {ens[k]}' for k in cats]);ax.invert_yaxis();ax.set_xlabel('한국−비교 국가 평균(%p)');ax.set_title(title,loc='left',weight='bold',pad=42);ax.grid(axis='x',alpha=.15);ax.legend(loc='lower center',bbox_to_anchor=(.5,1.02),ncol=2,fontsize=10);save(fig,name,['main_results.csv'])
 gapplot('functional_composition',C,'01_function_gaps','정부 기능 구성비의 상대적 격차와 95% 신뢰구간')
 gapplot('whole_corpus_attention',K,'03_direct_attention','전체 문헌 기준 정책 관심도의 상대적 격차와 95% 신뢰구간')
 # Strict reference for n30; legacy n95 uses available-country means and is labelled.
 fig,axes=plt.subplots(1,2,figsize=(14,6),sharey=True)
 configs=[('balanced_results.csv','표본 수 95, 비복원 추출(22개 비교 국가 고정)'),('balanced_results_n30_all22.csv','표본 수 30, 비복원 추출(22개 비교 국가 고정)'),('balanced_results_n30_bootstrap_all22.csv','표본 수 30, 복원 추출(22개 비교 국가 고정)')]
 for ax,t in zip(axes,['P1','P2']):
  for j,(f,label) in enumerate(configs):
   q=pd.read_csv(balance/f).query("metric=='whole_corpus_attention' and period==@t and category.str.startswith('K')").set_index('category').loc[K];y=np.arange(6)+(j-1)*.18
   ax.hlines(y,q.lo,q.hi,color=COLORS[j],lw=1);ax.scatter(q.mean_gap,y,color=COLORS[j],s=28,label=label)
  ax.axvline(0,color='#444',lw=.8);ax.set_yticks(range(6),[k+' '+KIM_LABELS[k] for k in K]);ax.set_xlabel('한국−비교 국가 평균(%p)');ax.set_title({'P1':'전기(2019~2022년)','P2':'후기(2023~2026년)'}[t]);ax.grid(axis='x',alpha=.12)
 axes[0].invert_yaxis()
 fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.55,1.03),fontsize=9,ncol=1);save(fig,'04_balanced_sampling',[f for f,_ in configs])
 tests=['baseline','drop_0.05','drop_0.1','drop_0.2','sigma_0.05','sigma_0.1','sigma_0.2','disagreement_ge_0.25','disagreement_ge_0.5','disagreement_ge_0.75','Nordic','Continental','Liberal','Southern','Japan']
 fig,ax=plt.subplots(figsize=(11,8));mat=noise.query("metric=='whole_corpus_attention' and period=='P2' and category.str.startswith('K')").pivot(index='test',columns='category',values='mean').loc[tests,K];lim=float(abs(mat).max().max());im=ax.imshow(mat,cmap='RdBu',vmin=-lim,vmax=lim,aspect='auto');ax.set_yticks(range(len(tests)),[test_label(t) for t in tests]);ax.set_xticks(range(6),[k+' '+KIM_LABELS[k] for k in K]);ax.set_title('후기 정책 관심도 강건성 검증: 모든 조건',loc='left',weight='bold')
 for i in range(len(tests)):
  for j in range(6):ax.text(j,i,display_signed(mat.iloc[i,j]),ha='center',va='center',fontsize=9,color='white' if abs(mat.iloc[i,j])>.6*lim else '#111')
 fig.colorbar(im,ax=ax,label='한국−비교 국가 평균(%p)',shrink=.7);save(fig,'05_robustness',['robustness_results.csv'])
 fig,axes=plt.subplots(1,2,figsize=(13,6))
 for ax,metric,label in zip(axes,['RMSE_pp','JS_distance'],['정책 관심 구성의 거리(RMSE, %p)','옌센·섀넌 거리(밑 2)']):
  q=w.query("scheme=='EastAsian_adaptation' and metric==@metric");groups=w.query("scheme=='EastAsian_adaptation' and metric=='RMSE_pp' and period=='P2'").sort_values(['point','group'])['group'].tolist()
  for j,t in enumerate(['P1','P2']):
   z=q[q.period==t].set_index('group').loc[groups];y=np.arange(5)
   if j==1:ax.hlines(y,z.lo,z.hi,color='#B64342',lw=1.4,alpha=.9,zorder=3)
   ax.scatter(z.point,y,facecolors=['white','#B64342'][j],edgecolors=['#808080','#8F2F30'][j],linewidths=[1.5,.8][j],marker=['D','o'][j],label=['전기(2019~2022년)','후기(2023~2026년)'][j],s=[55,36][j],zorder=4+j)
  ax.set_yticks(range(5),[REGIME_LABELS[g] for g in groups]);ax.invert_yaxis();ax.set_xlabel(label);ax.set_xlim(left=0);ax.grid(axis='x',alpha=.15)
 fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.94),ncol=2,fontsize=10)
 fig.suptitle('한국과 복지체제별 정책 관심 구성의 거리',weight='bold');save(fig,'06_welfare_similarity',['welfare_similarity.csv'])
 # All 23 national profiles, both periods, visible without pooling.
 fig,axes=plt.subplots(1,2,figsize=(14,10),sharey=True)
 for ax,t in zip(axes,['P1','P2']):
  q=pd.read_csv(assets/'COUNTRY_WELFARE_PROFILES.csv').query('period==@t').pivot(index='country',columns='category',values='share').sort_index()[K];im=ax.imshow(q,cmap='Blues',vmin=0,vmax=100,aspect='auto');ax.set_yticks(range(len(q)),q.index);ax.set_xticks(range(6),[k+' '+KIM_LABELS[k] for k in K]);ax.set_title({'P1':'전기(2019~2022년)','P2':'후기(2023~2026년)'}[t]);
  for i,c in enumerate(q.index):
   for j in range(6):ax.text(j,i,f'{q.iloc[i,j]:.2f}',ha='center',va='center',fontsize=10.5,color=contrast_text(im.cmap(im.norm(q.iloc[i,j]))))
 fig.colorbar(im,ax=axes.ravel().tolist(),label='복지체제 비교용 사회정책 분야별 정책 관심 구성(%)',shrink=.6,fraction=.02,pad=.03);format_axes(fig);fig.subplots_adjust(wspace=.15,right=.88,bottom=.13);fig.savefig(figs/'07_country_profiles.png',dpi=220,bbox_inches='tight');fig.savefig(figs/'07_country_profiles.pdf',bbox_inches='tight');fig.savefig(figs/'07_country_profiles.svg',bbox_inches='tight',metadata={'Date':None});svg=figs/'07_country_profiles.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n');plt.close(fig);manifest.append(dict(figure='07_country_profiles',inputs=['COUNTRY_WELFARE_PROFILES.csv']))
 from render_research_design import main as render_design
 render_design(figs)
 manifest.append(dict(figure='00_research_design',inputs=['PROCEDURE_KO.md'],non_causal=True))
 (assets/'figure_manifest.json').write_text(json.dumps(manifest,indent=2))
 (figs/'DISPLAY_GEOMETRY.json').write_text(json.dumps(geometry,default=lambda x:x.tolist(),indent=2))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--data',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.data,a.output)
