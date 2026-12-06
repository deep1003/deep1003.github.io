from pathlib import Path
import json,collections
P=Path(__file__).resolve().parents[1]
read=lambda f:json.loads(f.read_text())
panels=[read(P/'07_검토기록'/f'P{i}_round3.json') for i in range(1,6)]
defs={x['subcategory_id']:x for x in [json.loads(t) for t in (P/'01_원본/subcategory/subcategory_runtime-1.jsonl').read_text().splitlines() if t.strip()]}
base=read(P/'05_분석/subcategory_assignments_draft.json');out=[]
for row in base:
 sid=row['scenario_id'];votes=[next(x for x in p['scenario_subcategory_review'] if x['scenario_id']==sid) for p in panels]
 tally=collections.Counter(cid for v in votes for cid in set(v['accepted_ids']))
 chosen=sorted(cid for cid,n in tally.items() if n>=3)
 assert all(x in defs for x in chosen)
 state='미매핑' if not chosen else '매핑' if sum(v['status']=='매핑' for v in votes)>=4 and all(tally[x]>=4 for x in chosen) else '휴먼 검토'
 exact=next((v for v in votes if set(v['accepted_ids'])==set(chosen)),None)
 reason=exact['reason'] if exact else '5개 역할의 최종 정의 검토에서 3명 이상이 유지한 연결은 '+', '.join(chosen)+'이다. 관련 조건은 실제 요청·출력·실행에서 확인해야 한다. '+votes[0]['reason']
 considered=set(row['subcategory_ids'])|{x for v in votes for x in v['accepted_ids']}|{x for v in votes for x in v.get('excluded_ids',[])}
 out.append(dict(scenario_id=sid,subcategory_ids=chosen,status=state,reason=reason,votes=dict(tally),excluded_candidates=sorted(considered-set(chosen)),panel_reviews=[dict(panel_id=p['panel_id'],**v) for p,v in zip(panels,votes)]))
(P/'05_분석/subcategory_assignments_final.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
# Add six reviewed definitions to a new table without changing the historical 101-row table.
old=read(P/'04_기존대응표/subcategory_l4_mapping_20261112_R09.json')
newrows=[]
for draft in read(P/'04_기존대응표/subcategory_신규6개_대응표_초안.json'):
 sid=draft['subcategory_id'];votes=[next(v for v in p['subcategory_review'] if v['subcategory_id']==sid) for p in panels]
 tally=collections.Counter(cid for v in votes for cid in set(v['accepted_L4_ID']))
 chosen=sorted(cid for cid,n in tally.items() if n>=3)
 exact=next((v for v in votes if set(v['accepted_L4_ID'])==set(chosen)),votes[0])
 newrows.append(dict(subcategory_id=sid,category_id=defs[sid]['category_id'],subcategory=defs[sid]['subcategory'],definition=defs[sid]['definition'],L4_ID=chosen,status='휴먼 검토',mapping_type='조건부 부분 대응',reason=exact['reason'],votes=dict(tally),panel_reviews=[dict(panel_id=p['panel_id'],**v) for p,v in zip(panels,votes)],provenance='이번5역할3차검토 보완. 공식동치관계나 새L4카드생성이아님'))
table=old+newrows
assert len(table)==107 and len({r['subcategory_id'] for r in table})==107
(P/'04_기존대응표/subcategory_신규6개_최종검토.json').write_text(json.dumps(newrows,ensure_ascii=False,indent=2))
(P/'04_기존대응표/subcategory_l4_mapping_107_20261206.json').write_text(json.dumps(table,ensure_ascii=False,indent=2))
print(json.dumps({'scenario_subcategory':[(r['scenario_id'],r['status'],r['subcategory_ids']) for r in out],'updated_table':len(table)},ensure_ascii=False))
