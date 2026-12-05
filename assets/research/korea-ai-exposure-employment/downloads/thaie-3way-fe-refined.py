from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import t,chi2
from scipy.special import expit
from statsmodels.stats.multitest import multipletests
from statsmodels.regression.linear_model import OLS
import matplotlib.pyplot as plt
p=Path(__file__).parent;root=p.parent.parent;h=root/'Humanities'
a=pd.read_csv(h/'57_korea_two_dataset_core_20261126/A_EIS_MONTHLY.csv',dtype={'keco2025':str,'ksco8_targets':str},low_memory=False)
s=pd.read_csv(h/'29_youth_employment_quintiles_20261124/quintile_assignment.csv');s=s[s.method.eq('THAIE')].set_index('occ')
alt=pd.read_csv(p.parent/'time_horizon_scaleup_20261115/results/occ_ksco3_time_horizon.csv').set_index('entry_id')
a=a[a.ksco8_targets.str.fullmatch(r'\d{3}',na=False)&a.keco2025.notna()].copy();a['id']=a.ksco8_targets.astype(int);a['s25']=a.id.map(s.score);a['s23']=a.id.map(alt.th_gpt4_2023);a=a[a.s25.notna()&a.s23.notna()]
ages={'Young':['20~24세 이하','25~29세 이하'],'Middle':['30~34세 이하','35~39세 이하','40~44세 이하','45~49세 이하','50~54세 이하']}
a['band']=a.age.map({x:k for k,v in ages.items() for x in v});a=a[a.band.notna()]
assert not a.duplicated(['occupation','age','sex','time']).any()
g=a.groupby(['occupation','keco2025','s25','s23','time','band']).agg(acq=('acquisitions','sum'),loss=('separations','sum'),stock=('insured_count','sum'),n=('age','size')).reset_index()
g=g[g.n.eq(g.band.map({'Young':4,'Middle':10}))];months=sorted(g.time.unique());valid=g.groupby('occupation').size();g=g[g.occupation.isin(valid[valid.eq(len(months)*2)].index)].copy()
b=g[g.time.str.startswith('2022')].groupby(['occupation','band']).stock.mean();g['base']=[b.loc[(o,a)] for o,a in zip(g.occupation,g.band)];good=g.groupby('occupation').base.min();g=g[g.occupation.isin(good[good.gt(0)].index)]
g['arate']=100*g.acq/g.base;g['lrate']=100*g.loss/g.base;g['alog']=np.log1p(g.acq);g['llog']=np.log1p(g.loss);g['stocklog']=np.log1p(g.stock)
d=g.pivot(index=['occupation','keco2025','s25','s23','time'],columns='band',values=['arate','lrate','alog','llog','stocklog','acq','loss']).reset_index()
d.columns=['_'.join(str(x) for x in c if x) for c in d.columns]
for y in ['arate','lrate','alog','llog','stocklog']:d[y]=d[y+'_Young']-d[y+'_Middle']
d['rel']=pd.PeriodIndex(d.time,freq='M').asi8-pd.Period('2022-11').ordinal;d=d[d.rel.ne(0)].sort_values(['occupation','time']).reset_index(drop=True)
d['post']=(d.rel>0).astype(int);d['cluster']=d.keco2025.str.zfill(3).str[:2]
for sc in ['s25','s23']:
 # standardise over occupations, not person-months; compare 1SD of each vintage
 v=d.drop_duplicates('occupation')[sc];d[sc+'z']=(d[sc]-v.mean())/v.std(ddof=0)
# balanced FE residualization; all three pairwise fixed effects via exact age-difference transformation.
rng=np.random.default_rng(20261206)
def estimate(data,y,x,cl='cluster',boot=False):
 def within(v):return v-v.groupby(data.occupation).transform('mean')-v.groupby(data.time).transform('mean')+v.mean()
 Y=within(data[y]).to_numpy();X=np.column_stack([within(data[v]) for v in x]);N=len(Y);G=data[cl].nunique();K=data.occupation.nunique()+data.time.nunique()-1+len(x);fac=G/(G-1)*(N-1)/(N-K)
 B=np.linalg.inv(X.T@X);b=B@X.T@Y;u=Y-X@b
 cid=pd.Categorical(data[cl]).codes;S=np.zeros((G,len(x)));np.add.at(S,cid,X*u[:,None]);V=fac*B@S.T@S@B;se=np.sqrt(V.diagonal());crit=t.ppf(.975,G-1);pv=2*t.sf(abs(b/se),G-1)
 out=pd.DataFrame({'term':x,'b':b,'se':se,'low':b-crit*se,'high':b+crit*se,'p':pv,'clusters':G,'N_diff':N,'wild_p':np.nan})
 if boot:
  # restricted wild cluster bootstrap-t, Rademacher multipliers. score calculation via cluster moment matrices
  Z=X[:,1:];u0=Y-Z@np.linalg.lstsq(Z,Y,rcond=None)[0] if Z.shape[1] else Y
  S0=np.zeros((G,len(x)));np.add.at(S0,cid,X*u0[:,None])
  XX=np.stack([X[cid==k].T@X[cid==k] for k in range(G)])
  # re-demean each draw after applying cluster weights; clustering is occupation-nested, time FE need projection.
  # precompute demeaned cluster contributions separately, with common time means.
  U=np.zeros((N,G));U[np.arange(N),cid]=u0
  U=pd.DataFrame(U);U=U-U.groupby(data.occupation).transform('mean')-U.groupby(data.time).transform('mean')+U.mean()
  U=U.to_numpy();D=B@X.T@U;Sg=np.stack([X[cid==k].T@U[cid==k] for k in range(G)]);Sg=Sg-np.einsum('gij,jh->gih',XX,D)
  W=rng.choice([-1.,1.],size=(G,9999));bs=D@W;ss=np.einsum('gih,hq->giq',Sg,W);v=fac*np.sum(np.einsum('i,giq->gq',B[0],ss)**2,axis=0);ts=bs[0]/np.sqrt(v);out.loc[0,'wild_p']=(1+np.sum(np.abs(ts)>=abs(b[0]/se[0])))/(1+len(ts))
 return out,V
results=[];events=[];joint=[]
for sc in ['s25z','s23z']:
 d['x']=d[sc]*d.post;d['trend']=d[sc]*d.rel;d['covid']=d[sc]*d.time.between('2020-03','2021-12')
 for y in ['arate','alog','lrate','llog','stocklog']:
  for label,x in [('Base',['x']),('Trend',['x','trend']),('Trend + COVID',['x','trend','covid'])]:
   r,_=estimate(d,y,x,boot=y in ['arate','alog']);results.append(r.assign(score=sc,outcome=y,spec=label))
 for label,lo,hi in [('pre_2019_2020',-36,-23),('pre_2021',-22,-11),('post_1',1,12),('post_2',13,24),('post_3',25,36),('post_4',37,47)]:d[label]=d[sc]*d.rel.between(lo,hi)
 terms=['pre_2019_2020','pre_2021','post_1','post_2','post_3','post_4']
 for y in ['arate','alog','lrate']:
  r,V=estimate(d,y,terms);r['Holm p']=multipletests(r.p,method='holm')[1];events.append(r.assign(score=sc,outcome=y));bv=r.b.iloc[:2].to_numpy();stat=bv@np.linalg.pinv(V[:2,:2])@bv;joint.append([sc,y,stat,chi2.sf(stat,2)])
res=pd.concat(results,ignore_index=True);ev=pd.concat(events,ignore_index=True);j=pd.DataFrame(joint,columns=['score','outcome','Wald chi2','pre_joint_p_asymptotic'])
print('N',len(d),'occupations',d.occupation.nunique(),'clusters',d.cluster.nunique(),'score correlation',d.drop_duplicates('occupation')[['s25','s23']].corr().iloc[0,1]);print(res.query('term=="x" and outcome in ["arate","alog","lrate"]').to_string(index=False));print(j.to_string(index=False))
res.to_csv(p/'THAIE_3way_FE_refined_results.csv',index=False);ev.to_csv(p/'THAIE_3way_FE_refined_events.csv',index=False);j.to_csv(p/'THAIE_3way_FE_refined_pretrend.csv',index=False)
fig,axs=plt.subplots(1,2,figsize=(13,5.6));labs=['2019–20','2021','1–12','13–24','25–36','37–47']
for ax,y,title in zip(axs,['arate','alog'],['Acquisitions per 100 baseline insured','Log(1 + acquisition count)']):
 for i,(sc,col,lbl) in enumerate([('s25z','#b2182b','GPT-5 2025'),('s23z','#2166ac','GPT-4 2023')]):
  z=ev[(ev.score==sc)&(ev.outcome==y)];x=np.arange(6)+(i-.5)*.16;ax.errorbar(x,z.b,yerr=[z.b-z.low,z.high-z.b],fmt='o',color=col,capsize=3,label=lbl)
 ax.axhline(0,color='#777',ls='--');ax.axvline(1.5,color='#999',ls=':');ax.set_xticks(np.arange(6),labs);ax.set_title(title,fontsize=12);ax.set_ylabel('Youth–middle differential per 1 SD exposure');ax.spines[['top','right']].set_visible(False);ax.legend(frameon=False,fontsize=9)
fig.suptitle('Youth insurance acquisitions: three-way fixed effects',fontsize=18,weight='bold');fig.text(.1,.025,'Reference Jan–Oct 2022. 90 occupations if retained by both vintages; exact ages 20–29 / 30–54.\nPointwise 95% KECO middle-group clustered intervals. Retrospective score vintages, not observed employer expectations.',fontsize=9);fig.subplots_adjust(bottom=.19,wspace=.33,top=.82);fig.savefig(p/'THAIE_3way_FE_refined.png',dpi=240,bbox_inches='tight');fig.savefig(p/'THAIE_3way_FE_refined.pdf',bbox_inches='tight')
with pd.ExcelWriter(p/'THAIE_3way_FE_refined.xlsx',engine='xlsxwriter') as w:
 res.to_excel(w,sheet_name='Model tests',index=False);ev.to_excel(w,sheet_name='Event study',index=False);j.to_excel(w,sheet_name='Joint pretrend',index=False);g.to_excel(w,sheet_name='Balanced input',index=False);pd.DataFrame({'Notes':['Exact pairwise FE via age difference and occupation/time demeaning; 2022 Nov excluded.','Exposure standardised across retained occupations; 2023 and 2025 retrospective technical measures, not pre-2022 observed expectations.','Cluster by KECO middle group; restricted Rademacher wild cluster bootstrap 9999 draws for acquisition main contrasts.','Pointwise CI, Holm correction per 6 event terms; other models exploratory.','Insurance acquisition events are not first-time hires; score-based information-shock design does not identify expectation mechanism independently.']}).to_excel(w,sheet_name='Method',index=False)
