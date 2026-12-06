"""Independent frozen-vector reconstruction and arithmetic checks, then same-code replay comparison."""
from pathlib import Path
import json,hashlib,subprocess,sys
import pandas as pd,numpy as np
O=Path(__file__).resolve().parents[1];OLD=O.parent/'41_codex_two_round_execution_20261205_r2';C=['C01','C02','C03','C04','C05','C06','C08','C10'];K=[f'K{i:02}' for i in range(1,7)];checks=[]
def check(name,ok,detail=None):checks.append(dict(check=name,passed=bool(ok),detail=detail));assert ok,(name,detail)
for level,folder,codes in [('C','04_round1_mapping',C+['C00','R00']),('K','06_round2_mapping',K)]:
 decisions={}
 for phase in ['primary','adjudication']:
  p=O/folder/phase/'DECISIONS.parquet'
  if p.exists():
   for item in pd.read_parquet(p).to_dict('records'):
    q=json.loads(item['decision_json']);decisions[q['unit_id']]=q['weights']
 previous={q['unit_id']:q for q in json.loads((OLD/folder/'FINAL_UNIT_DECISIONS.json').read_text())}
 reuse=json.loads((O/folder/'FROZEN_CONTEXT_REUSE_MANIFEST.json').read_text())['exact_context_unit_ids']
 for uid in reuse:decisions[uid]=previous[uid]['weights']
 mapped=pd.read_parquet(O/folder/'ROW_MAPPING_WIDE_FINAL.parquet');a=np.array([decisions[u] for u in mapped.unit_id],float)
 if level=='K':a=np.round(a*mapped.parent_C10.to_numpy()[:,None],4)
 check('frozen_vector_reconstruction_'+level,np.allclose(a,mapped[codes].to_numpy(float),atol=1e-12,rtol=0,equal_nan=True));check('unique_row_'+level,mapped.input_row_id.is_unique);check('range_'+level,mapped[codes].stack().dropna().between(0,1).all());check('metadata_binding_present_'+level,mapped.metadata_binding_hash.notna().all())
 if level=='K':check('parent_bound',bool((mapped[K].le(mapped.parent_C10,axis=0)|mapped[K].isna()).all().all()))
 # Identical source and effective prompt hashes, including category order.
 for phase in ['primary','review','adjudication']:
  path=O/folder/phase/'RUN_MANIFEST.json'
  if path.exists():
   new=json.loads(path.read_text());old=json.loads((OLD/folder/phase/'RUN_MANIFEST.json').read_text());check('same_model_prompt_'+level+'_'+phase,new['model']==old['model'] and new['prompt_sha256']==old['prompt_sha256'] and new['category_order']==old['category_order'])
# Independent pandas implementation of DPA maximum and direct/composition estimates.
c=pd.concat([pd.read_parquet(OLD/'04_round1_mapping/ROW_MAPPING_WIDE_FINAL.parquet'),pd.read_parquet(O/'04_round1_mapping/ROW_MAPPING_WIDE_FINAL.parquet')],ignore_index=True);k=pd.concat([pd.read_parquet(OLD/'06_round2_mapping/ROW_MAPPING_WIDE_FINAL.parquet'),pd.read_parquet(O/'06_round2_mapping/ROW_MAPPING_WIDE_FINAL.parquet')],ignore_index=True)
x=c.merge(k[['input_row_id']+K],on='input_row_id',how='left',validate='one_to_one')
# Match original separate parent/child period maxima; groupby preserves missing when all records missing.
isdpa=x.dataset_id.eq('dpa_full')&x.dpa_intervention_id.notna();x['independent_cluster']='DOC:'+x.document_id.astype(str);x.loc[isdpa,'independent_cluster']='DPA:'+x.loc[isdpa,'dpa_intervention_id'].astype(int).astype(str);x['key']=x.input_row_id+':'+x.country+':'+x.period;x.loc[isdpa,'key']='DPA:'+x.loc[isdpa,'dpa_intervention_id'].astype(int).astype(str)+':'+x.loc[isdpa,'country']+':'+x.loc[isdpa,'period'];ag={z:'max' for z in C+K};ag.update({'country':'first','period':'first','independent_cluster':'first'});u=x.groupby('key',sort=False).agg(ag);u.loc[u.C10.eq(0),K]=0;u=u.dropna(subset=C+K)
actual=pd.read_parquet(O/'07_analysis/COMMON_COMPLETE_PRIVATE.parquet');check('common_complete_count',len(u)==len(actual),len(u))
original_main=pd.read_parquet(OLD/'13_reproducible_paper_20261206/replay/run1/COMMON_COMPLETE_PRIVATE.parquet');subset=actual[actual.country.isin(original_main.country.unique())].set_index('analysis_unit_id').sort_index();original_main=original_main.set_index('analysis_unit_id').sort_index();check('old23_unit_ids_unchanged',subset.index.equals(original_main.index));check('old23_all_weights_unchanged',np.allclose(subset[C+K].to_numpy(),original_main[C+K].to_numpy(),atol=0,rtol=0,equal_nan=True));country=u.groupby(['country','period'])[C+K].mean();res=pd.read_csv(O/'07_analysis/results.csv');errors=[]
support={v['metric']:v['reference_countries'] for v in json.loads((O/'07_analysis/metric_support.json').read_text())}
for method,cats in [('functional_composition',C),('social_composition',K),('whole_corpus_attention',C+K)]:
 vals=country[cats];vals=100*vals.div(vals.sum(axis=1),axis=0) if 'composition' in method else 100*vals
 gaps={}
 for t in ['P1','P2']:
  group=vals.xs(t,level='period');refs=group.reindex(support[method]);point=group.loc['KOR']-refs.mean();gaps[t]=point
  for cat in cats:errors.append(abs(float(point[cat])-float(res.query('metric==@method and period==@t and category==@cat').gap.iloc[0])))
 for cat in cats:
  v=gaps['P2'][cat]-gaps['P1'][cat];errors.append(abs(float(v)-float(res.query('metric==@method and period=="change" and category==@cat').gap.iloc[0])))
check('independent_point_estimates',max(errors)<1e-10,float(max(errors)))
# Independently re-run all 2,000 resamples using bincount rather than production sparse matrices.
replay=O/'08_independent_replay';replay.mkdir(exist_ok=True);u.to_parquet(replay/'INDEPENDENT_UNITS_PRIVATE.parquet',index=False);subprocess.run([sys.executable,str(O/'scripts/independent_bootstrap.py')],check=True)
a=pd.read_csv(O/'07_analysis/results.csv').set_index(['metric','period','category']).sort_index();b=pd.read_csv(replay/'independent_results.csv').set_index(['metric','period','category']).sort_index();check('independent_bootstrap_keys',a.index.equals(b.index))
for col in ['gap','lo','hi','p_centered_bootstrap','valid_bootstrap','p_holm','q_bh']:
 error=np.nanmax(np.abs(a[col].to_numpy()-b[col].to_numpy()));check('independent_bootstrap_'+col,np.allclose(a[col],b[col],atol=1e-10,rtol=0,equal_nan=True),float(error))
(O/'VALIDATION_REPORT.json').write_text(json.dumps(dict(status='PASS',checks=checks,tolerance=1e-10,independent_point_estimate_implementation=True,bootstrap_independent_implementation=True,new_llm_inference_repeated=False),indent=2));print('PASS',len(checks),flush=True)
