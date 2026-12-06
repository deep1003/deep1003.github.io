"""Arithmetic analysis of existing23 plus newly same-protocol classified OECD rows."""
from pathlib import Path
import argparse,json,hashlib,sys,platform
import numpy as np,pandas as pd
from scipy import sparse
from statsmodels.stats.multitest import multipletests
O=Path(__file__).resolve().parents[1];OLD=O.parent/'41_codex_two_round_execution_20261205_r2';C=['C01','C02','C03','C04','C05','C06','C08','C10'];K=[f'K{i:02}' for i in range(1,7)];COLS=C+K

def aggregate(frame,cats,parent=False):
 d=frame.copy();has=d.dataset_id.eq('dpa_full')&d.dpa_intervention_id.notna();ids=d.dpa_intervention_id.map(lambda x:str(int(x)) if pd.notna(x) else '')
 d['analysis_unit_id']='ROW:'+d.input_row_id+':'+d.country+':'+d.period;d.loc[has,'analysis_unit_id']='DPA:'+ids[has]+':'+d.loc[has,'country']+':'+d.loc[has,'period'];d['cluster_id']='DOC:'+d.document_id.astype(str);d.loc[has,'cluster_id']='DPA:'+ids[has]
 ag={x:'max' for x in cats};ag.update({x:'first' for x in ['country','period','dataset_id','cluster_id','input_row_id','document_id']});ag.update({'parent_C10':'max'} if parent else {'C00':'max','R00':'max'})
 g=d.groupby('analysis_unit_id',sort=False).agg(ag).reset_index();g['record_count']=d.groupby('analysis_unit_id',sort=False).size().to_numpy();g['any_mapping_missing']=g[cats].isna().any(axis=1);return g

def metrics(x):
 with np.errstate(divide='ignore',invalid='ignore'):
  return dict(functional_composition=100*x[...,:8]/x[...,:8].sum(axis=-1,keepdims=True),social_composition=100*x[...,8:]/x[...,8:].sum(axis=-1,keepdims=True),whole_corpus_attention=100*x)

def analyze(d,out,independent=False):
 countries=sorted(json.loads((O/'00_spec/OECD_MEMBERS_20261206.json').read_text())['members']);n=len(countries);lookup={(c,t):i for i,(t,c) in enumerate((t,c) for t in ['P1','P2'] for c in countries)};cells=np.array([lookup[c,t] for c,t in zip(d.country,d.period)]);cl,names=pd.factorize(d.cluster_id,sort=True);vals=np.c_[d[COLS].to_numpy(),np.ones(len(d))];nv=15
 mat=sparse.csr_matrix((vals.ravel(),(np.repeat(cl,nv),np.repeat(cells,nv)*nv+np.tile(np.arange(nv),len(d)))),shape=(len(names),2*n*nv));total=np.asarray(mat.sum(axis=0)).reshape(2,n,nv);base=np.divide(total[...,:14],total[...,14,None],out=np.full((2,n,14),np.nan),where=total[...,14,None]>0)
 rng=np.random.default_rng(20261205);samples=[]
 for start in range(0,2000,50):
  z=rng.poisson(1,size=(50,len(names))).astype(np.float32);v=np.asarray(z@mat).reshape(50,2,n,nv);samples.append(np.divide(v[...,:14],v[...,14,None],out=np.full(v[...,:14].shape,np.nan),where=v[...,14,None]>0))
 samples=np.concatenate(samples);kr=countries.index('KOR');rows=[];cr=[];support=[]
 for method,x in metrics(base).items():
  cats=C if method=='functional_composition' else K if method=='social_composition' else COLS;valid_country=np.isfinite(x).all(axis=(0,2));refs=[i for i,c in enumerate(countries) if c!='KOR' and valid_country[i]];assert valid_country[kr] and refs
  support.append(dict(metric=method,reference_count=len(refs),reference_countries=[countries[i] for i in refs],excluded_countries=[countries[i] for i in range(n) if not valid_country[i]],paired_period_support=True));y=metrics(samples)[method];g=x[:,kr]-x[:,refs].mean(axis=1);bg=y[:,:,kr]-y[:,:,refs].mean(axis=2)
  for ti,t in enumerate(['P1','P2']):
   for ci,country in enumerate(countries):
    for j,cat in enumerate(cats):cr.append(dict(metric=method,period=t,country=country,category=cat,value=x[ti,ci,j],N=int(total[ti,ci,14])))
  for ti,t in enumerate(['P1','P2','change']):
   point=g[ti] if ti<2 else g[1]-g[0];boot=bg[:,ti] if ti<2 else bg[:,1]-bg[:,0]
   for j,cat in enumerate(cats):
    v=boot[:,j];v=v[np.isfinite(v)];p=(1+np.sum(np.abs(v-point[j])>=abs(point[j])))/(len(v)+1)
    rows.append(dict(metric=method,period=t,category=cat,korea=x[ti,kr,j] if ti<2 else np.nan,reference=x[ti,refs,j].mean() if ti<2 else np.nan,gap=point[j],lo=np.quantile(v,.025),hi=np.quantile(v,.975),p_centered_bootstrap=p,valid_bootstrap=len(v),reference_countries=len(refs)))
 res=pd.DataFrame(rows)
 for _,idx in res.groupby(['metric','period']).groups.items():
  res.loc[idx,'p_holm']=multipletests(res.loc[idx,'p_centered_bootstrap'],method='holm')[1];res.loc[idx,'q_bh']=multipletests(res.loc[idx,'p_centered_bootstrap'],method='fdr_bh')[1]
 res['holm_significant']=res.p_holm.lt(.05);res.to_csv(out/'results.csv',index=False);pd.DataFrame(cr).to_csv(out/'country_metrics.csv',index=False);(out/'metric_support.json').write_text(json.dumps(support,indent=2));(out/'bootstrap.json').write_text(json.dumps(dict(B=2000,seed=20261205,clusters=len(names),cluster_rule='global DOC document_id or DPA policy_id; shared across countries and periods',interval='percentile 95%',sign='Korea minus equal-country reference',multiple_comparison_family='metric x period; Holm and BH',valid_resamples_min=int(res.valid_bootstrap.min())),indent=2));return res

def main(out):
 out.mkdir(parents=True,exist_ok=True);inputs=[]
 def read(p):
  inputs.append(dict(path=str(p),sha256=hashlib.sha256(p.read_bytes()).hexdigest()));return pd.read_parquet(p)
 c=pd.concat([read(OLD/'04_round1_mapping/ROW_MAPPING_WIDE_FINAL.parquet'),read(O/'04_round1_mapping/ROW_MAPPING_WIDE_FINAL.parquet')],ignore_index=True);k=pd.concat([read(OLD/'06_round2_mapping/ROW_MAPPING_WIDE_FINAL.parquet'),read(O/'06_round2_mapping/ROW_MAPPING_WIDE_FINAL.parquet')],ignore_index=True)
 assert c.input_row_id.is_unique and k.input_row_id.is_unique and len(c)==80155;assert len(c[c.country.eq('KOR')])==7070;assert set(c.country)==set(json.loads((O/'00_spec/OECD_MEMBERS_20261206.json').read_text())['members'])
 a=aggregate(c,C);b=aggregate(k,K,True);a.to_parquet(out/'ALL38_PERIOD_UNITS_PRIVATE.parquet',index=False);b.to_parquet(out/'SOCIAL_PERIOD_UNITS_PRIVATE.parquet',index=False);d=a.merge(b[['analysis_unit_id','any_mapping_missing']+K],on='analysis_unit_id',how='left',suffixes=('','_child'),validate='one_to_one');d['structural_K_zero']=d.C10.eq(0);d.loc[d.structural_K_zero,K]=0
 d['exclude_parent_missing']=d[C].isna().any(axis=1);d['exclude_child_missing']=~d.exclude_parent_missing & d.C10.gt(0) & d[K].isna().any(axis=1);d['complete']=~d.exclude_parent_missing&~d.exclude_child_missing;d['exclusion_reason']=np.select([d.exclude_parent_missing,d.exclude_child_missing],['functional_weight_indeterminate','positive_C10_child_indeterminate'],default='included_common_complete')
 coverage=d.groupby(['country','period']).agg(period_units=('analysis_unit_id','size'),valid_N=('complete','sum'),parent_missing=('exclude_parent_missing','sum'),child_missing=('exclude_child_missing','sum'),structural_zero_units=('structural_K_zero','sum')).reset_index();coverage['excluded_units']=coverage.period_units-coverage.valid_N;coverage['small_N_under30']=coverage.valid_N<30;coverage=coverage.merge(c.groupby(['country','period']).size().rename('input_rows').reset_index(),on=['country','period']);coverage['dedup_reduction']=coverage.input_rows-coverage.period_units
 comp=d[d.complete].copy();sums=comp.groupby(['country','period'])[COLS].sum().reset_index();aux=comp.assign(C10_positive=comp.C10.gt(0),K_positive=comp[K].sum(axis=1).gt(0)).groupby(['country','period']).agg(C10_positive_units=('C10_positive','sum'),K_positive_units=('K_positive','sum'),valid_structural_zero_units=('structural_K_zero','sum')).reset_index();coverage=coverage.merge(aux,on=['country','period']);coverage=coverage.merge(sums,on=['country','period']);coverage['functional_denominator_zero']=coverage[C].sum(axis=1).eq(0);coverage['social_denominator_zero']=coverage[K].sum(axis=1).eq(0);coverage['social_weight_mass']=coverage[K].sum(axis=1);coverage['small_social_mass_under10']=coverage.social_weight_mass.lt(10);coverage.to_csv(out/'COUNTRY_PERIOD_COVERAGE.csv',index=False)
 d[['country','period','dataset_id','exclusion_reason','analysis_unit_id']].groupby(['country','period','dataset_id','exclusion_reason']).size().rename('units').reset_index().to_csv(out/'EXCLUSION_COUNTS.csv',index=False)
 comp.to_parquet(out/'COMMON_COMPLETE_PRIVATE.parquet',index=False);res=analyze(comp,out)
 old=pd.read_csv(OLD/'13_reproducible_paper_20261206/replay/run1/main_results.csv');comparison=res.merge(old,on=['metric','period','category'],suffixes=('_OECD38','_welfare23'),validate='one_to_one');comparison['same_direction']=np.sign(comparison.gap_OECD38)==np.sign(comparison.gap_welfare23);comparison['same_Holm_significance']=comparison.p_holm_OECD38.lt(.05)==comparison.p_holm_welfare23.lt(.05);comparison.to_csv(out/'COMPARISON_WITH_MAIN23.csv',index=False)
 codes=json.loads((O/'00_spec/CATEGORY_CODEBOOK_FINAL.json').read_text());names={x['category_id']:x for x in codes};names['K02']={**names['K02'],'name_ko':'보건'}
 for f in ['results.csv','country_metrics.csv','COMPARISON_WITH_MAIN23.csv']:
  z=pd.read_csv(out/f);z['category_name_ko']=z.category.map(lambda x:names[x]['name_ko']);z['category_name_en']=z.category.map(lambda x:names[x]['name_en']);z.to_csv(out/f,index=False)
 (out/'INPUT_HASHES.json').write_text(json.dumps(inputs,indent=2));(out/'ENVIRONMENT.json').write_text(json.dumps(dict(python=sys.version,platform=platform.platform(),numpy=np.__version__,pandas=pd.__version__),indent=2));summary=dict(input_rows=len(c),countries=int(c.country.nunique()),period_units=len(a),common_complete=len(comp),valid_countries=int(comp.country.nunique()),period_valid_N=comp.groupby('period').size().to_dict(),all38_have_rows_in_each_period=bool(coverage.shape[0]==76),smallest_N=int(coverage.valid_N.min()),gap_cells=len(res),same_direction_count=int(comparison.same_direction.sum()),same_Holm_significance_count=int(comparison.same_Holm_significance.sum()),comparison_cells=len(comparison));(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary),flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=O/'07_analysis');main(p.parse_args().output)
