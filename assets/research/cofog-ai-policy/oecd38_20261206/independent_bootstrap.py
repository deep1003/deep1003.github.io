"""Independent cluster resampling implementation using bincount, not the production sparse matrix."""
from pathlib import Path
import json,time
import numpy as np,pandas as pd
from statsmodels.stats.multitest import multipletests
O=Path(__file__).resolve().parents[1];OUT=O/'08_independent_replay';OUT.mkdir(exist_ok=True);C=['C01','C02','C03','C04','C05','C06','C08','C10'];K=[f'K{i:02}' for i in range(1,7)];cats=C+K
u=pd.read_parquet(OUT/'INDEPENDENT_UNITS_PRIVATE.parquet');countries=sorted(json.loads((O/'00_spec/OECD_MEMBERS_20261206.json').read_text())['members']);n=len(countries);cell=np.array([countries.index(c)+(0 if p=='P1' else n) for c,p in zip(u.country,u.period)]);cluster_names=sorted(u.independent_cluster.unique());index={v:i for i,v in enumerate(cluster_names)};clusters=u.independent_cluster.map(index).to_numpy();vals=u[cats].to_numpy();rng=np.random.default_rng(20261205);draws=np.empty((2000,2,n,14));tick=time.time()
for b in range(2000):
 z=rng.poisson(1,size=len(cluster_names));weights=z[clusters];counts=np.bincount(cell,weights=weights,minlength=2*n);sums=np.stack([np.bincount(cell,weights=weights*vals[:,j],minlength=2*n) for j in range(14)],axis=-1)
 means=np.divide(sums,counts[:,None],out=np.full(sums.shape,np.nan),where=counts[:,None]>0);draws[b]=means.reshape(2,n,14)
 if b%250==0:(OUT/'PROGRESS.json').write_text(json.dumps(dict(completed=b,expected=2000,seconds=time.time()-tick)))
count=np.bincount(cell,minlength=2*n);sums=np.stack([np.bincount(cell,weights=vals[:,j],minlength=2*n) for j in range(14)],axis=-1);point=np.divide(sums,count[:,None],out=np.full(sums.shape,np.nan),where=count[:,None]>0).reshape(2,n,14);kr=countries.index('KOR');rows=[]
for name,idx in [('functional_composition',list(range(8))),('social_composition',list(range(8,14))),('whole_corpus_attention',list(range(14)))]:
 x=point[...,idx];y=draws[...,idx]
 with np.errstate(divide='ignore',invalid='ignore'):
  if name!='whole_corpus_attention':x=100*x/x.sum(axis=-1,keepdims=True);y=100*y/y.sum(axis=-1,keepdims=True)
  else:x=100*x;y=100*y
 valid=np.isfinite(x).all(axis=(0,2));ref=[i for i,c in enumerate(countries) if c!='KOR' and valid[i]];g=x[:,kr]-x[:,ref].mean(axis=1);bg=y[:,:,kr]-y[:,:,ref].mean(axis=2)
 for ti,t in enumerate(['P1','P2','change']):
  a=g[ti] if ti<2 else g[1]-g[0];v=bg[:,ti] if ti<2 else bg[:,1]-bg[:,0]
  for j,ci in enumerate(idx):
   z=v[:,j];z=z[np.isfinite(z)];rows.append(dict(metric=name,period=t,category=cats[ci],gap=a[j],lo=np.quantile(z,.025),hi=np.quantile(z,.975),p_centered_bootstrap=(1+np.sum(np.abs(z-a[j])>=abs(a[j])))/(len(z)+1),valid_bootstrap=len(z)))
r=pd.DataFrame(rows)
for _,ix in r.groupby(['metric','period']).groups.items():r.loc[ix,'p_holm']=multipletests(r.loc[ix,'p_centered_bootstrap'],method='holm')[1];r.loc[ix,'q_bh']=multipletests(r.loc[ix,'p_centered_bootstrap'],method='fdr_bh')[1]
r.to_csv(OUT/'independent_results.csv',index=False);(OUT/'ENVIRONMENT.json').write_text(json.dumps(dict(B=2000,seed=20261205,implementation='independent per-replicate bincount cluster aggregation; no imports from production estimator',seconds=time.time()-tick,clusters=len(cluster_names)),indent=2));print('INDEPENDENT BOOTSTRAP COMPLETE',time.time()-tick,flush=True)
