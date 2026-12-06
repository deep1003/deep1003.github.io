from pathlib import Path
import json,html,csv,zipfile,hashlib,shutil,re,collections,statistics
P=Path(__file__).resolve().parents[1];O=P/'06_매핑결과';S=P/'09_공개준비';S.mkdir(exist_ok=True)
read=lambda f:json.loads(f.read_text());data=read(O/'selected_results.json');summary=read(O/'selected_summary.json')
def safe(v):
 if isinstance(v,dict):return {k:safe(x) for k,x in v.items() if k not in ['source_file','source_sha256','source_line','affected','mitigation_context']}
 if isinstance(v,list):return [safe(x) for x in v]
 if isinstance(v,str):return v.replace(str(P),'[작업폴더]').replace('[로컬경로]','[로컬경로]')
 return v
public=safe(data)
(S/'final_results.json').write_text(json.dumps(public,ensure_ascii=False,indent=2))
shutil.copy2(O/'all_candidate_weights.csv',S/'all_candidate_weights.csv')
(S/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
(S/'audit_full_results.json').write_text(json.dumps(safe(read(O/'final_results.json')),ensure_ascii=False,indent=2))
shutil.copy2(O/'summary.json',S/'audit_full_summary.json')
for service,title in [('ADDR','주소일괄변경 Agent'),('CALL','이음큐브 통화서비스')]:
 rs=[r for r in public['results'] if r['service_id']==service]
 (S/(service+'_mapping.json')).write_text(json.dumps(dict(method=public['method'],score_meaning=public['score_meaning'],limitations=public['limitations'],results=rs),ensure_ascii=False,indent=2))
 fields=['시나리오ID','시나리오명','시나리오','L3_ID','L3명','L4_ID','L4명','가중치','L4상태','subcategory_ID','subcategory상태','근거']
 with (S/(service+'_mapping.csv')).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(fields)
  for r in rs:
   for l in r['l4']:w.writerow([r['id'],r['name'],r['scenario'],l['hierarchy']['L3']['id'],l['hierarchy']['L3']['name'],l['L4_ID'],l['L4_name'],l['weight'],l['display_status'],','.join(r['subcategory']['subcategory_ids']),r['subcategory']['status'],l['reason']])
 md=['# '+title+' 잠재리스크 매핑 결과','',f"원문 위험 단위 {len(rs)}개, 채택 L4 연결 {sum(len(r['l4']) for r in rs)}개.",'','5개 가상 전문 역할의 3차 평균. 가중치는 0~1 연결 적합도이며 발생확률·심각도가 아니다. 독립 인간 전문가 검증은 수행하지 않았다.','']
 for r in rs:
  md+=['## '+r['id']+' '+r['name'],'',r['scenario'],'','| L4 | 명칭 | 가중치 | 상태 |','|---|---|---:|---|']
  for l in r['l4']:md += [f"| {l['L4_ID']} | {l['L4_name']} | {l['weight']:.3f} | {l['display_status']} |"]
  md+=['','### 매핑 근거','']+[l['L4_ID']+' '+l['reason'] for l in r['l4']]
  md+=['','subcategory '+r['subcategory']['status']+' '+', '.join(r['subcategory']['subcategory_ids']),'',r['subcategory']['reason'],'']
 md+=['## 해석과 한계','']+['- '+t for t in public['limitations']]
 (S/(service+'_report.md')).write_text('\n'.join(md))
 shutil.copy2(O/(service+'_risk_mapping_Delphi3_20261206.xlsx'),S/(service+'_risk_mapping_Delphi3_20261206.xlsx'))
# Persist all 15 real panel responses with private paths stripped.
for rnd in [1,2,3]:
 for n in range(1,6):
  f=P/'07_검토기록'/f'P{n}_round{rnd}.json';(S/f.name).write_text(json.dumps(safe(read(f)),ensure_ascii=False,indent=2))
shutil.copy2(P/'07_검토기록/convergence_summary.json',S/'convergence_summary.json')
(S/'쉬운_매핑사유_20261206.json').write_text(json.dumps(read(P/'05_분석/쉬운_매핑사유_20261206.json'),ensure_ascii=False,indent=2))
for name in ['final_aggregation_audit.json','execution_manifest.json']:(S/name).write_text(json.dumps(safe(read(P/'07_검토기록'/name)),ensure_ascii=False,indent=2))
(S/'panel_prompt_templates.md').write_text((P/'03_절차서_예외처리/panel_prompt_templates.md').read_text())
for name in ['subcategory_l4_mapping_107_20261206.json','subcategory_신규6개_최종검토.json']:
 shutil.copy2(P/'04_기존대응표'/name,S/name)
for f in (P/'08_코드').glob('*'):
 if f.suffix in ['.py','.mjs']:(S/f.name).write_text(safe(f.read_text()))
protocol=(P/'03_절차서_예외처리/분석절차서_두서비스_3차델파이_v1_20261206.md').read_text()
(S/'analysis_protocol.md').write_text(safe(protocol))
(S/'l4_cards.json').write_text(json.dumps(safe(read(P/'05_분석/l4_cards.json')),ensure_ascii=False,indent=2))
(S/'README.md').write_text('# 두 서비스 매핑 결과와 재현 자료\n\n웹 요약·상세표는 시나리오별 L4를 합계 최대 3개 표시한다. 매핑 확실을 점수순으로 우선하고 남는 자리에 0.8 이상 휴먼 검토를 표시한다. 확실 항목과 0.8 이상 후보가 모두 없으면 최상위 휴먼 검토 1개를 표시한다. 최종 Excel·CSV·JSON·Markdown·집계는 웹과 같은 선택 결과를 사용한다. 전체 연결과 점수는 audit_full_results.json·audit_full_summary.json·all_candidate_weights.csv 및 패널 기록에 보존한다. 원문 영향평가서와 내부 링크·담당자 정보는 포함하지 않았다. 시나리오 발췌·매핑 결과·15개 패널 응답·분석절차·코드를 제공한다. 원문은 별도 승인된 iCloud 작업폴더에 보관한다.\n\n저장 결과 재계산은 15개 패널 응답에서 평균을 다시 산출하는 작업이다. 새 모델 평가는 같은 절차를 재실행하더라도 같은 점수를 보장하지 않는다. 각 코드의 프로젝트 상대경로는 분석절차서를 참조한다. 공개 폴더에서 python3 recompute_public_weights.py를 실행하면 원문 없이도74개 후보의 3차 평균과 상태를 재계산·대조한다. 전체 파이프라인 재실행에는 원본 입력의 승인된 사본과 해당 폴더 구조가 필요하다.\n\n매핑은 정의상 연결, 휴먼 검토는 조건 확인 후 해당 항목을 선택할 연결이다. 하위항목 후보 전체가 실제 발생했다는 의미가 아니다.\n')
# Public safety checks: allow-list file extensions and scan for internal URLs and local paths.
for f in S.iterdir():
 if f.suffix in ['.py','.mjs','.json','.md','.csv']:
  t=f.read_text(encoding='utf-8-sig')
  assert not re.search(r'https?://(?:ktspace\\.atlassian\\.net|www\\.figma\\.com)',t),f.name
  assert '[로컬경로]' not in t,f.name
manifest=[dict(name=f.name,bytes=f.stat().st_size,sha256=hashlib.sha256(f.read_bytes()).hexdigest()) for f in sorted(S.iterdir()) if f.is_file() and f.name not in ['public_manifest.json','two_services_reproducibility_20261206.zip','sections.html']]
(S/'public_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
with zipfile.ZipFile(S/'two_services_reproducibility_20261206.zip','w',zipfile.ZIP_DEFLATED) as z:
 for entry in manifest:z.write(S/entry['name'],entry['name'])
 z.write(S/'public_manifest.json','public_manifest.json')
esc=html.escape
def chart(st):
 colors={'매핑':'#287F85','휴먼 검토':'#9F9ACB','미매핑':'#E8B98A'};svg=['<svg width="100%" style="max-width:900px;height:auto" viewBox="0 0 800 250" role="img" aria-label="위험 단위별 L3, L4, subcategory 연결 상태"><rect width="800" height="250" fill="white"/>']
 for i,(label,counts) in enumerate([('L3',st['L3_status']),('L4',st['L4_status']),('subcategory',st['subcategory_status'])]):
  y=30+i*60;left=160;svg.append(f'<text x="10" y="{y+24}" fill="#172F3C">{label}</text>')
  for state in ['매핑','휴먼 검토','미매핑']:
   n=counts.get(state,0);w=n/st['scenarios']*560
   if n:svg.extend([f'<rect x="{left}" y="{y}" width="{w}" height="35" fill="{colors[state]}"/>',f'<text x="{left+w/2}" y="{y+24}" text-anchor="middle" fill="#172F3C">{n}</text>'])
   left+=w
 for i,(state,color) in enumerate(colors.items()):svg.append(f'<rect x="{160+i*180}" y="215" width="15" height="15" fill="{color}"/><text x="{182+i*180}" y="228">{state}</text>')
 svg.append('</svg>');return ''.join(svg)
def display_links(item):
 ranked=lambda xs:sorted(xs,key=lambda l:(-l['weight'],l['L4_ID']))
 certain=ranked([l for l in item['l4'] if l['status']=='매핑'])[:3]
 review=ranked([l for l in item['l4'] if l['status']=='휴먼 검토'])
 chosen=[l for l in review if l['weight']>=0.8][:3-len(certain)]
 if not certain and not chosen and review:chosen=review[:1]
 return certain,chosen
blocks=[]
for service,title,sid in [('ADDR','주소일괄변경 Agent','addr-agent-mapping-results'),('CALL','이음큐브 통화서비스','ieumcube-mapping-results')]:
 rs=[r for r in public['results'] if r['service_id']==service];st=summary[service]
 b=[f'<details class="myai-results two-services-results" id="{sid}"><summary><h2>{title} 잠재리스크 매핑 결과</h2><span class="source-meta">L4 매핑 {st["L4_status"].get("매핑",0)} · 휴먼 검토 {st["L4_status"].get("휴먼 검토",0)} · 미매핑 {st["L4_status"].get("미매핑",0)} | subcategory 매핑 {st["subcategory_status"].get("매핑",0)} · 휴먼 검토 {st["subcategory_status"].get("휴먼 검토",0)} · 미매핑 {st["subcategory_status"].get("미매핑",0)}</span></summary>',f'<p>기존 시나리오 {st["scenarios"]}개에서 최종 선택한 잠재리스크의 L4 연결은 {st["links"]}개입니다. 같은 시나리오에 여러 L4가 연결될 수 있습니다. 가중치는 0~1 연결 적합도이며 3차의 5개 역할 점수를 산술평균했습니다.</p>',chart(st),'<p class="muted">위험 단위 기준입니다. L3는 연결된 L4의 실제 상위 범주가 있는 시나리오 수로 집계합니다.</p>','<p class="muted">GPT-6.1 Sol로 설정한 가상 전문 역할의 시뮬레이션입니다. 독립 인간 전문가 평가나 발생확률·피해 심각도 추정이 아닙니다. 극단값을 절삭하지 않았으며 이견은 점수 범위와 검토 사유에 남겼습니다.</p>','<details class="mapping-method"><summary>평가 방법과 집계 기준</summary>\n<h4>5개 에이전트의 페르소나 부여</h4>\n<p>GPT-6.1 Sol로 설정한 별도 에이전트 P1~P5에 전문 역할과 우선 검토 관점을 각각 지정했습니다(모델 설정 gpt-6.1-sol, 추론 설정 high). 공통으로 동일한 16개 시나리오의 원문·서비스 맥락·키워드, 전체 592개 L4 정의, 동일한 점수 척도와 JSON 출력 형식을 제공했습니다. 역할별로 모델을 학습시킨 것이 아니라, 지시문으로 검토 관점을 달리한 역할 수행 방식입니다.</p>\n<div style="overflow-x:auto"><table><thead><tr><th>에이전트</th><th>전문 페르소나</th><th>우선 검토 관점</th></tr></thead><tbody>\n<tr><td>P1</td><td>택소노미·온톨로지 전문가</td><td>위험 정의의 경계, 중복, L3·L4 상하위 관계</td></tr>\n<tr><td>P2</td><td>에이전트·보안 엔지니어</td><td>인증·권한, 도구 실행 통제, 시스템 실패가 일어나는 원인</td></tr>\n<tr><td>P3</td><td>개인정보·법·거버넌스 전문가</td><td>개인정보·동의·책임, 이용자 권리 침해</td></tr>\n<tr><td>P4</td><td>인간요인·서비스 안전 전문가</td><td>음성 이용 경험, 취약 이용자, AI 과신, 건강·신체 안전</td></tr>\n<tr><td>P5</td><td>평가방법론·계량분석 전문가</td><td>점수 일관성, 원문 근거의 충분성, 과잉 매핑과 불확실성</td></tr>\n</tbody></table></div>\n<p>각 역할은 시나리오 ID별로 L4 ID, 0~1 적합도, 근거, 매핑/휴먼 검토 상태, 확인할 조건을 기록했습니다. 2·3차에는 판단을 유지하거나 바꾼 이유도 남겼습니다. 1차는 다른 역할의 의견을 보지 않도록 분리했으며, 같은 모델 계열의 응답이므로 통계적으로 독립인 인간 전문가 5명의 판단을 뜻하지 않습니다.</p>\n<h4>후보 검색과 3차 델파이</h4>\n<p>TF-IDF는 L4 명칭·정의·L3 명칭과 시나리오 명칭·내용·서비스 특성·사회적 영향을 합친 608문서에 적용했습니다. 문자 2~3그램, sublinear TF, smooth IDF, L2 정규화 후 코사인 유사도 상위 20개를 보조 후보로 제시했습니다. 각 역할은 전체 592개 L4에서 후보를 추가·제외할 수 있으며, 검색 유사도는 최종 가중치에 합산하지 않았습니다.</p>\n<ol><li><strong>1차 독립 평가:</strong> 각 역할이 L4 후보·점수·근거를 개별 제안했습니다. 제안하지 않은 후보를 0점으로 처리하지 않았습니다.</li>\n<li><strong>2차 교차 검토:</strong> 5개 역할의 1차 점수·근거와 후보 합집합을 공유하고 재평가했습니다. 신규 후보 제안과 이견 유지를 허용했습니다.</li>\n<li><strong>3차 최종 평가:</strong> 2차 점수·근거·분산을 공유하고 후보별 최종 판단을 기록했습니다. 새 후보는 추가하지 않았고, 극단값을 자동 절삭하거나 합의를 강제하지 않았습니다.</li></ol>\n<h4>가중치와 상태 판정</h4>\n<p>점수는 0=근거 부재·부적합, 0.25=약한 일부 관련, 0.50=조건부·부분 일치, 0.75=강한 관련, 1=핵심 정의의 직접 일치로 해석하며 중간값도 허용했습니다. 최종 가중치는 <code>w(s,L4) = (P1₃ + P2₃ + P3₃ + P4₃ + P5₃) / 5</code>입니다. 3차 5개 점수가 모두 있을 때 계산하며, 결측은 0으로 대체하지 않습니다. 연결별 적합도이므로 한 시나리오의 가중치 합이 1일 필요는 없습니다.</p>\n<ul><li><strong>채택:</strong> 3차 평균 ≥0.60이고, 5개 역할 중 3개 이상이 ≥0.50을 부여한 연결입니다. 정의의 핵심 조건과 명백히 어긋나면 점수와 별개로 제외 사유를 남깁니다.</li>\n<li><strong class="mapping-certain">매핑 확실:</strong> 채택 연결 중 4개 이상 역할이 ‘매핑’으로 판단하고, 평균 ≥0.75이며 최대·최소 점수 차이 ≤0.25인 경우입니다.</li>\n<li><strong>휴먼 검토:</strong> 채택됐지만 위 확정 조건을 모두 충족하지 못한 연결입니다. 정의의 조건이나 실제 서비스 동작을 사람이 확인해야 합니다. 채택 기준 미달 후보는 제외 기록에 보존했습니다.</li></ul>\n<p>평균·중앙값·최소·최대·모집단 표준편차와 역할별 근거를 보존했습니다. 이 수치 기준은 이번 탐색적 파일럿의 집계 규칙이며, 가중치는 발생확률·피해 심각도·검증 정확도가 아닙니다.</p>\n<h4>집계 단위·subcategory·화면 표시</h4>\n<p>위험 단위는 원문 시나리오 1개, L4 연결은 시나리오와 L4의 조합 1개입니다. 한 시나리오에 여러 L4를 허용하고, L3는 선택된 L4의 실제 부모에서 가져옵니다. 시나리오에 휴먼 검토 연결이 하나라도 있으면 L4 위험 단위 상태는 휴먼 검토로 집계합니다. L3 그래프는 실제 상위 범주가 연결된 시나리오 수이며 별도의 확실성 평가가 아닙니다.</p>\n<p>KT subcategory는 별도 관리체계입니다. 기존 대응표에 최신 107개 정의(추가 6개 포함)를 반영한 뒤 원문과 다시 대조했습니다. 3개 이상 역할이 유지한 후보를 남기고, 4개 이상이 매핑으로 판단하며 유지 후보의 지지도도 4개 이상인 경우만 매핑으로 구분했습니다. 부분 대응은 휴먼 검토로 남기며 L4와 동치로 취급하지 않습니다.</p>\n<p>화면에서는 시나리오별 L4를 합계 최대 3개 표시합니다. 매핑 확실을 점수순으로 우선하고 남는 자리에 ≥0.80 휴먼 검토를 표시합니다. 확실 항목과 ≥0.80 후보가 모두 없으면 최상위 휴먼 검토 1개를 표시합니다(동점은 L4 ID 순). 홈페이지·Excel·CSV·JSON·Markdown과 집계는 같은 최종 선택 결과를 사용합니다. 전체 후보·원점수는 별도 감사 기록에 보존합니다. 사유는 쉬운 말로 편집했으며 원래 패널 의견과 제외 후보는 다운로드에 보존했습니다.</p>\n<p><a href="downloads/two-services-20261206/analysis_protocol.md" download>분석절차서 Markdown 다운로드</a> · <a href="downloads/two-services-20261206/panel_prompt_templates.md" download>페르소나·라운드별 프롬프트 템플릿</a> · <a href="downloads/two-services-20261206/execution_manifest.json" download>15회 실행 기록</a></p>\n<p class="muted">동일 계열 LLM의 전문가 패널 시뮬레이션이며 독립 인간 검증을 수행한 결과가 아닙니다. 저장 점수의 재계산과 모델 평가의 재실행을 구분합니다. 모델 재실행 시 응답의 완전한 동일성은 보장되지 않습니다.</p></details>',f'<details class="source-detail"><summary>L4/subcategory 매핑 상세</summary><div style="overflow-x:auto"><table><thead><tr><th>번호</th><th>잠재리스크시나리오</th><th>L4 매핑 여부</th><th>subcategory</th><th>매핑/미매핑 사유</th></tr></thead><tbody>']
 grouphtml='<h3>L3/L4 매핑 요약</h3><p class="muted">L3는 표시한 L4의 상위 범주명입니다. 시나리오별 L4를 최대 3개 표시합니다. 확실 항목이 없으면 L4 매핑에 후보와 (휴먼 검토)를 표시합니다. 기타에는 함께 표시하는 검토 후보를 제시합니다.</p><div style="overflow-x:auto"><table class="scenario-mapping-summary"><thead><tr><th>번호</th><th>시나리오</th><th>L3 매핑</th><th>L4 매핑</th><th>기타 (휴먼검토 필요)</th></tr></thead><tbody>'
 for item in rs:
  certain,review=display_links(item)
  visible_ids={l['L4_ID'] for l in certain+review}
  visible=[l for l in item['l4'] if l['L4_ID'] in visible_ids]
  l3names=list(dict.fromkeys(l['hierarchy']['L3']['name'] for l in visible))
  l3html='<ul class="summary-name-list">'+''.join('<li>'+esc(n)+'</li>' for n in l3names)+'</ul>' if l3names else '표시 항목 없음'
  l4html='<ul class="summary-name-list">'+''.join('<li>'+esc(l['L4_name'])+'</li>' for l in certain)+'</ul>' if certain else '매핑 확실 항목 없음'
  otherhtml='<ul class="summary-name-list">'+''.join('<li>'+esc(l['L4_name'])+' <small>('+f"{l['weight']:.3f}"+')</small></li>' for l in review)+'</ul>' if review else ('0.8 이상 후보 없음' if any(l['status']=='휴먼 검토' for l in item['l4']) else '없음')
  if not certain:
   l4html='<ul class="summary-name-list">'+''.join('<li>'+esc(l['L4_name'])+' (휴먼 검토)</li>' for l in review)+'</ul>' if review else '표시 기준에 맞는 L4 없음'
   otherhtml='없음'
  grouphtml+='<tr><th scope="row">'+esc(item['id'])+'</th><td>'+esc(item['name'])+'</td><td>'+l3html+'</td><td>'+l4html+'</td><td>'+otherhtml+'</td></tr>'
 grouphtml+='</tbody></table></div>'
 # Insert the grouped table before the collapsed detailed results.
 b.insert(-1,grouphtml)
 b.insert(-1,'<p>요약·상세 표는 시나리오별 L4를 합계 최대 3개 표시합니다. 매핑 확실을 점수순으로 우선하고 남는 자리에 0.8 이상 휴먼 검토를 표시합니다. 확실 항목과 0.8 이상 후보가 모두 없으면 휴먼 검토 최상위 1개를 표시합니다. 위 집계와 Excel·CSV·JSON·보고서는 이 최종 선택 결과를 따릅니다. 전체 후보는 별도 감사 기록에 보존합니다.</p>')
 for r in rs:
  certain,review=display_links(r)
  shown=certain+review
  ltext='<br><br>'.join(f'<span class="source-grade {"mapping-certain" if l["status"]=="매핑" else ""}">{"매핑 확실" if l["status"]=="매핑" else esc(l["status"])}</span> <strong>{l["weight"]:.3f}</strong><br><a href="#{l["L4_ID"]}"><code>{l["L4_ID"]}</code></a><br>{esc(l["L4_name"])}<br><small>L3 {l["hierarchy"]["L3"]["id"]} {esc(l["hierarchy"]["L3"]["name"])}</small><br><small>범위 {l["min"]:.2f}~{l["max"]:.2f}, 표준편차 {l["sd"]:.3f}</small>' for l in shown)
  sub=r['subcategory'];subtext=esc(sub['status'])+'<br>'+'<br>'.join('<code>'+x['id']+'</code> '+esc(x['name']) for x in sub['items'])
  reasons=''.join('<details><summary>'+l['L4_ID']+' 매핑 사유</summary><p>'+esc(l['reason'])+'</p></details>' for l in shown)+'<details><summary>subcategory '+('매핑' if sub['items'] else '미매핑')+' 사유</summary><p>'+esc(sub['reason'])+'</p></details>'
  b.append('<tr><th scope="row">'+r['id']+'</th><td><strong>'+esc(r['name'])+'</strong><p>'+esc(r['scenario'])+'</p><details><summary>키워드와 서비스 맥락</summary><p>'+esc(', '.join(r['keywords']))+'</p><p>'+esc(r['service_context'])+'</p></details></td><td>'+ltext+'</td><td>'+subtext+'</td><td>'+reasons+'</td></tr>')
 b.append('</tbody></table></div></details>')
 base='downloads/two-services-20261206/'
 for file,label in [(service+'_risk_mapping_Delphi3_20261206.xlsx','최종 Excel 다운로드'),(service+'_mapping.csv','CSV'),(service+'_mapping.json','JSON'),(service+'_report.md','결과보고서 Markdown'),('analysis_protocol.md','분석절차서'),('audit_full_results.json','전체 후보 감사 기록 JSON'),('two_services_reproducibility_20261206.zip','전체 결과·절차·코드 ZIP')]:b.append(f'<p class="myai-download"><a href="{base+file}" download>{label}</a></p>')
 b.append('<p class="muted">전체 영향평가서 원본은 공개 파일에서 제외했습니다. 입력은 앞서 전달된 저장본을 사용했으며 이번 재첨부와의 바이트 동일성은 미확인입니다. 최신 하위분류 107개와 기존 L4의 관계를 검토했으며 정확히 대응하지 않는 운영·절차 위험은 별도로 남겼습니다.</p></details>')
 blocks.append(''.join(b))
(S/'sections.html').write_text('<style>.two-services-results .mapping-certain{color:#ff3333!important;font-weight:800!important}.two-services-results>summary h2{display:inline;font-size:1.4rem}.two-services-results>summary .source-meta{display:block;font-size:.9rem;font-weight:400;margin-top:.6rem;color:#526672}.two-services-results .scenario-mapping-summary{min-width:1000px;table-layout:fixed}.two-services-results .scenario-mapping-summary th:first-child{width:8%;white-space:nowrap}.two-services-results .scenario-mapping-summary th:nth-child(2){width:22%}.two-services-results .scenario-mapping-summary th:nth-child(3){width:20%}.two-services-results .scenario-mapping-summary th:nth-child(4){width:25%}.two-services-results .scenario-mapping-summary th:nth-child(5){width:25%}.two-services-results .scenario-mapping-summary td{text-align:left;line-height:1.6;overflow-wrap:anywhere}.two-services-results .summary-name-list{margin:0;padding-left:1.1em}.two-services-results .summary-name-list li+li{margin-top:.45em}.two-services-results table{width:100%;border-collapse:collapse}.two-services-results th,.two-services-results td{padding:12px;border-bottom:1px solid #dbe5e9;vertical-align:top}.two-services-results thead{background:#edf4f6}.two-services-results .source-detail table{min-width:1100px}.two-services-results .source-detail td:nth-child(2){min-width:230px}.two-services-results .source-detail td:nth-child(3){min-width:230px}.two-services-results .source-detail td:last-child{min-width:260px}</style>'+'\n'.join(blocks))
print(json.dumps({'public_files':len(manifest),'zip_bytes':(S/'two_services_reproducibility_20261206.zip').stat().st_size,'sections_bytes':(S/'sections.html').stat().st_size},ensure_ascii=False))
