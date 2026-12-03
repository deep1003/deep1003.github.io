"""Numerical and data I/O checks only. This module never renders figures."""
import json,pickle
import numpy as np
import pandas as pd
from scipy.optimize import minimize_scalar
from curves import HERE,load,fit,metric

def main():
    d=load();checks={}
    with (HERE/'FULL_FITS.pkl').open('rb') as fp:fits=pickle.load(fp)
    checks['runs']=int(d.runs.sum());checks['families']=int(d.task_family.nunique());checks['models']=d.alias.nunique()
    checks['curve_checks']={}
    for c,f in fits.items():
        x=np.linspace(-15,30,1000);m=f.names[-1];a=f.intercept(m);p=f.prob(x,a)
        assert np.all(np.diff(p)<=1e-10) and np.all((p>=0)&(p<=1))
        h=f.horizon(a);assert abs(f.prob(np.array([np.log2(h)]),a)[0]-.5)<1e-8
        cal=d[(d.alias==m)&(d.fold==0)];aa=f.calibrate(cal)
        opt=minimize_scalar(lambda b:metric(cal,f.prob(cal.x.to_numpy(),b))[0],bounds=(-30,30),method='bounded',options={'xatol':1e-10})
        diff=abs(aa-opt.x);assert diff<1e-5,(c,aa,opt.x)
        checks['curve_checks'][c]={'monotone':True,'range_0_1':True,'h50_identity':True,'intercept_independent_optimizer_difference':diff}
    now=pd.read_csv(HERE/'CV_MODEL_RESULTS.csv');old=pd.read_csv(HERE.parent/'100_metr_common_slope_20261202/CV_MODEL_RESULTS.csv');old=old[old.method=='Common slope']
    merged=now[now.candidate=='C0'].merge(old,on=['model','calibration'],suffixes=('_new','_old'))
    maxdiff=float(abs(merged.log_loss_new-merged.log_loss_old).max());assert maxdiff<1e-5
    checks['C0_existing_CV_max_logloss_difference']=maxdiff
    k=json.loads((HERE/'KOREAN_RESULTS.json').read_text());checks['Korean_QA']=k['QA']
    for c in fits:
        a=pd.read_csv(HERE/f'LAMBDA_{c}.csv',index_col=0);r=pd.read_csv(HERE/f'RESIDUAL_{c}.csv',index_col=0);assert a.shape==(162,57)
        assert a.iloc[:,:14].isna().all().all() and a.iloc[:,14:].notna().all().all();assert (a.min(axis=1)>=0).all()
        checks[c+'_missing_preserved']=True
    checks['graphs_rendered_by_validation']=0
    (HERE/'QA.json').write_text(json.dumps(checks,indent=2));print(json.dumps(checks,indent=2))
if __name__=='__main__':main()
