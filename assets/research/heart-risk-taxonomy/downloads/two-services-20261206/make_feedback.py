from pathlib import Path
import json,hashlib,statistics,sys
P=Path(__file__).resolve().parents[1];R=P/'07_검토기록'
rnd=int(sys.argv[1])
scenarios=json.loads((P/'05_분석/scenarios.json').read_text())
cards={c['L4_ID']:c for c in json.loads((P/'05_분석/l4_cards.json').read_text())}
panels=[];files=[]
for i in range(1,6):
 f=R/f'P{i}_round{rnd}.json';p=json.loads(f.read_text());assert p['round']==rnd
 assert len(p['rows'])==16 and {r['scenario_id'] for r in p['rows']}=={s['id'] for s in scenarios}
 for row in p['rows']:
  assert len({x['id'] for x in row['l4']})==len(row['l4'])
  for x in row['l4']:assert x['id'] in cards and isinstance(x['score'],(int,float)) and 0<=x['score']<=1
 panels.append(p);files.append(dict(path=f.name,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
rows=[]
for s in scenarios:
 union=set();opinions=[]
 for p in panels:
  row=next(r for r in p['rows'] if r['scenario_id']==s['id'])
  union.update(x['id'] for x in row['l4']);opinions.append(dict(panel_id=p['panel_id'],l4=row['l4']))
 if rnd>1:
  prev=json.loads((R/f'round{rnd-1}_feedback.json').read_text())
  union.update(x['id'] for x in next(r for r in prev['rows'] if r['scenario_id']==s['id'])['candidates'])
 candidates=[]
 for cid in sorted(union):
  values=[x['score'] for p in opinions for x in p['l4'] if x['id']==cid]
  candidates.append(dict(id=cid,name=cards[cid]['L4_Title_ko'],definition=cards[cid]['L4_Description_ko'],n_rated=len(values),mean=statistics.mean(values),min=min(values),max=max(values),sd=statistics.pstdev(values)))
 rows.append(dict(scenario_id=s['id'],candidates=candidates,opinions=opinions))
out=dict(round=rnd,purpose='다음 라운드 공동 피드백. 1차 비제안은 0점으로 간주하지 않음.',input_files=files,panels=panels,rows=rows)
(R/f'round{rnd}_feedback.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({'round':rnd,'scenario_count':len(rows),'candidate_pairs':sum(len(r['candidates']) for r in rows),'panels':len(panels)}))
