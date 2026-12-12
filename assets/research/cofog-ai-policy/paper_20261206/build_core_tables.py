from pathlib import Path
import pandas as pd,numpy as np,json,csv
from bs4 import BeautifulSoup
O=Path(__file__).resolve().parents[1];P=O/'15_direct_attention_revision';site=O/'site_worktree/assets/research/cofog-ai-policy';f=site/'index.html';s=BeautifulSoup(f.read_text(),'html.parser');m=pd.read_csv(site/'paper_20261206/main_results.csv');u=pd.read_parquet(O.parent/'41_codex_two_round_execution_20261205_r2/13_reproducible_paper_20261206/replay/run1/COMMON_COMPLETE_PRIVATE.parquet');assert len(u)==70456;assert u.groupby('period').size().to_dict()=={'P1':24726,'P2':45730}
C=m.query("metric=='functional_composition' and period=='P2'").sort_values(['gap','category']).category.tolist();K=m.query("metric=='whole_corpus_attention' and period=='P2'").sort_values(['gap','category']).category.tolist();labels=m.drop_duplicates('category').set_index('category').name_ko.to_dict();rows=[];checks=[]
# Independent country aggregates, then country-equal reference means and between-country SD.
cm=[]
for (country,period),g in u.groupby(['country','period']):
 totalC=g[C].sum().sum()
 for k in C+K:
  val=100*g[k].sum()/(len(g) if k in K else totalC);cm.append(dict(country=country,period=period,category=k,metric='whole_corpus_attention' if k in K else 'functional_composition',value=val,N=len(g)))
cm=pd.DataFrame(cm);cm.to_csv(P/'COUNTRY_MEASUREMENTS_RECALCULATED.csv',index=False)
for r in m.query("period in ['P1','P2']").itertuples():
 a=cm.query('period==@r.period and category==@r.category');kr=a[a.country=='KOR'].value.iloc[0];ref=a[a.country!='KOR'].value.mean();assert np.allclose([kr,ref],[r.korea,r.reference],atol=1e-11,rtol=0);checks.append(dict(category=r.category,period=r.period,max_error=float(max(abs(kr-r.korea),abs(ref-r.reference)))))
def cellgroups(calc):
 out=[]
 for group in ['Korea','Reference22']:
  for t in ['P1','P2']:
   g=u[(u.period==t)&(u.country.eq('KOR') if group=='Korea' else u.country.ne('KOR'))];out.append(calc(g,group,t))
 return out
numeric=[]
def row(label,values,key,unit,definition):
 rows.append((label,values))
 for (group,t),v in zip([(g,t) for g in ['Korea','Reference22'] for t in ['P1','P2']],values):numeric.append(dict(variable=key,group=group,period=t,display=v,unit=unit,definition=definition))
row('관측치의 수',cellgroups(lambda g,_,t:f'{len(g):,}'),'analysis_units','행','최종 정책·문서 기간 관측치 수의 합계')
row('국가 수',cellgroups(lambda g,_,t:f'{g.country.nunique():,}'),'countries','개국','집단에 포함된 국가 수')
size_details=[]
def size(g,group,t):
 n=g.groupby('country').size();mean=n.mean();sd=n.std(ddof=1);size_details.append(dict(group=group,period=t,mean=float(mean),sd=None if pd.isna(sd) else float(sd),median=float(n.median()),min=int(n.min()),max=int(n.max()),total=int(n.sum())));return f'{mean:,.2f}'+(f' ({sd:,.2f})' if len(n)>1 else '')
row('국가별 관측치의 수 평균 (국가 간 표준편차)',cellgroups(size),'country_size_mean_sd','행','국가별 관측치 수의 평균 및 국가 간 표준편차; 한국은 1개국이므로 SD 미산출')
row('국가별 관측치의 수 중앙값 [최소, 최대]',cellgroups(lambda g,_,t:f'{g.groupby("country").size().median():,.2f} [{g.groupby("country").size().min():,}, {g.groupby("country").size().max():,}]'),'country_size_median_range','행','국가별 관측치 수의 중앙값과 범위')
row('C10 미진입 구조적 0 관측치의 수',cellgroups(lambda g,_,t:f'{g.C10.eq(0).sum():,}'),'structural_K_zero','행','상위 C10=0으로 K6 구조적 0이 된 완결 관측치의 수')
row('C10 양성 관측치의 수',cellgroups(lambda g,_,t:f'{g.C10.gt(0).sum():,}'),'C10_positive','행','상위 C10 연결 강도가 0보다 큰 완결 관측치의 수')
source_ids=sorted(u.dataset_id.unique())
for source in source_ids:row('출처별 관측치의 수 · '+{'dpa_full':'DPA','oecd':'OECD.AI','policy_commons':'Policy Commons','stp':'STP'}.get(source,source),cellgroups(lambda g,_,t:f'{g.dataset_id.eq(source).sum():,}'),'source_'+source,'행','출처별 관측치 수의 합계이며 국가 동일 가중 평균이 아님')
measurements=[]
for k in K+C:
 vals=[]
 for group in ['Korea','Reference22']:
  for t in ['P1','P2']:
   a=cm.query('period==@t and category==@k');a=a[a.country.eq('KOR') if group=='Korea' else a.country.ne('KOR')];mean=a.value.mean();sd=a.value.std(ddof=1);vals.append(f'{mean:.2f}'+(f' ({sd:.2f})' if group=='Reference22' else ''));measurements.append(dict(group=group,period=t,category=k,mean=float(mean),between_country_sd=None if pd.isna(sd) else float(sd)))
 row(k+' '+labels[k]+(' · 직접 관심도 (%)' if k in K else ' · 기능 구성비 (%)'),vals,k,'%', '국가별 지표의 동일 가중 평균; 괄호는 비교국 22개국 간 표준편차')
pd.DataFrame(numeric).to_csv(P/'BASIC_STATISTICS_DISPLAY.csv',index=False);pd.DataFrame(measurements).to_csv(P/'BASIC_STATISTICS_MEASURES.csv',index=False);pd.DataFrame(size_details).to_csv(P/'BASIC_STATISTICS_COUNTRY_SIZE.csv',index=False);(P/'BASIC_STATISTICS_VALIDATION.json').write_text(json.dumps(dict(status='PASS',N=70456,period_N={'P1':24726,'P2':45730},country_N=23,estimate_checks=checks),indent=2))
# Table helper consistent with the supplied journal styling.
def make_table(title,unit,thead,body,notes,source):
 wrap=s.new_tag('div',attrs={'class':'table-scroll'});wrap.append(BeautifulSoup(f'<div class="journal-table-heading" aria-hidden="true"><span class="table-caption-title">{title}</span><span class="table-unit">{unit}</span></div>','html.parser'));t=s.new_tag('table');t.append(BeautifulSoup(f'<caption class="accessible-caption"><span class="table-caption-title">{title}</span><span class="table-unit">{unit}</span></caption><thead>{thead}</thead>','html.parser'));tb=s.new_tag('tbody')
 for label,values in body:
  tr=s.new_tag('tr');td=s.new_tag('td',attrs={'class':'textual'});td.string=label;tr.append(td)
  for v in values:td=s.new_tag('td',attrs={'class':'numeric'});td.string=v;tr.append(td)
  tb.append(tr)
 t.append(tb);wrap.append(t)
 for i,note in enumerate(notes,1):wrap.append(BeautifulSoup(f'<p class="table-note"><sup>{i})</sup> {note}</p>','html.parser'))
 wrap.append(BeautifulSoup('<p class="table-source">'+source+'</p>','html.parser'));return wrap
source='출처: “정책문헌 통합자료(v2_4)”, OECD.AI·DPA·Policy Commons·STP, 2026; 저자 분석.'
# Move raw-input inventories and definitions to a closed data appendix, so methods has only tables1–2.
app=s.select_one('#appendices');data=s.new_tag('details',id='appendix-data');summ=s.new_tag('summary');summ.string='E. 집계 전 문헌 구성과 분류 정의';data.append(summ);app.append(data)
for t in list(s.select('#methods table')):
 if t.find_parent(id='measurement-table'):continue
 data.append(t.parent.extract())
for det in list(s.select('#methods details')):
 if not det.find('table'):det.decompose()
head='<tr><th rowspan="2" scope="col">구분·변수</th><th colspan="2" scope="colgroup">한국</th><th colspan="2" scope="colgroup">비교국 22개국</th></tr><tr><th scope="col">전기</th><th scope="col">후기</th><th scope="col">전기</th><th scope="col">후기</th></tr>'
basic=make_table('표 2. 분석자료의 기초통계량','단위는 변수명·주석에 명시',head,rows,['분석관측치의 수는 국가별 합계다. 전기 한국·비교국 합계는 24,726개 관측치, 후기는 45,730개 관측치이며 총 70,456개 관측치다.','분야별 지표는 먼저 국가별 가중 평균 또는 기능 구성비를 산출한 뒤 국가를 동일하게 가중하였다. 비교국 괄호는 22개 국가 간 표준편차(자유도 21)다. 한국은 1개국이므로 국가 간 표준편차를 산출하지 않았다.','출처 구성과 구조적 0은 관측치의 수 합계다. 국가별 규모 평균·중앙값은 건수 그 자체와 구별되는 요약 통계다. 판단 불능은 최종 표본에 포함하지 않았다.'],source)
sec=s.select_one('#methods');first=sec.find('h3');first.insert_before(basic)
# Unified first inferential table with all periods, intervals and adjusted probabilities.
resultrows=[]
for panel,cats,metric in [('패널 A · 사회정책 전체 문헌 직접 관심도',K,'whole_corpus_attention'),('패널 B · 정부 기능 구성비',C,'functional_composition')]:
 resultrows.append((panel,['']*9))
 for k in cats:
  z=m.query('metric==@metric and category==@k').set_index('period');vals=[]
  for t0 in ['P1','P2','change']:
   q=z.loc[t0];pv='p<0.001' if q.p_holm<.0005 else f'{q.p_holm:.3f}';vals.extend([f'{q.gap:.2f}',f'[{q.lo:.2f}, {q.hi:.2f}]',pv])
  resultrows.append((k+' '+labels[k],vals))
head='<tr><th rowspan="2" scope="col">분야</th><th colspan="3" scope="colgroup">전기(2019~2022년)</th><th colspan="3" scope="colgroup">후기(2023~2026년)</th><th colspan="3" scope="colgroup">전후 변화</th></tr><tr>'+''.join('<th scope="col">'+x+'</th>' for x in ['격차 G (%p)','95% 신뢰구간 (%p)','Holm 보정 유의확률']*2+['변화 ΔG (%p)','95% 신뢰구간 (%p)','Holm 보정 유의확률'])+'</tr>'
core=make_table('표 3. 사회정책 직접 관심도와 정부 기능 구성비의 상대적 격차 추정','격차·변화: %p',head,resultrows,['N=70,456개 관측치 최종 정책·문서 기간 단위다. 격차는 한국−22개국 동일 가중 평균, 변화는 후기−전기다.','95% 신뢰구간은 공유 문서·정책 군집 부트스트랩 2,000회에 따른 다중비교 보정 전 구간이다. 유의확률은 Holm 보정값이며 구간과 동일한 판정 기준이 아니다.','직접 관심도의 보정군은 기간·변화별 C8+K6의 14개, 정부 기능 구성비는 C8의 8개다. 별표와 부트스트랩 표준오차는 사용하지 않았다.','각 패널의 범주 순서는 해당 지표의 후기 주 분석 격차를 반올림 전 값으로 오름차순 정렬한 서술적 순위다.'],source)
# Replace separate inferential tables, put K first and all estimates before the result graphs.
res=s.select_one('#results');h2=res.h2.extract();pars=[p for p in res.find_all('p',recursive=False) if 'category-order-note' not in p.get('class',[])];cpara=next(p.extract() for p in pars if 'C10 사회정책의 한국' in p.get_text());kpara=next(p.extract() for p in pars if '전체 문헌 직접 관심도의 후기' in p.get_text());figs={('C' if '01_function' in fig.img['src'] else 'K'):fig.extract() for fig in res.select('figure')};res.clear();res.append(h2);res.append(core)
for num,key,title,p0 in [(1,'K','사회정책 분야별 전체 문헌 직접 관심도',kpara),(2,'C','정부 기능 구성비에서 사회정책의 위치',cpara)]:
 h=s.new_tag('h3');h.string=f'{num}. {title}';res.append(h);res.append(p0);res.append(figs[key])
# References to removed inventory numbering and renumber all appendix tables and main figures.
for el in sec.find_all('p'):
 for n in list(el.find_all(string=True)):
  if '표 4는 정책공백' in n:n.replace_with(n.replace('표 4는 정책공백','부록 E의 초록 정보 표는 정책공백'))
for i,t in enumerate(s.select('#appendices table'),1):
 for el in [t.caption.select_one('.table-caption-title'),t.parent.select_one('.journal-table-heading .table-caption-title')]:
  if el:el.string=__import__('re').sub(r'^(?:부)?표 \d+\.',f'부표 {i}.',el.get_text())
for i,fig in enumerate([fig for fig in s.select('figure') if not fig.find_parent(id='appendices')],1):
 el=fig.select_one('.figure-title');n=el.contents[0];n.replace_with(__import__('re').sub(r'^그림 \d+\.',f'그림 {i}.',str(n)))
# Welfare table is the next main table after the unified estimates.
t=s.select_one('#welfare table')
for el in [t.caption.select_one('.table-caption-title'),t.parent.select_one('.journal-table-heading .table-caption-title')]:el.string=__import__('re').sub(r'^표 \d+\.', '표 4.',el.get_text())
f.write_text(str(s))
for name in ['BASIC_STATISTICS_DISPLAY.csv','BASIC_STATISTICS_MEASURES.csv','BASIC_STATISTICS_COUNTRY_SIZE.csv','COUNTRY_MEASUREMENTS_RECALCULATED.csv']:
 __import__('shutil').copy2(P/name,site/'paper_20261206'/name)
print('Basic N and estimates independently reproduced; tables1–3 constructed',u.groupby(['country','period']).size().loc['KOR'].to_dict())
