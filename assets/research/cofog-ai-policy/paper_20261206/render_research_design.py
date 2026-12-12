"""Six-stage, noncausal research framework; no new estimates."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
plt.rcParams.update({'svg.fonttype':'none','pdf.fonttype':42,'svg.hashsalt':'cofog-display-20261206'})
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch

def main(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 fig,ax=plt.subplots(figsize=(11,7));ax.set_xlim(0,11);ax.set_ylim(0,7);ax.axis('off')
 boxes=[(0.5,4.8,'① AI 정책문헌 수집·정제','23개국 · 2019~2026년'),(6,4.8,'② 정책 분류 매핑','정부 기능 8개 · 사회정책 6개 분야'),(6,2.8,'③ 정책 관심도 측정','최종 관측치 70,456개 · 의미 연결 가중치'),(.5,2.8,'④ 국가 간 비교','상대적 정책 관심 격차 · 복지체제별 유사도'),(.5,.8,'⑤ 통계적 검증','공유 군집 부트스트랩 · 다중비교 · 강건성'),(6,.8,'⑥ 정책적 함의 도출','산업 혁신과 사회적 보호의 정책 의제')]
 for i,(x,y,title,sub) in enumerate(boxes):
  ax.add_patch(FancyBboxPatch((x,y),4.5,1.3,boxstyle='round,pad=.05',edgecolor='#444',facecolor='#eee' if i%2==0 else 'white',linewidth=1.1))
  ax.text(x+2.25,y+.85,title,ha='center',va='center',fontsize=13,fontweight='bold');ax.text(x+2.25,y+.38,sub,ha='center',va='center',fontsize=9.7)
 for a,b in [((5.1,5.45),(5.85,5.45)),((8.25,4.65),(8.25,4.2)),((5.85,3.45),(5.1,3.45)),((2.75,2.65),(2.75,2.2)),((5.1,1.45),(5.85,1.45))]:ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=14,color='#333',linewidth=1.1))
 ax.text(.5,.25,'주: 화살표는 측정·집계·분석의 절차이며 인과 경로가 아니다. 2026년은 부분연도다.\n복지체제별 유사도는 별도 정규화한 정책 관심 구성의 비교이며 주 분석과 분모가 다르다.',fontsize=9,color='#555',va='center')
 fig.tight_layout()
 for ext in ['png','svg','pdf']:fig.savefig(out/f'00_research_design.{ext}',dpi=240,bbox_inches='tight',metadata={'Date':None} if ext=='svg' else {'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
 plt.close(fig)
if __name__=='__main__':
 import argparse
 from matplotlib import font_manager
 plt.rcParams['font.family']=['Apple SD Gothic Neo','DejaVu Sans'];p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);a=p.parse_args();main(a.output)
