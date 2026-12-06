"""Point diagnostics on frozen row weights; no new inference or invented SE/CI."""
from pathlib import Path
import pandas as pd,numpy as np,json,importlib.util
O=Path(__file__).resolve().parents[1];OLD=O.parent/'41_codex_two_round_execution_20261205_r2';P=O/'15_direct_attention_revision';K=[f'K{i:02}' for i in range(1,7)];C=['C01','C02','C03','C04','C05','C06','C08','C10']
spec=importlib.util.spec_from_file_location('frozen_aggregate',O/'scripts/analyze_extension.py');mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
c=pd.read_parquet(OLD/'04_round1_mapping/ROW_MAPPING_WIDE_FINAL.parquet');k=pd.read_parquet(OLD/'06_round2_mapping/ROW_MAPPING_WIDE_FINAL.parquet');rows=c.merge(k[['input_row_id']+K],on='input_row_id',how='left',validate='one_to_one');rows.loc[rows.C10.eq(0),K]=0;rows['parent_C10']=rows.C10
countries=sorted(rows.country.unique());results=[];counts=[]
def units(r):
 a=mod.aggregate(r,C);b=mod.aggregate(r,K,parent=True);z=a.merge(b[['analysis_unit_id']+K],on='analysis_unit_id',validate='one_to_one');return z.dropna(subset=C+K)
def point(u,test):
 n=u.groupby(['country','period']).size();v=u.groupby(['country','period'])[K].sum().div(n,axis=0)*100
 assert v.shape[0]==46,test
 for t in ['P1','P2']:
  a=v.xs(t,level='period');g=a.loc['KOR']-a.drop('KOR').mean()
  for k in K:results.append(dict(test=test,period=t,category=k,gap=float(g[k]),uncertainty='not_estimated',reference_countries=22))
 for k in K:
  z=[r['gap'] for r in results if r['test']==test and r['category']==k];results.append(dict(test=test,period='change',category=k,gap=z[1]-z[0],uncertainty='not_estimated',reference_countries=22))
 counts.extend([dict(test=test,country=c,period=t,N=int(n0)) for (c,t),n0 in n.items()])
u=units(rows);old=pd.read_parquet(OLD/'13_reproducible_paper_20261206/replay/run1/COMMON_COMPLETE_PRIVATE.parquet');assert set(u.analysis_unit_id)==set(old.analysis_unit_id);a=u.set_index('analysis_unit_id').loc[old.analysis_unit_id,K];assert np.allclose(a.to_numpy(),old[K].to_numpy(),atol=0,rtol=0)
point(u,'baseline')
point(units(rows[rows.year<=2025]),'exclude_2026')
point(units(rows[rows.dataset_id!='dpa_full']),'exclude_DPA')
pc=[x for x in rows.dataset_id.unique() if 'comm' in str(x).lower() or str(x).lower()=='pc'];assert len(pc)==1,pc
point(units(rows[rows.dataset_id!=pc[0]]),'exclude_PolicyCommons')
point(units(rows[~rows.title_only.fillna(False)]),'exclude_title_only')
# Common-source standardisation, fixed pooled source weights across all countries and periods.
sizes=u.groupby(['country','period','dataset_id']).size().rename('N');common=[]
for source in u.dataset_id.unique():
 try:ok=sizes.xs(source,level='dataset_id').shape[0]==46
 except KeyError:ok=False
 if ok:common.append(source)
assert common
mass=u[u.dataset_id.isin(common)].dataset_id.value_counts(normalize=True);within=u[u.dataset_id.isin(common)].groupby(['country','period','dataset_id'])[K].mean()*100;standard=within.mul(within.index.get_level_values('dataset_id').map(mass).to_numpy(),axis=0).groupby(['country','period']).sum()
for t in ['P1','P2']:
 z=standard.xs(t,level='period');gap=z.loc['KOR']-z.drop('KOR').mean()
 for k in K:results.append(dict(test='source_standardised',period=t,category=k,gap=float(gap[k]),uncertainty='not_estimated',reference_countries=22))
for k in K:
 z=[r['gap'] for r in results if r['test']=='source_standardised' and r['category']==k];results.append(dict(test='source_standardised',period='change',category=k,gap=z[1]-z[0],uncertainty='not_estimated',reference_countries=22))
pd.DataFrame(results).to_csv(P/'DIRECT_SOURCE_SENSITIVITY.csv',index=False);pd.DataFrame(counts).to_csv(P/'DIRECT_SOURCE_SENSITIVITY_COVERAGE.csv',index=False);(P/'DIRECT_SOURCE_STANDARDISATION.json').write_text(json.dumps(dict(common_sources=common,fixed_pooled_source_weights=mass.to_dict(),method='source-specific mean weight over all complete units; common source intersection across 23 countries x 2 periods; same pooled source weights in each cell',uncertainty='point diagnostics only; no CI/SE/p',baseline_N=len(u),baseline_weights_match=True),indent=2));print(len(u),common,mass.to_dict())
