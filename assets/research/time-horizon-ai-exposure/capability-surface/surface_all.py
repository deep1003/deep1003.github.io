# METR Horizon v1.1 전 모델(26개)로 시점별 상한 포락선 곡면 P(t,d)를 그린다
import yaml, numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
Y=yaml.safe_load(open('/mnt/user-data/uploads/AI_Graduate_Employment_20261114/metr_time_horizon_pilot_20261115/raw/benchmark_results_1_1.yaml'))['results']
NAME={'gpt2':'GPT-2','davinci_002':'davinci-002','gpt_3_5_turbo_instruct':'GPT-3.5','gpt_4':'GPT-4','gpt_4o_inspect':'GPT-4o','claude_3_5_sonnet_20240620_inspect':'Claude 3.5 Sonnet','claude_3_5_sonnet_20241022_inspect':'Claude 3.5 Sonnet (new)',
 'o1_preview':'o1-preview','o1_inspect':'o1','claude_3_7_sonnet_inspect':'Claude 3.7 Sonnet','o3_inspect':'o3','gpt_5_2025_08_07_inspect':'GPT-5','claude_opus_4_5_inspect':'Claude Opus 4.5','gpt_5_2':'GPT-5.2','claude_opus_4_6_inspect':'Claude Opus 4.6','gemini_3_1_pro':'Gemini 3.1 Pro','claude_mythos_preview_early_inspect':'Claude Mythos Preview*'}
R=[]
for k,v in Y.items():
    h5=v['metrics']['p50_horizon_length']['estimate']; h8=v['metrics']['p80_horizon_length']['estimate']
    R.append(dict(key=k,name=NAME.get(k,k),date=pd.Period(str(v['release_date']),'M'),h50=h5,h80=h8,kap=np.log(4)/np.log2(h5/h8),public=('mythos' not in k)))
R=pd.DataFrame(R).sort_values('date'); R.to_csv('metr_models_v11.csv',index=False)
sig=lambda z:1/(1+np.exp(-z)); d=np.logspace(-2,4.3,500)
months=pd.period_range('2019-01','2026-10',freq='M'); tt=np.arange(len(months))
def surface(rows):
    P=np.zeros((len(d),len(months)))
    for j,mo in enumerate(months):
        cur=rows[rows.date<=mo]
        if len(cur): P[:,j]=np.max([sig(r.kap*np.log2(r.h50/d)) for r in cur.itertuples()],axis=0)
    return P
P=surface(R[R.public]); Pall=surface(R)
kd=np.exp(pd.read_csv('/mnt/user-data/uploads/AI_Graduate_Employment_20261114/time_horizon_scaleup_20261115/results/ko_task_time_horizon.csv',usecols=['ld']).ld); q5,q50,q95=np.quantile(kd,[.05,.5,.95])
fig,b=plt.subplots(figsize=(13,6.5))
im=b.pcolormesh(tt,d,P,cmap='viridis',vmin=0,vmax=1,shading='auto')
b.contour(tt,d,P,levels=[.5],colors='white',linewidths=2.2); b.contour(tt,d,P,levels=[.8],colors='#ffcc00',linewidths=2.2)
b.contour(tt,d,Pall,levels=[.5],colors='white',linewidths=1.2,linestyles='--')
b.axhspan(q5,q95,color='white',alpha=.13); b.axhline(q50,color='white',lw=.8,ls=':')
b.text(1,q50*1.12,f'median Korean task ({q50:.0f} min); band = 5–95% ({q5:.0f}–{q95:.0f} min)',color='white',fontsize=8.5)
# 출시 표시: 모든 모델은 하단 눈금, 최전선 갱신 모델은 이름
best=-1
for r in R.itertuples():
    x=list(months).index(r.date) if r.date>=months[0] else None
    if x is None: continue
    b.plot([x,x],[d[0],d[0]*2],color='white',lw=1)
    if r.h50>best*1.05 or not r.public:
        b.text(x+.2,d[0]*2.4,r.name,color='white' if r.public else '#ff9999',fontsize=7.5,rotation=90,va='bottom')
        if r.public: best=max(best,r.h50)
x0=list(months).index(pd.Period('2022-11','M')); b.axvline(x0,color='red',lw=1.3); b.text(x0-1.2,5000,'ChatGPT release',color='red',fontsize=8.5,rotation=90,va='top')
b.text(1,3,'$h_{50}(t)$, contour P = 0.5',color='white',fontsize=9,fontweight='bold'); b.text(1,0.9,'$h_{80}(t)$, contour P = 0.8',color='#ffcc00',fontsize=9,fontweight='bold')
b.set_yscale('log'); b.set_ylim(d[0],d[-1]); idx=[i for i,mo in enumerate(months) if mo.month==1]
b.set_xticks(idx); b.set_xticklabels([str(months[i].year) for i in idx])
b.set_ylabel('Human task duration $d$ (min, log scale)')
b.set_title('Frontier capability surface $P(t,d)$ from all 26 models in METR Time Horizon v1.1',loc='left',fontsize=12)
fig.colorbar(im,ax=b,label='Frontier completion probability (upper envelope)',pad=.01)
fig.text(.01,.005,'Release months as listed by METR; *Claude Mythos Preview is not publicly available and is excluded from the surface (dashed white line shows $h_{50}(t)$ if included). Horizons above 16 h are flagged by METR as unreliable.',fontsize=7.5,color='0.3')
fig.tight_layout(rect=(0,.02,1,1)); fig.savefig('capability_surface_all_models.png',dpi=200)
print(R[['name','date','h50','h80','kap']].round(2).to_string(index=False))
