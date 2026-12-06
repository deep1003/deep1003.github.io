from pathlib import Path
import json,statistics,csv
P=Path(__file__).resolve().parent
read=lambda f:json.loads(f.read_text())
data=read(P/'audit_full_results.json');panels=[read(P/f'P{i}_round3.json') for i in range(1,6)]
rows=[]
for source in data['all_candidate_links']:
 sid=source['scenario_id'];cid=source['L4_ID'];votes=[next(v for r in p['rows'] if r['scenario_id']==sid for v in r['l4'] if v['id']==cid) for p in panels]
 scores=[v['score'] for v in votes];mean=statistics.mean(scores)
 accepted=mean>=.60 and sum(x>=.5 for x in scores)>=3
 status=('매핑' if sum(v['status']=='매핑' for v in votes)>=4 and mean>=.75 and max(scores)-min(scores)<=.25 else '휴먼 검토') if accepted else '제외'
 assert abs(source['weight']-mean)<1e-12 and source['status']==status
 assert source['scores']==scores
 rows.append(dict(scenario_id=sid,L4_ID=cid,weight=mean,status=status,scores=scores,sd=statistics.pstdev(scores)))
out=P/'recomputed_weights.json';out.write_text(json.dumps(rows,ensure_ascii=False,indent=2))
print(json.dumps({'verified_pairs':len(rows),'accepted':sum(x['status']!='제외' for x in rows),'excluded':sum(x['status']=='제외' for x in rows)},ensure_ascii=False))
