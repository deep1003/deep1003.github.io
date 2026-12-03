"""Frozen F1.1 outer validation and full-refit family bootstrap. Tables only."""
import os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
os.environ.setdefault('OMP_NUM_THREADS','1')
from pathlib import Path
import json, argparse,time,traceback,pickle,hashlib
import numpy as np
import pandas as pd
from joblib import Parallel,delayed
from curves import load,fit,four_fits,metric,CANDIDATES,HERE,SOURCE

def evaluate_target(d,model,mode='lomo',store=False):
    target=d[d.alias==model];others=d[d.alias!=model]
    if mode=='forward':
        date=target.release.iloc[0];others=others[others.release<date]
        if others.alias.nunique()<5:return [],[]
    outer,sel=four_fits(others) if mode!='strict' else ({},None)
    rows=[];pred=[]
    for fraction in ('20pct','80pct'):
        for k in range(5):
            cal=target[target.fold==k] if fraction=='20pct' else target[target.fold!=k]
            test=target[target.fold!=k] if fraction=='20pct' else target[target.fold==k]
            if cal.empty or test.empty:raise RuntimeError('Empty outer split')
            fits,selection= four_fits(others[others.fold==k] if fraction=='20pct' else others[others.fold!=k]) if mode=='strict' else (outer,sel)
            for c,curve in fits.items():
                a=curve.calibrate(cal);p=curve.prob(test.x.to_numpy(),a);ll,bs=metric(test,p)
                long=test.x>=np.log2(30)
                longloss=metric(test[long],p[long])[0] if long.any() else np.nan
                rows.append(dict(mode=mode,model=model,candidate=c,calibration=fraction,fold=k,log_loss=ll,brier=bs,test_weight=float(test.w.sum()),long_log_loss=longloss,long_weight=float(test.loc[long,'w'].sum()),knots=selection['knots'],penalty=selection['penalty'],n_train_models=others.alias.nunique(),q_boundary=curve.status['q_boundary']))
                if store:
                    z=test[['alias','task_family','task_id','x','y','w']].copy();z['p']=p;z['candidate']=c;z['calibration']=fraction;z['fold']=k;z['mode']=mode;pred.append(z)
    return rows,pred

def summarize(rows):
    d=pd.DataFrame(rows);out=[]
    for keys,g in d.groupby(['mode','model','candidate','calibration']):
        out.append(dict(zip(['mode','model','candidate','calibration'],keys),log_loss=float(np.average(g.log_loss,weights=g.test_weight)),brier=float(np.average(g.brier,weights=g.test_weight)),long_log_loss=float(np.average(g.long_log_loss.fillna(0),weights=g.long_weight))))
    model=pd.DataFrame(out)
    summary=model.groupby(['mode','candidate','calibration'])[['log_loss','brier','long_log_loss']].mean().reset_index()
    return model,summary

def bootstrap_one(d,b):
    path=HERE/'bootstrap'/f'{b:04d}.json'
    if path.exists():return json.loads(path.read_text())
    rng=np.random.default_rng(202612030000+b);fam=np.array(sorted(d.task_family.unique()));counts=np.bincount(rng.integers(0,len(fam),len(fam)),minlength=len(fam));mult=dict(zip(fam,counts))
    z=d.copy();z['w']=z.w*z.task_family.map(mult);z=z[z.w>0].copy()
    started=time.time()
    try:
        rows=[]
        for m in sorted(z.alias.unique()):
            rr,_=evaluate_target(z,m)
            # Primary inference only 20% calibration; 80% is retained as secondary descriptive output.
            rows.extend(rr)
        md,sm=summarize(rows)
        ans=dict(replicate=b,success=True,seconds=time.time()-started,summary=sm.to_dict('records'))
    except Exception as e:
        ans=dict(replicate=b,success=False,seconds=time.time()-started,error=str(e),traceback=traceback.format_exc())
    path.write_text(json.dumps(ans));return ans

def main():
    ap=argparse.ArgumentParser();ap.add_argument('stage',choices=['point','secondary','bootstrap']);ap.add_argument('--jobs',type=int,default=8);ap.add_argument('--start',type=int,default=0);ap.add_argument('--end',type=int,default=999);args=ap.parse_args();d=load();models=sorted(d.alias.unique())
    if args.stage=='point':
        started=time.time();res=Parallel(n_jobs=args.jobs)(delayed(evaluate_target)(d,m,store=True) for m in models)
        rows=[r for rs,_ in res for r in rs];pd.DataFrame(rows).to_csv(HERE/'CV_FOLDS.csv',index=False)
        pd.concat([p for _,ps in res for p in ps]).to_csv(HERE/'CV_PREDICTIONS.csv.gz',index=False)
        md,sm=summarize(rows);md.to_csv(HERE/'CV_MODEL_RESULTS.csv',index=False);sm.to_csv(HERE/'CV_SUMMARY.csv',index=False)
        fits,sel=four_fits(d)
        with (HERE/'FULL_FITS.pkl').open('wb') as f:pickle.dump(fits,f)
        (HERE/'FULL_FIT_METADATA.json').write_text(json.dumps(dict(selection=sel,curves={c:f.metadata() for c,f in fits.items()},seconds=time.time()-started),indent=2))
        pars=[]
        for c,f in fits.items():
            for m in models:
                a=f.intercept(m);pars.append(dict(candidate=c,model=m,release=d[d.alias==m].release.iloc[0],intercept=a,h50=f.horizon(a,.5),h80=f.horizon(a,.8)))
        pd.DataFrame(pars).to_csv(HERE/'FULL_MODEL_PARAMETERS.csv',index=False);print(sm.to_string(index=False),flush=True)
    elif args.stage=='secondary':
        rows=[]
        for mode in ('forward','strict'):
            res=Parallel(n_jobs=args.jobs)(delayed(evaluate_target)(d,m,mode) for m in models)
            rows.extend(r for rs,_ in res for r in rs)
            print(mode,'completed',flush=True)
        pd.DataFrame(rows).to_csv(HERE/'SECONDARY_FOLDS.csv',index=False);md,sm=summarize(rows);md.to_csv(HERE/'SECONDARY_MODEL_RESULTS.csv',index=False);sm.to_csv(HERE/'SECONDARY_SUMMARY.csv',index=False)
        # Developer exclusion is a sensitivity, not a three-cluster uncertainty interval.
        d['developer']=d.alias.map(lambda m:'Anthropic' if m.startswith('Claude') else ('Google' if m.startswith('Gemini') else 'OpenAI'))
        ans=[]
        for dev in sorted(d.developer.unique()):
            f,s=four_fits(d[d.developer!=dev])
            for c,v in f.items():ans.append(dict(excluded=dev,candidate=c,metadata=v.metadata()))
        (HERE/'DEVELOPER_EXCLUSION.json').write_text(json.dumps(ans,indent=2));print(sm.to_string(index=False),flush=True)
    else:
        (HERE/'bootstrap').mkdir(exist_ok=True)
        res=Parallel(n_jobs=args.jobs,return_as='generator_unordered')(delayed(bootstrap_one)(d,b) for b in range(args.start,args.end))
        n=0
        for r in res:
            n+=1
            if n%5==0 or not r['success']:print('bootstrap',n,'last',r['replicate'],'success',r['success'],'seconds',round(r['seconds'],1),flush=True)
    manifest={'source':str(SOURCE),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),'protocol':str(HERE.parent/'103_final_research_model_20261202/F1_1/FINAL_MATHEMATICAL_MODEL_F1_1_20261202.md'),'models':20,'runs':int(d.runs.sum()),'tasks':int(d.task_id.nunique()),'families':int(d.task_family.nunique()),'aggregated_rows':len(d),'holdout_accessed':False,'Korean_inputs_fixed':True}
    (HERE/'INPUT_MANIFEST.json').write_text(json.dumps(manifest,indent=2))
if __name__=='__main__':main()
