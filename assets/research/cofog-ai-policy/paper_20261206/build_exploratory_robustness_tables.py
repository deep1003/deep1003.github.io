from pathlib import Path
from bs4 import BeautifulSoup
import pandas as pd,shutil
O=Path(__file__).resolve().parents[1];P=O/'15_direct_attention_revision';A=O/'site_worktree/assets/research/cofog-ai-policy/paper_20261206';F=A.parent/'index.html';s=BeautifulSoup(F.read_text(),'html.parser');K=['K02','K04','K06','K01','K05','K03'];labels={'K01':'사회보장','K02':'보건','K03':'고용','K04':'돌봄','K05':'교육','K06':'주택'};source='출처: “정책문헌 통합자료(v2_4)”, OECD.AI·DPA·Policy Commons·STP, 2026; 저자 분석.'
def table(title,head,rows,notes,source):
 w=s.new_tag('div',attrs={'class':'table-scroll'});w.append(BeautifulSoup(f'<div class="journal-table-heading" aria-hidden="true"><span class="table-caption-title">{title}</span><span class="table-unit">단위는 열 제목·주석에 명시</span></div><table><caption class="accessible-caption"><span class="table-caption-title">{title}</span><span class="table-unit">혼합 단위</span></caption><thead>{head}</thead><tbody></tbody></table>','html.parser'))
 for label,vals in rows:
  tr=s.new_tag('tr');td=s.new_tag('td',attrs={'class':'textual'});td.append(BeautifulSoup(label,'html.parser'));tr.append(td)
  for v in vals:td=s.new_tag('td',attrs={'class':'numeric'});td.string=v;tr.append(td)
  w.tbody.append(tr)
 for i,n in enumerate(notes,1):w.append(BeautifulSoup(f'<p class="table-note"><sup>{i})</sup> {n}</p>','html.parser'))
 w.append(BeautifulSoup('<p class="table-source">'+source+'</p>','html.parser'));return w
w=pd.read_csv(A/'welfare_similarity.csv');groups=['Nordic','Continental','Liberal','Southern','Japan'];names={'Nordic':'북유럽형','Continental':'대륙형','Liberal':'자유주의형','Southern':'남유럽형','Japan':'일본(단독국)'};rows=[]
for metric,label in [('RMSE_pp','패널 A · 제곱근평균제곱오차(RMSE, %p)'),('JS_distance','패널 B · 옌센·섀넌 거리(0~1)')]:
 rows.append((label,['']*4))
 for group in groups:
  z=w.query("scheme=='EastAsian_adaptation' and group==@group and metric==@metric").set_index('period');row=[str(int(z.n_countries.iloc[0]))]
  for t in ['P1','P2','change']:
   q=z.loc[t];row.append(f'{q.point:.2f} [{q.lo:.2f}, {q.hi:.2f}]')
  rows.append((names[group],row))
rows.append(('패널 C · 원 문헌과 같이 일본을 대륙형에 포함한 대안',['']*4))
for metric,label in [('RMSE_pp','대륙형 · RMSE (%p)'),('JS_distance','대륙형 · 옌센·섀넌 거리')]:
 z=w.query("scheme=='Santos_Simoes_Table1' and group=='Continental' and metric==@metric").set_index('period');vals=[str(int(z.n_countries.iloc[0]))]
 for t in ['P1','P2','change']:
  q=z.loc[t];vals.append(f'{q.point:.2f} [{q.lo:.2f}, {q.hi:.2f}]')
 rows.append((label,vals))
head='<tr><th scope="col">비교 참조집단·거리 지표</th><th scope="col">국가 수</th><th scope="col">전기 점추정 [95% 신뢰구간]</th><th scope="col">후기 점추정 [95% 신뢰구간]</th><th scope="col">변화 점추정 [95% 신뢰구간]</th></tr>'
new=table('표 4. 복지체제 참조집단과의 구성 유사도 탐색 분석',head,rows,['별도 사회정책 양성·분류값이 있는 16,246개 관측치의 정규화 프로파일이다. 전체 문헌 직접 관심도 주 분석의 분모와 다르며 내부 구성비 상대격차를 추정한 표가 아니다.','점추정과 보정 전 95% 공유 군집 부트스트랩 구간을 제시하였다. 변화는 후기−전기이며 두 거리는 작을수록 유사하다. 구간은 다중비교 보정 전 탐색적 결과로 유의확률·별표를 사용하지 않았다.','패널 C는 일본을 원 문헌의 대륙형 참조집단에 포함한 대안이며 다른 세 집단은 패널 A·B와 동일하다. 일본 단독국 비교를 다국가 체제 평균과 같은 수준으로 일반화하거나 체제 전환·인과효과로 해석하지 않는다.'],source+' 복지체제 구분은 Santos와 Simões(2021)를 바탕으로 구성.')
s.select_one('#welfare table').parent.replace_with(new)
# Robustness synthesis: all six domains, all configurations, no fabricated uncertainties.
m=pd.read_csv(A/'main_results.csv');noise=pd.read_csv(A/'robustness_results.csv');ext=pd.read_csv(A.parent/'oecd38_20261206/results.csv');r=[]
def add_from(label,frame,mean,lo=None,hi=None,p=None):
 d=frame.set_index('category');vals=[]
 for k in K:
  q=d.loc[k];v=f'{q[mean]:.2f}'
  if lo:v+=f' [{q[lo]:.2f}, {q[hi]:.2f}]'
  if p:v+=f'; p={q[p]:.3f}' if q[p]>=.0005 else '; p<0.001'
  vals.append(v)
 r.append((label,vals))
add_from('주 분석 · 후기',m.query("metric=='whole_corpus_attention' and period=='P2'"),'gap','lo','hi','p_holm')
for file,label in [('balanced_results.csv','95개 비복원'),('balanced_results_n30_all22.csv','30개 비복원'),('balanced_results_n30_bootstrap_all22.csv','30개 복원')]:
 d=pd.read_csv(A/file).query("metric=='whole_corpus_attention' and period=='P2'");add_from(f'<a href="#appendix-1">균형 표본 · {label}</a>',d,'mean_gap','lo','hi')
for test in noise.test.unique():
 if test=='baseline':continue
 label={'drop_0.05':'삭제 5%','drop_0.1':'삭제 10%','drop_0.2':'삭제 20%','sigma_0.05':'강도 교란 표준편차 0.05','sigma_0.1':'강도 교란 표준편차 0.1','sigma_0.2':'강도 교란 표준편차 0.2','Nordic':'비교국 · 북유럽형','Continental':'비교국 · 대륙형','Liberal':'비교국 · 자유주의형','Southern':'비교국 · 남유럽형','Japan':'비교국 · 일본 단독'}.get(test,'판독 차이 ≥'+test.replace('disagreement_ge_','')+' 제외');d=noise.query("metric=='whole_corpus_attention' and period=='P2' and test==@test");diag=test.startswith(('drop_','sigma_'));add_from(f'<a href="#appendix-2">{label}</a>',d,'mean','lo' if diag else None,'hi' if diag else None)
source_sens=pd.read_csv(P/'DIRECT_SOURCE_SENSITIVITY.csv');source_names={'exclude_2026':'2026년 제외','exclude_DPA':'DPA 제외','exclude_PolicyCommons':'Policy Commons 제외','exclude_title_only':'제목만 있는 문헌 제외','source_standardised':'공통 출처 표준화'}
for test,label in source_names.items():add_from(f'<a href="#appendix-3">{label} · 점추정</a>',source_sens.query("period=='P2' and test==@test"),'gap')
add_from('<a href="#oecd38-robustness">OECD 38개국 확장</a>',ext.query("metric=='whole_corpus_attention' and period=='P2'"),'gap','lo','hi','p_holm')
head='<tr><th scope="col">검증 유형·조건</th>'+''.join('<th scope="col">'+k+' '+labels[k]+'<br>격차 (%p)</th>' for k in K)+'</tr>'
summary=table('표 5. 강건성 검증 결과',head,r,['모든 셀은 후기 전체 AI 정책문헌 직접 관심도의 한국−비교국 격차다. 각 조건의 분석 가능한 전체 문헌이 분모이며, 한국을 제외한 국가별 평균에 동일 가중치를 적용한다. 실제 사회정책 양성 문헌만을 분모로 하지 않는다.','주 분석과 OECD 확장에는 95% 군집 부트스트랩 신뢰구간과 실제 Holm 보정 유의확률을 제시하였다. 균형 추출·삭제·교란의 대괄호는 해당 실험의 95% 진단 범위이며 추론 신뢰구간·유의확률과 다르다.','판독 불일치 제외, 참조집단 변경, 연도·출처 제외와 표준화는 점추정만 제시한다. 이 조건들에는 새 신뢰구간·표준오차·보정 유의확률을 계산하지 않았으므로 유의성 재현을 주장하지 않는다.','동일한 비교 기준을 적용해도 제외 조건은 문헌집합을 바꾼다. 일본 단독 비교와 OECD 확장 등 방향 또는 유의성이 달라지는 결과도 모두 제시하였다. 상세 조건과 전체 기간 결과는 각 행의 부록 연결 및 내려받기 자료에 있다.'],source)
rob=s.select_one('#robustness');rob.h2.string='Ⅵ. 강건성 검증의 종합';rob.insert(1,summary);welfare=s.select_one('#welfare');welfare.h2.string='Ⅴ. 복지체제 참조집단과의 문헌 관심 구성 유사도';welfare.insert_after(rob.extract())
# Add detailed direct source diagnostics to appendix C, preserving functional C10 sensitivity separately.
app=s.select_one('#appendix-3');intro=s.new_tag('p');intro.string='사회정책 직접 관심도의 연도·출처 제외와 표준화는 동결된 문헌별 가중치를 사용해 전체 문헌을 다시 집계한 점추정 진단이다. 표준화는 23개국×2기간 모두 자료가 있는 공통 4개 출처의 고정된 통합 표본 출처 비중을 모든 국가·기간에 적용하였다. 신뢰구간과 보정 유의확률은 새로 계산하지 않았다.';app.summary.insert_after(intro)
rs=[]
for test in source_names:
 for t0 in ['P1','P2','change']:
  q=source_sens.query('test==@test and period==@t0').set_index('category');rs.append((source_names[test]+' · '+{'P1':'전기','P2':'후기','change':'후기−전기'}[t0],[f'{q.loc[k,"gap"]:.2f}' for k in K]))
detail=table('부표. 사회정책 직접 관심도의 연도·출처 민감도',head,rs,['전체 문헌을 분모로 하며 국가 동일 가중 기준을 유지하였다. 각 관측치는 점추정 진단이다.','표준화 출처 비중은 전체 완결 표본의 공통 출처 비중으로 고정하였다. 출처별 문헌의 질이나 수집 편향을 제거했다는 의미는 아니다.'],source);intro.insert_after(detail)
for name in ['DIRECT_SOURCE_SENSITIVITY.csv','DIRECT_SOURCE_SENSITIVITY_COVERAGE.csv','DIRECT_SOURCE_STANDARDISATION.json']:
 shutil.copy2(P/name,A/name)
shutil.copy2(O/'scripts/direct_source_sensitivity.py',A/'direct_source_sensitivity.py');shutil.copy2(O/'scripts/build_core_tables.py',A/'build_core_tables.py')
# Additional computed similarity indicators are defined without making new core results.
t=s.select_one('#measurement-table table');tr=s.new_tag('tr')
for text in ['부가 유사도','코사인 유사도·총변동 거리','내려받기 부가 지표는 코사인 유사도 p·q/(‖p‖‖q‖), 범위 0~1(클수록 유사)와 총변동 거리 50Σ|p−q|, 단위 %p·범위 0~100(작을수록 유사)다. 복지체제 프로파일 비교에만 사용한다.']:
 td=s.new_tag('td',attrs={'class':'textual'});td.string=text;tr.append(td)
t.tbody.append(tr)
# Appendix table numbering updated without affecting main tables1–5.
import re
for i,t in enumerate(s.select('#appendices table'),1):
 for el in [t.caption.select_one('.table-caption-title'),t.parent.select_one('.journal-table-heading .table-caption-title')]:
  if el:el.string=re.sub(r'^(?:부)?표(?: \d+)?\.',f'부표 {i}.',el.get_text())
F.write_text(str(s));print('Exploratory table4 and main robustness table5 built')
