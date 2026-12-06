"""Non-causal research procedure diagram, generated from the fixed protocol."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
from matplotlib import font_manager

def main(out):
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 family=next(f for f in ['Apple SD Gothic Neo','Noto Sans CJK KR','NanumGothic','AppleGothic'] if any(x.name==f for x in font_manager.fontManager.ttflist))
 plt.rcParams.update({'font.family':[family,'DejaVu Sans'],'svg.fonttype':'none','svg.hashsalt':'cofog-design-direct-20261206','pdf.fonttype':42})
 fig,ax=plt.subplots(figsize=(12,11));ax.set_xlim(0,12);ax.set_ylim(0,11);ax.axis('off')
 def box(x,y,w,h,label,gray=False):
  ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.08,rounding_size=.04',facecolor='#eeeeee' if gray else 'white',edgecolor='#333',lw=1));ax.text(x,y,label,ha='center',va='center',fontsize=12,linespacing=1.6)
 def arrow(a,b):ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=13,lw=1,color='#333',connectionstyle='arc3'))
 x=4.0;ys=[10,8.45,6.9,5.35,3.8,2.25]
 labels=['여러 출처의 AI·디지털 정책 문헌 정리\n23개국 · 문서×국가×연도 73,651행\n전기 2019~2022년 · 후기 2023~2026년','다층 목적 기반 의미 매핑\nCOFOG 기반 정부 기능(C10 포함) · K01~K06\n문서 식별자 보존 · 비배타적 연결 가중치','정책 관심의 조작적 측정\n공통 완결 70,456개 정책·문서 기간 단위\n연구질문 1: 정부 기능 구성비 S\n연구질문 2: 전체 문헌 기준 정책 관심도 I','국가별 동일 가중치 국제비교\n한국−22개국의 상대적 정책 관심 격차 G(%p)\n후기−전기 변화 ΔG','통계적 불확실성 및 해석 범위\n공유 문서·정책 군집 부트스트랩 2,000회\n95% 신뢰구간 · 다중비교 보정','정책적 함의\n정책 관심과 사회적 보호 목적의 연결 점검\n정책 성과·예산·인과효과의 직접 측정은 아님']
 for i,(y,label) in enumerate(zip(ys,labels)):
  box(x,y,6.5,1.25 if i==2 else 1.05,label,i in [0,2,5])
  if i:arrow((x,ys[i-1]-.60),(x,y+.60))
 box(10,3.8,3.0,1.6,'강건성 검증\n문헌량·삭제·교란·불일치\n비교 국가 구성·OECD 38개국',True);arrow((7.35,3.8),(8.35,3.8))
 box(10,7.4,3.0,2.0,'연구질문 3: 구성 유사도\n사회정책 6개 분야 정규화\n별도 16,246개 단위\n국가·복지체제와의 거리',False);arrow((7.35,8.45),(8.35,7.7))
 ax.text(.65,.75,'실선 화살표는 분석 논리와 절차이며 인과 경로가 아니다. 별도의 정책 실행 활성화지수는 사용하지 않는다.\n2026년은 부분연도다. 복지체제 정책 관심 구성은 주 분석과 목적·분모·표본이 다르다.',ha='left',va='center',fontsize=11,color='#444',linespacing=1.7)
 fig.tight_layout()
 for ext in ['png','pdf','svg']:fig.savefig(out/f'00_research_design.{ext}',dpi=220,bbox_inches='tight',metadata={'Date':None} if ext=='svg' else {'CreationDate':None,'ModDate':None} if ext=='pdf' else None)
 f=out/'00_research_design.svg';f.write_text('\n'.join(x.rstrip() for x in f.read_text().splitlines())+'\n');plt.close(fig)
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);main(p.parse_args().output)
