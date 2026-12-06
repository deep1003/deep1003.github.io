from pathlib import Path
import json,re,hashlib,math,collections,csv
P=Path(__file__).resolve().parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
tax=json.loads((P/'02_택소노미_원본/taxonomy_snapshot.json').read_text())
cards=[dict(domain=d,**r) for d,rs in tax['domains'].items() for r in rs]
(P/'05_분석/l4_cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2))
services=[('ADDR','주소일괄변경 Agent','주소일괄변경_Agent','인증된 이용자의 주소 변경 상담·신청·조회·취소·결과 확인 및 제휴 서비스 일괄 변경'),('CALL','이음큐브 통화서비스','이음큐브_통화서비스','음성 전화를 통한 생성형 AI 대화 및 리마인더, 디지털 취약계층 접근성')]
scenarios=[]
for prefix,service,folder,context in services:
 f=next((P/'01_원본'/folder).glob('*.md'));lines=f.read_text().splitlines()
 for no,line in enumerate(lines,1):
  if not line.startswith('|'):continue
  cells=[re.sub(r'\*\*|\u00a0','',x.strip()) for x in line.strip('|').split('|')]
  if prefix=='ADDR' and len(cells)>=7 and cells[0].isdigit():
   sid=prefix+'-'+cells[0].zfill(2);name,scenario,impact,affected,mitigation=cells[1:6];source_id=cells[0]
  elif prefix=='CALL' and len(cells)>=6 and 16<=no<=23 and cells[0] not in ['구분'] and not cells[0].startswith('---'):
   if '잠재리스크 시나리오' in cells[1]:continue
   sid=prefix+'-'+str(sum(x['service_id']==prefix for x in scenarios)+1).zfill(2);name,scenario,impact,affected,mitigation=cells[:5];source_id=None
  else:continue
  if not name or name.startswith('---'):continue
  words=re.findall(r'[가-힣A-Za-z][가-힣A-Za-z0-9·-]{1,}',name+' '+scenario)
  scenarios.append(dict(id=sid,service_id=prefix,service=service,source_id=source_id,id_origin='원문 번호' if source_id else '표 행 순서에 따라 부여한 작업 ID',name=name,scenario=scenario,keywords=list(dict.fromkeys(words))[:20],service_context=context,impact=impact,affected=affected,mitigation_context=mitigation,source_file=str(f.relative_to(P)),source_line=no,source_sha256=sha(f)))
assert len(scenarios)==16,len(scenarios)
(P/'05_분석/scenarios.json').write_text(json.dumps(scenarios,ensure_ascii=False,indent=2))
# Character bigrams/trigrams handle Korean without an external tokenizer.
def features(s):
 s=re.sub(r'\s+',' ',s.lower())
 return collections.Counter(s[i:i+n] for n in [2,3] for i in range(len(s)-n+1) if not s[i:i+n].isspace())
docs=[c['L4_Title_ko']+' '+c['L4_Description_ko']+' '+c['L3_Title_ko'] for c in cards]+[s['name']+' '+s['scenario']+' '+s['service_context']+' '+s['impact'] for s in scenarios]
counts=[features(s) for s in docs];df=collections.Counter(k for c in counts for k in c);N=len(docs)
vec=[]
for c in counts:
 v={k:(1+math.log(n))*(math.log((N+1)/(df[k]+1))+1) for k,n in c.items()};norm=math.sqrt(sum(x*x for x in v.values()));vec.append({k:x/norm for k,x in v.items()})
out=[]
for i,s in enumerate(scenarios):
 q=vec[len(cards)+i];scores=[sum(v.get(k,0)*x for k,x in q.items()) for v in vec[:len(cards)]]
 ranked=sorted(range(len(cards)),key=lambda j:(-scores[j],cards[j]['L4_ID']))[:20]
 out.append(dict(scenario_id=s['id'],candidates=[dict(L4_ID=cards[j]['L4_ID'],title=cards[j]['L4_Title_ko'],cosine=round(scores[j],6)) for j in ranked]))
(P/'05_분석/tfidf_candidates.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
print(json.dumps({'scenarios':[(s['id'],s['name']) for s in scenarios],'cards':len(cards)},ensure_ascii=False))
