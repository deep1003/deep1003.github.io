"""Exact fixed-input Korean aggregation and static, data-backed figures."""
from pathlib import Path
import json,pickle,sys
import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import spearmanr
from scipy.sparse import csr_matrix
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import patheffects
from curves import HERE,ROOT,load,CANDIDATES

NAMES={'C0':'Common logistic','C1':'Shared monotone spline','C2':'Ceiling logistic','C3':'Weibull'}
COLORS={'C0':'#C34D60','C1':'#9BA4AB','C2':'#4E8091','C3':'#C1955B'}
plt.rcParams.update({'font.family':['Arial','Helvetica','DejaVu Sans'],'font.size':12,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':1.1,'legend.frameon':False,'pdf.fonttype':42,'svg.fonttype':'none','figure.facecolor':'white','text.color':'#243F4D','axes.labelcolor':'#243F4D'})

def save(fig,name):
    fig.savefig(HERE/(name+'.png'),dpi=240,bbox_inches='tight');fig.savefig(HERE/(name+'.pdf'),bbox_inches='tight');plt.close(fig)

def inputs():
    base=ROOT/'AI_Graduate_Employment_20261114'
    t=pd.read_csv(base/'time_horizon_scaleup_20261115/results/ko_task_time_horizon.csv')
    mu=float((t.ld/np.log(2)).mean());quant=np.quantile(np.exp(t.ld),[.05,.5,.95])
    cross=pd.read_csv(base/'prep_crosswalks_20261114/kdot_entry_to_ksco8_3d.csv',dtype=str).set_index('entryId').routeA_modal_ksco8_3d.copy()
    for r in pd.read_csv(base/'analysis_release_mapping_primary_20261116/audit/confirmed_mapping_changes.csv',dtype=str).itertuples():cross.loc[r.entry_id]=r.new_occ
    t['occ']=t.entry_id.map(cross);t=t.dropna(subset=['occ']).reset_index(drop=True);t['e']=t.x.clip(0,1);t['log2d']=t.ld/np.log(2)
    counts=t.groupby('entry_id').entry_id.transform('size');entries=t[['occ','entry_id']].drop_duplicates().groupby('occ').size();w=1/(counts*t.occ.map(entries))
    occ=sorted(t.occ.unique());oi={o:i for i,o in enumerate(occ)};A=csr_matrix((w,(t.occ.map(oi),np.arange(len(t)))),shape=(len(occ),len(t)))
    assert np.allclose(np.asarray(A.sum(axis=1)).ravel(),1)
    X=A@t.e.to_numpy();L=A@t.ld.to_numpy();M=A@(t.e*(t.log2d-mu)).to_numpy();D=np.column_stack([np.ones(len(X)),X]);Q=np.eye(len(X))-D@np.linalg.pinv(D)
    return t,mu,quant,occ,A,X,L,M,Q

def maxima(v,months):
    mask=np.isfinite(v)
    if not mask.any():return []
    return list(months[mask&np.isclose(v,np.nanmax(v),rtol=1e-10,atol=1e-12)])

def main():
    with (HERE/'FULL_FITS.pkl').open('rb') as f:fits=pickle.load(f)
    dates=load()[['alias','release']].drop_duplicates().set_index('alias').release.map(pd.Timestamp).to_dict()
    t,mu,quant,occ,A,X,L,M,Q=inputs();months=pd.period_range('2022-01','2026-09',freq='M');ml=months.astype(str).to_numpy();xx=t.log2d.to_numpy()
    metadata={};results={};curves={};korean=[];rank=[];parameters=pd.read_csv(HERE/'FULL_MODEL_PARAMETERS.csv')
    grid=np.geomspace(1,2048,240);loggrid=np.log2(grid)
    for c,f in fits.items():
        predictions={m:f.prob(xx,f.intercept(m)) for m in f.names}
        gp={m:f.prob(loggrid,f.intercept(m)) for m in f.names}
        lam=np.full((len(occ),len(months)),np.nan);surface=np.full((len(grid),len(months)),np.nan);g=np.full(len(months),np.nan);der=g.copy();hh=g.copy();h80=g.copy()
        for it,mo in enumerate(months):
            available=[m for m in f.names if dates[m]<=mo.end_time]
            if not available:continue
            p=np.maximum.reduce([predictions[m] for m in available]);lam[:,it]=A@(t.e.to_numpy()*p);surface[:,it]=np.maximum.reduce([gp[m] for m in available])
            winner=max(available,key=f.intercept);aa=f.intercept(winner)
            assert np.max(abs(p-predictions[winner]))<1e-10
            g[it]=f.prob(np.array([mu]),aa)[0];eps=1e-5
            der[it]=-(f.prob(np.array([mu+eps]),aa)[0]-f.prob(np.array([mu-eps]),aa)[0])/(2*eps)
            hh[it]=f.horizon(aa);h80[it]=f.horizon(aa,.8)
        valid=np.isfinite(g);R=np.full_like(lam,np.nan);R[:,valid]=Q@lam[:,valid];amp=np.std(R,axis=0,ddof=1);mask=valid&(amp>1e-6)
        u,s,v=np.linalg.svd(R[:,mask],full_matrices=False);r=u[:,0];sf=s[0]*v[0];sign=np.sign(np.corrcoef(r,-Q@M)[0,1]);r*=sign;sf*=sign
        path=pd.DataFrame({'month':ml,'h50':hh,'h80':h80,'g':g,'negative_dpdlog2d':der,'R_sd':amp});path['s_factor']=np.nan;path.loc[mask,'s_factor']=sf
        path.to_csv(HERE/f'PATH_{c}.csv',index=False)
        pd.DataFrame(lam,index=occ,columns=ml).to_csv(HERE/f'LAMBDA_{c}.csv');pd.DataFrame(R,index=occ,columns=ml).to_csv(HERE/f'RESIDUAL_{c}.csv')
        cross=np.flatnonzero(g>=.5)
        metadata[c]={'A_months':maxima(amp,ml),'B_month':ml[cross[0]] if len(cross) else None,'B_status':('left_censored' if len(cross) and cross[0]==np.flatnonzero(valid)[0] else ('observed' if len(cross) else 'not_reached')),'C_months':maxima(der,ml),'SVD_share':float(s[0]**2/np.sum(s**2)),'corr_r_negative_Mres':float(np.corrcoef(r,-Q@M)[0,1]),'first_available_month':ml[np.flatnonzero(valid)[0]],'final_mean_Lambda':float(lam[:,-1].mean()),'final_h50':float(hh[-1])}
        results[c]=(lam,R,path);curves[c]=surface
        for im,mo in enumerate(ml):
            for io,o in enumerate(occ):korean.append(dict(candidate=c,month=mo,occ=o,X=X[io],L=L[io],M=M[io],Lambda=lam[io,im],R=R[io,im]))
    pd.DataFrame(korean).to_csv(HERE/'KOREAN_OCCUPATION_MONTH.csv.gz',index=False)
    # Reference employment weights are fixed before comparing curve candidates.
    # Find the official score manifest rather than inventing a replacement weighting.
    for c,(lam,R,path) in results.items():
        for mo in ('2023-03','2024-12','2025-04','2025-08','2026-09'):
            it=list(ml).index(mo);base=results['C0'][0][:,it];v=lam[:,it];rr=R[:,it];br=results['C0'][1][:,it]
            n=int(np.ceil(len(v)*.2));top=set(np.argsort(v)[-n:]);bt=set(np.argsort(base)[-n:])
            rank.append(dict(candidate=c,month=mo,Lambda_spearman=float(spearmanr(base,v).statistic),R_spearman=float(spearmanr(br,rr).statistic),unweighted_top20pct_retention=len(top&bt)/n,unweighted_top20pct_Jaccard=len(top&bt)/len(top|bt),Lambda_MAE=float(np.mean(abs(v-base))),Lambda_max_abs=float(np.max(abs(v-base)))))
    pd.DataFrame(rank).to_csv(HERE/'OCCUPATION_COMPARISON.csv',index=False)
    score_path=HERE.parent/'98_unified_master/releases/v011/scores/OCC_SCORES_AND_QUINTILES.parquet'
    sc=pd.read_parquet(score_path);sc['code']=sc.occ.map(lambda x:str(int(float(x))));weights=sc.set_index('code').baseline_employment.reindex(occ).to_numpy();assert np.isfinite(weights).all() and (weights>0).all()
    def quintiles(v):
        ix=np.argsort(v,kind='stable');mid=(np.cumsum(weights[ix])-.5*weights[ix])/weights.sum();q=np.empty(len(v),int);q[ix]=np.minimum(5,1+np.floor(5*mid).astype(int));return q
    weighted=[];lists=[]
    for c,(lam,R,path) in results.items():
        for mo in ('2023-03','2024-12','2025-04','2025-08','2026-09'):
            it=list(ml).index(mo);q=quintiles(lam[:,it]);baseq=quintiles(results['C0'][0][:,it]);sel=q==5;ref=baseq==5;both=sel&ref
            weighted.append(dict(candidate=c,month=mo,Q5_occupations=int(sel.sum()),Q5_employment=float(weights[sel].sum()),Q5_count_retention_base=float(both.sum()/ref.sum()),Q5_count_retention_candidate=float(both.sum()/sel.sum()),Q5_employment_retention_base=float(weights[both].sum()/weights[ref].sum()),Q5_employment_retention_candidate=float(weights[both].sum()/weights[sel].sum()),Q5_Jaccard=float(both.sum()/(sel|ref).sum())))
            for i,o in enumerate(occ):lists.append(dict(candidate=c,month=mo,occ=o,baseline_employment=weights[i],Lambda=lam[i,it],comparison_quintile=int(q[i]),fixed_official_quintile=int(sc.set_index('code').loc[o,'q_THAIE_gpt5_2025_empw'])))
    pd.DataFrame(weighted).to_csv(HERE/'EMPLOYMENT_WEIGHTED_QUINTILE_COMPARISON.csv',index=False);pd.DataFrame(lists).to_csv(HERE/'COMPARISON_QUINTILE_MEMBERSHIP.csv',index=False)
    # Baseline reproduction against existing frozen outputs.
    reference=pd.read_csv(HERE.parent/'103_final_research_model_20261202/BASELINE_LAMBDA.csv',index_col=0)
    maxdiff=float(np.nanmax(abs(reference.to_numpy()-results['C0'][0])))
    assert maxdiff<1e-5,maxdiff
    metadata['QA']={'mapped_sentences':len(t),'occupations':len(occ),'mu':mu,'geometric_mean_minutes':2**mu,'duration_q05_q50_q95':quant.tolist(),'baseline_max_Lambda_difference':maxdiff,'corrected_mapping':True,'missing_months':list(ml[~np.isfinite(results['C0'][2].g)]),'no_employment_effect_estimated':True}
    (HERE/'KOREAN_RESULTS.json').write_text(json.dumps(metadata,indent=2))
    # Stage 1: same 20 models, no pre-March-2023 backfill.
    cmap=LinearSegmentedColormap.from_list('probability',['#112F46','#396E87','#99C3C8','#F0EBCA','#E7A16F'])
    fig,ax=plt.subplots(figsize=(13,6));S=curves['C0'];masked=np.ma.masked_invalid(S);hm=ax.pcolormesh(np.arange(len(ml)+1)-.5,np.geomspace(1,2048,241),masked,cmap=cmap,vmin=0,vmax=1,shading='flat',rasterized=True)
    ax.set_yscale('log');path=results['C0'][2];ax.fill_between(np.arange(len(ml)),quant[0],quant[2],color='white',alpha=.12);ax.plot(path.h50,color='white',lw=2.2,drawstyle='steps-mid',label='50% horizon');ax.plot(path.h80,color='#F5D877',lw=2.2,drawstyle='steps-mid',label='80% horizon')
    ax.axhline(2**mu,color='white',alpha=.6,ls=':',lw=1.2);ax.text(1,700,'No compatible run-level\nmodel data before March 2023',color='white',fontsize=10,bbox={'facecolor':'#475969','alpha':.6,'edgecolor':'none'})
    ticks=[i for i,m in enumerate(ml) if m.endswith('-01')];ax.set_xticks(ticks,[m[:4] for m in ml[ticks]]);ax.set_yticks([1,4,16,64,256,1024],[1,4,16,64,256,1024]);ax.set(xlabel='Month-end model availability',ylabel='Human task duration (minutes, log scale)',title='a  Completion probabilities across released models, by month and duration')
    ax.set_ylim(1,2048);ax.legend(loc='upper right',labelcolor='white');fig.colorbar(hm,ax=ax,label='Benchmark completion probability');fig.tight_layout();save(fig,'01_monthly_completion')
    # Model-specific curves are a descriptive reference, not an extra candidate.
    old=pd.read_csv(HERE.parent/'100_metr_common_slope_20261202/MODEL_PARAMETERS.csv');ratio=np.geomspace(.01,100,250)
    fig,ax=plt.subplots(figsize=(10,5.6))
    for k in old.individual_kappa:ax.plot(ratio,expit(-k*np.log2(ratio)),color='#B7BDC3',lw=1.6,alpha=.65)
    k=fits['C0'].params[-1];ax.plot(ratio,expit(-k*np.log2(ratio)),color=COLORS['C0'],lw=2.5,path_effects=[patheffects.Stroke(linewidth=3.7,foreground='white'),patheffects.Normal()],label=f'Jointly fitted common slope: {k:.3f}')
    ax.axvline(1,color='#CDD3D8',ls=':',lw=1);ax.set(xscale='log',ylim=(0,1),xlabel='Human task duration / model 50% horizon',ylabel='Benchmark completion probability',title='b  Shared slope and model-specific curves: the same 20 models');ax.legend();fig.tight_layout();save(fig,'02_shared_curve')
    # Four candidates normalized at their own p=.5 horizons, representative GPT-5.
    model=next(m for m in fits['C0'].names if m.startswith('GPT-5') and 'mini' not in m.lower())
    fig,ax=plt.subplots(1,2,figsize=(13,5))
    for c,f in fits.items():
        aa=f.intercept(model);h=f.horizon(aa);dur=np.geomspace(2,2000,300)
        ax[0].plot(dur,f.prob(np.log2(dur),aa),label=NAMES[c],color=COLORS[c],lw=2.4,ls='--' if c=='C1' else '-')
    ax[0].axvspan(quant[0],quant[2],color='#E2E5E7',alpha=.35);ax[0].set(xscale='log',ylim=(0,1),xlabel='Human task duration (minutes)',ylabel='Benchmark completion probability',title='c  Four fitted curves: '+model.replace(' (Inspect)',''));ax[0].legend(fontsize=10)
    cv=pd.read_csv(HERE/'CV_SUMMARY.csv');z=cv[cv.calibration=='20pct'].set_index('candidate');y=np.arange(4)
    ax[1].barh(y,z.loc[list(CANDIDATES)].log_loss,color=[COLORS[c] for c in CANDIDATES]);ax[1].set_yticks(y,[NAMES[c] for c in CANDIDATES]);ax[1].invert_yaxis();ax[1].set(xlim=(0,.44),xlabel='Held-out log loss (lower is better)',title='d  Leave-one-model-out: 20% calibration')
    for i,c in enumerate(CANDIDATES):ax[1].text(z.loc[c,'log_loss']+.003,i,f"{z.loc[c,'log_loss']:.4f}",va='center',fontsize=10)
    fig.tight_layout();save(fig,'03_four_candidates_cv')
    fig,axes=plt.subplots(2,2,figsize=(13,9),sharex=True,sharey=True)
    for ax,c in zip(axes.ravel(),CANDIDATES):
        ax.pcolormesh(np.arange(len(ml)+1)-.5,np.geomspace(1,2048,241),np.ma.masked_invalid(curves[c]),cmap=cmap,vmin=0,vmax=1,shading='flat',rasterized=True)
        ax.plot(results[c][2].h50,color='white',lw=2,drawstyle='steps-mid');ax.plot(results[c][2].h80,color='#F5D877',lw=2,drawstyle='steps-mid');ax.set_ylim(1,2048);ax.set(yscale='log',title=NAMES[c]);ax.set_xticks(ticks,[m[:4] for m in ml[ticks]]);ax.set_yticks([1,16,256,2048],[1,16,256,2048])
    for ax in axes[-1]:ax.set_xlabel('Calendar year')
    for ax in axes[:,0]:ax.set_ylabel('Human duration (min)')
    fig.suptitle('e  Same model releases and duration scale across the four candidates');fig.tight_layout();save(fig,'04_four_monthly_paths')
    fig,axes=plt.subplots(1,2,figsize=(13,5))
    for c in CANDIDATES:
        p=results[c][2];axes[0].plot(p.R_sd,color=COLORS[c],lw=2.3,label=NAMES[c],ls='--' if c=='C1' else '-');axes[1].plot(p.negative_dpdlog2d,color=COLORS[c],lw=2.3,ls='--' if c=='C1' else '-')
    axes[0].set(ylabel='SD across 162 occupational residuals',title='f  Residual dispersion: exact occupational scores');axes[1].set(ylabel='Negative derivative with respect to log2 duration',title='g  Derivative at the geometric mean duration')
    for ax in axes:ax.set_xticks(ticks,[m[:4] for m in ml[ticks]]);ax.set_xlabel('Calendar year');ax.grid(axis='y',color='#E8ECEF',lw=.6)
    axes[0].legend(fontsize=10);fig.tight_layout();save(fig,'05_residual_paths')
    print(json.dumps(metadata,indent=2))
if __name__=='__main__':main()
