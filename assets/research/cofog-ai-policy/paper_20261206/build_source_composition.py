from pathlib import Path
import argparse,hashlib,json
import pandas as pd

def main(registry,units,complete,output):
    output.mkdir(parents=True,exist_ok=True)
    r,u,c=[pd.read_parquet(p) for p in [registry,units,complete]]
    assert len(r)==73651 and len(u)==70539 and len(c)==70456
    keys=['dpa_full','oecd','policy_commons','stp']; flow=[];composition=[]
    for key in keys:
        nr,nu,nc=[int(d.dataset_id.eq(key).sum()) for d in [r,u,c]]
        flow.append(dict(source={'dpa_full':'DPA','oecd':'OECD.AI','policy_commons':'Policy Commons','stp':'STP'}[key],mapping_rows=nr,period_units=nu,complete_units=nc,incomplete_units=nu-nc,complete_share=100*nc/len(c)))
        for kor in [True,False]:
            for period in ['P1','P2']:
                subset=c[(c.country.eq('KOR')==kor)&c.period.eq(period)]
                n=int(subset.dataset_id.eq(key).sum())
                composition.append(dict(source=key,group='Korea' if kor else 'Reference22',period=period,n=n,denominator=len(subset),percent=100*n/len(subset)))
    pd.DataFrame(flow).to_csv(output/'TABLE1_FLOW_BY_SOURCE.csv',index=False)
    pd.DataFrame(composition).to_csv(output/'TABLE1_SOURCE_COMPOSITION.csv',index=False)
    (output/'INPUT_HASHES.json').write_text(json.dumps({str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [registry,units,complete]},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ['registry','units','complete','output']:p.add_argument('--'+name,type=Path,required=True)
    main(**vars(p.parse_args()))
