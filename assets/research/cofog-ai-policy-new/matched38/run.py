import pandas as pd,numpy as np
from pathlib import Path
o=Path('public');o.mkdir(exist_ok=True)
a=pd.read_parquet('input.parquet')
K=[f'K{i:02d}' for i in range(1,7)]
u=a.groupby(['src','i','p','unit'],as_index=False)[K].max()
print(u.groupby('src').unit.nunique(),u.groupby('src').size())
N=u.groupby(['src','i','p']).size().unstack(fill_value=0)
O,D=[set(N.loc[k].loc[lambda x:x.min(axis=1)>0].index) for k in ['oecd','dpa']]
print(len(O),len(D),D-O,O&D)
N.unstack(0).fillna(0).astype(int).to_csv(o/'coverage.csv')
results=[];scores=[]
def calc(label,cs,ratio,exclude=False):
 g=u if not exclude else a[a.y<2026].groupby(['src','i','p','unit'],as_index=False)[K].max()
 g=g[g.i.isin(cs)&g.src.isin(ratio)].copy()
 cnt=g.groupby(['i','p','src']).size().unstack(['p','src'],fill_value=0)
 assert cnt.shape==(len(cs),2*len(ratio)) and cnt.min().min()>0
 g['w']=g.src.map(ratio)/g.groupby(['i','p','src']).unit.transform('size')
 z=g[K].mul(g.w,axis=0).groupby([g.i,g.p]).sum()*100
 assert np.allclose(g.groupby(['i','p']).w.sum(),1)
 kr=z.loc['KOR'];others=z.drop('KOR').groupby(level=1).mean();gap=kr-others
 rec=[label,len(cs),len(g),g.unit.nunique(),*(gap.iloc[1]-gap.iloc[0])]
 results.append(rec)
 print(label,len(cs),len(g),g.unit.nunique(),(gap.iloc[1]-gap.iloc[0]).round(2).tolist())
 scores.append(z.reset_index().assign(design=label))
 if label in ['OECD','both']:
  g.to_parquet(label+'.parquet')
  print('kr',kr.round(2).to_numpy(),'gap',gap.round(2).to_numpy())
  ix,keys=pd.factorize(g.unit);rng=np.random.default_rng(19023)
  from scipy.sparse import csr_matrix
  ix2,pairs=pd.factorize(pd.MultiIndex.from_frame(g[['i','p']]))
  W=csr_matrix((g.w,(ix2,np.arange(len(g)))))
  out=[]
  for j in range(100):
   r=rng.exponential(size=(len(keys),20))[ix]
   if label=='both':
    r/=pd.DataFrame(r).groupby([g.i.values,g.p.values,g.src.values]).transform('mean').values
   z1=np.stack([(W@(r*g[k].values[:,None]))/(W@r) for k in K],axis=2)
   gaps=[z1[(pairs.get_level_values(0)=='KOR')&(pairs.get_level_values(1)==p)][0]-z1[(pairs.get_level_values(0)!='KOR')&(pairs.get_level_values(1)==p)].mean(0) for p in range(2)]
   out.append((gaps[1]-gaps[0])*100)
  R=np.vstack(out);delta=gap.iloc[1]-gap.iloc[0]
  from statsmodels.stats.multitest import multipletests
  pv=(1+(abs(R-delta.values)>=abs(delta.values)).sum(0))/2001
  table=pd.DataFrame(dict(kr0=kr.loc[0],kr1=kr.loc[1],peer0=others.loc[0],peer1=others.loc[1],pre=gap.loc[0],post=gap.loc[1],delta=delta,lo=np.percentile(R,2.5,0),hi=np.percentile(R,97.5,0),holm=multipletests(pv,method='holm')[1]))
  print(table.round(3).to_string());table.to_csv(o/(label+'.csv'))
calc('OECD',O,{'oecd':1})
calc('both',D&O,{'oecd':.5,'dpa':.5})
calc('O_intersection',D&O,{'oecd':1})
calc('D_intersection',D&O,{'dpa':1})
calc('DPA',D,{'dpa':1})
calc('70_30',D&O,{'oecd':.7,'dpa':.3})
calc('min5',set(N.loc['oecd'].loc[lambda x:x.min(axis=1)>=5].index),{'oecd':1})
calc('orig23',O&set(pd.read_parquet('../balanced_v2/screened23.parquet').i),{'oecd':1})
for l,cs,weights in [('O_no26',O,{'oecd':1}),('both_no26',D&O,{'oecd':.5,'dpa':.5})]:
 cnt=a[a.src.isin(weights)&(a.y<2026)].groupby(['i','src','p']).size().groupby(level=0).size()
 calc(l,cs&set(cnt[cnt==2*len(weights)].index),weights,True)
pd.DataFrame(results,columns=['design','countries','observations','unique_units']+K).to_csv(o/'designs.csv',index=False)
pd.concat(scores).to_csv(o/'scores.csv',index=False)
coverage=N.unstack(0).fillna(0).astype(int)
coverage.columns=[f'{src}_{p}' for p,src in coverage.columns]
coverage.to_csv(o/'coverage.csv')
u1=u[((u.src=='oecd')&u.i.isin(O))|((u.src=='dpa')&u.i.isin(D))].copy()
assert u1.i.nunique()==36
u1['within']=1/u1.groupby(['i','p','src']).unit.transform('size')
q=u1.groupby(['i','src','p'])[K].mean()*100
change=q.xs(1,level='p')-q.xs(0,level='p')
pairs=change.drop('KOR').copy()
for (i,s) in pairs.index:pairs.loc[(i,s)]=change.loc[('KOR',s)]-change.loc[(i,s)]
pairs.groupby(level=0).mean().to_csv(o/'paired.csv')
print(len(u1),u1.unit.nunique(),pairs.groupby(level=0).mean().mean().round(2))
u1.to_parquet('pair_input.parquet')
print('missing',set(coverage.index)-(O|D))
x=u[u.i.isin(O)&(u.src=='oecd')].copy()
x.loc[x.i.eq('KOR'),'K03']=0
print('weak',x.groupby(['i','p']).K03.mean().unstack().drop('KOR').diff(axis=1)[1].mean()*-100)
