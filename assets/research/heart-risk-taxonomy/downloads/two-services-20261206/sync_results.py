"""Create the single selected mapping dataset used by all final outputs."""
from pathlib import Path
import json,copy,collections,statistics
P=Path(__file__).resolve().parents[1];O=P/'06_매핑결과'
def select_links(item):
 rank=lambda xs:sorted(xs,key=lambda l:(-l['weight'],l['L4_ID']))
 certain=rank([l for l in item['l4'] if l['status']=='매핑'])[:3]
 review=rank([l for l in item['l4'] if l['status']=='휴먼 검토'])
 chosen=[l for l in review if l['weight']>=.8][:3-len(certain)]
 if not certain and not chosen and review:chosen=review[:1]
 return certain+chosen

def main():
 data=json.loads((O/'final_results.json').read_text());out=copy.deepcopy(data)
 out.pop('all_candidate_links',None)
 out['selection_rule']='시나리오별 최대 3개. 매핑 확실 우선·점수 내림차순·동점 L4 ID 순. 남는 자리에 0.80 이상 휴먼 검토. 확실 항목과 0.80 이상 후보가 없으면 최상위 휴먼 검토 1개.'
 summary={}
 for r in out['results']:
  original=r['l4'];r['l4']=select_links(r)
  assert 1<=len(r['l4'])<=3,r['id']
  r['original_link_count']=len(original)
  for l in r['l4']:l['display_status']='매핑 확실' if l['status']=='매핑' else '휴먼 검토'
  r['l4_status']='휴먼 검토' if any(l['status']=='휴먼 검토' for l in r['l4']) else '매핑'
 for service in ['ADDR','CALL']:
  rs=[r for r in out['results'] if r['service_id']==service];ls=[l for r in rs for l in r['l4']]
  summary[service]=dict(scenarios=len(rs),links=len(ls),unique_L4=len({l['L4_ID'] for l in ls}),L3_status={'매핑':len(rs),'휴먼 검토':0,'미매핑':0},L3_count_basis='최종 선택된 L4의 실제 상위 L3가 있는 시나리오 수',L4_status=dict(collections.Counter(r['l4_status'] for r in rs)),subcategory_status=dict(collections.Counter(r['subcategory']['status'] for r in rs)),mean_weight=statistics.mean(l['weight'] for l in ls),link_status=dict(collections.Counter(l['display_status'] for l in ls)),basis='홈페이지·Excel·CSV·JSON·Markdown 공통 최종 선택 결과')
 (O/'selected_results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
 (O/'selected_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
 print(json.dumps(summary,ensure_ascii=False))
if __name__=='__main__':main()
