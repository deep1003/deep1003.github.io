from pathlib import Path
import json,statistics,hashlib,csv,collections
P=Path(__file__).resolve().parents[1];R=P/'07_검토기록';O=P/'06_매핑결과';O.mkdir(exist_ok=True)
read=lambda f:json.loads(f.read_text())
scenarios=read(P/'05_분석/scenarios.json');cards={x['L4_ID']:x for x in read(P/'05_분석/l4_cards.json')}
panels=[read(R/f'P{i}_round3.json') for i in range(1,6)]
feedback=read(R/'round2_feedback.json')
subdraft={x['scenario_id']:x for x in read(P/'05_분석/subcategory_assignments_final.json')}
subdefs={x['subcategory_id']:x for x in [json.loads(t) for t in (P/'01_원본/subcategory/subcategory_runtime-1.jsonl').read_text().splitlines() if t.strip()]}
tfidf={x['scenario_id']:{c['L4_ID']:c['cosine'] for c in x['candidates']} for x in read(P/'05_분석/tfidf_candidates.json')}
links=[];results=[]
for s in scenarios:
 sid=s['id'];candidate_ids={x['id'] for x in next(r for r in feedback['rows'] if r['scenario_id']==sid)['candidates']}
 prs=[next(r for r in p['rows'] if r['scenario_id']==sid) for p in panels]
 for r in prs:assert {x['id'] for x in r['l4']}==candidate_ids,(sid,'missing score')
 all_links=[]
 for cid in sorted(candidate_ids):
  votes=[next(x for x in r['l4'] if x['id']==cid) for r in prs];scores=[x['score'] for x in votes]
  assert len(scores)==5 and all(isinstance(v,(int,float)) and 0<=v<=1 for v in scores)
  mean=statistics.mean(scores);mapped=sum(v.get('status')=='매핑' for v in votes)
  accepted=mean>=.60 and sum(v>=.50 for v in scores)>=3
  state=('매핑' if mapped>=4 and mean>=.75 and max(scores)-min(scores)<=.25 else '휴먼 검토') if accepted else '제외'
  c=cards[cid]
  rec=dict(scenario_id=sid,service_id=s['service_id'],L4_ID=cid,L4_name=c['L4_Title_ko'],definition=c['L4_Description_ko'],hierarchy={f'L{i}':dict(id=c[f'L{i}_ID'],name=c[f'L{i}_Title_ko']) for i in range(5)},scores=scores,weight=mean,median=statistics.median(scores),min=min(scores),max=max(scores),sd=statistics.pstdev(scores),status=state,reason=next((v['reason'] for v in votes if v.get('status')==state),votes[0]['reason']),conditions=list(dict.fromkeys(str(v.get('conditions','')) for v in votes if v.get('conditions'))),panel_reasons=[dict(panel=p['panel_id'],reason=v['reason'],status=v.get('status'),change_reason=v.get('change_reason','')) for p,v in zip(panels,votes)],tfidf_top20_cosine=tfidf[sid].get(cid))
  links.append(rec);all_links.append(rec)
 kept=sorted([x for x in all_links if x['status']!='제외'],key=lambda x:(-x['weight'],x['L4_ID']))
 sub=subdraft[sid].copy()
 # Baseline definition-based assignment is retained with explicit panel dissent.
 sub['panel_reviews']=[]
 for p in panels:
  rev=next((x for x in p.get('scenario_subcategory_review',[]) if x.get('scenario_id')==sid),None)
  if rev:sub['panel_reviews'].append(dict(panel_id=p['panel_id'],**rev))
 sub['items']=[dict(id=x,name=subdefs[x]['subcategory'],category_id=subdefs[x]['category_id'],category_name=subdefs[x]['category']) for x in sub['subcategory_ids']]
 results.append(dict(**s,l4=kept,l4_status='미매핑' if not kept else '휴먼 검토' if any(x['status']=='휴먼 검토' for x in kept) else '매핑',subcategory=sub))
out=dict(method='5개 전문 역할 LLM 패널의 3차 델파이 시뮬레이션',model='gpt-6.1-sol (spawn 설정; backend 별도 보고 없음)',score_scale=[0,1],score_meaning='시나리오-L4 연결 적합도',taxonomy_version='v10',results=results,all_candidate_links=links,limitations=['동일 모델 계열 가상 역할의 결과이며 독립 인간 전문가 검증이 아님','재첨부 파일과 앞서 전달된 저장본의 바이트 동일성 미확인','가중치는 발생확률·심각도·정확도가 아님','운영 안전성·통계적 유의성·비용 비교 미검증'])
# Editorial explanations are separate from immutable panel judgments and scores.
plain_file=P/'05_분석/쉬운_매핑사유_20261206.json'
if plain_file.exists():
 plain=read(plain_file)
 for x in links:
  key=x['scenario_id']+'|'+x['L4_ID']
  x['original_reason']=x['reason'];x['reason']=plain['L4_reasons'][key]
 for row in results:
  sub=row['subcategory'];sub['original_reason']=sub['reason'];sub['reason']=plain['subcategory_reasons'][row['id']]
 out['reason_style']=plain['version']
(O/'final_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
summary={}
for service in ['ADDR','CALL']:
 rs=[r for r in results if r['service_id']==service];ls=[x for r in rs for x in r['l4']]
 l3_connected=sum(any(l['hierarchy']['L3']['id'] for l in r['l4']) for r in rs)
 summary[service]=dict(scenarios=len(rs),L3_status={'매핑':l3_connected,'휴먼 검토':0,'미매핑':len(rs)-l3_connected},L3_count_basis='연결된 L4의 실제 상위 L3가 있는 시나리오 수',links=len(ls),unique_L4=len({x['L4_ID'] for x in ls}),L4_status=dict(collections.Counter(r['l4_status'] for r in rs)),subcategory_status=dict(collections.Counter(r['subcategory']['status'] for r in rs)),mean_weight=statistics.mean(x['weight'] for x in ls) if ls else None)
(O/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
fieldnames=['scenario_id','service_id','L4_ID','L4_name','status','weight','sd','min','max']+[f'P{i}' for i in range(1,6)]+['reason']
with (O/'all_candidate_weights.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=fieldnames);w.writeheader()
 for x in links:w.writerow({**{k:x[k] for k in fieldnames if k in x},**{f'P{i}':v for i,v in enumerate(x['scores'],1)}})
print(json.dumps(summary,ensure_ascii=False))
