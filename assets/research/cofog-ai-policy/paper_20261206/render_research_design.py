"""Render the six-box measurement and comparison framework, not a causal model."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

def main(out):
 out.mkdir(parents=True,exist_ok=True)
 path='/System/Library/Fonts/AppleSDGothicNeo.ttc'
 font_manager.fontManager.addfont(path)
 plt.rcParams.update({'font.family':font_manager.FontProperties(fname=path).get_name(),'axes.unicode_minus':False,'svg.fonttype':'none'})
 fig,ax=plt.subplots(figsize=(11,9.5));ax.set(xlim=(0,12),ylim=(0,11));ax.axis('off')
 boxes=[(6,10,9.6,1.1,'① 국가별 AI 정책 문헌 통합 자료 구축\n23개국 · 2019~2026년 · 최종 70,456개 단위'),(6,8.1,9.6,1.1,'② 정책분류 및 정책 관심도 측정\nCOFOG 재구성 · 사회정책 6개 분야 · 연결 가중치'),(3.1,5.9,5.0,1.3,'③ 상대적 정책 관심 격차 분석\n한국−비교 국가 · 전후 변화'),(8.9,5.9,5.0,1.3,'④ 복지체제별 구성 유사도 분석\n정규화한 정책 관심 구성의 별도 비교'),(6,3.7,9.6,1.1,'⑤ 통계적 검증\n공유 군집 부트스트랩 · 다중비교 · 강건성'),(6,1.8,9.6,1.1,'⑥ 정책적 함의\n산업 혁신과 사회적 보호의 정책 목적 연결')]
 for i,(x,y,w,h,t) in enumerate(boxes):
  ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.06,rounding_size=.04',facecolor='#eeeeee' if i in [0,4,5] else 'white',edgecolor='#333',lw=1))
  ax.text(x,y,t,ha='center',va='center',fontsize=11.5,linespacing=1.65)
 for start,end in [((6,9.35),(6,8.75)),((4.5,7.45),(3.1,6.65)),((7.5,7.45),(8.9,6.65)),((3.1,5.15),(4.5,4.35)),((8.9,5.15),(7.5,4.35)),((6,3.05),(6,2.45))]:
  ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=12,lw=1,color='#333'))
 ax.text(.6,.45,'연결선은 측정·집계·비교 절차를 나타내며 인과 경로가 아니다. 분모와 표본의 구분은 본문·그림 주에 제시하였다.',ha='left',va='center',fontsize=9,color='#444')
 fig.tight_layout()
 for ext in ['png','pdf','svg']:
  fig.savefig(out/f'00_research_design.{ext}',dpi=220,bbox_inches='tight',metadata={'Date':None} if ext=='svg' else {'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
 f=out/'00_research_design.svg';f.write_text('\n'.join(x.rstrip() for x in f.read_text().splitlines())+'\n');plt.close(fig)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
