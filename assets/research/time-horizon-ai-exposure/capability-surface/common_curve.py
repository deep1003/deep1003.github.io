# 공통 곡선: 그림 위 곡면에 쓰인 공개 모델 25개의 개별 완료 곡선(회색)과 공통 기울기 곡선(적색)
import numpy as np, pandas as pd, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
A=pd.read_csv('metr_models_v11.csv'); A=A[A.public]
K=0.577877   # METR TH1.1 실행 자료 공통 기울기(모델 하나씩 제외 검증, 100_metr_common_slope_20261202)
sig=lambda z:1/(1+np.exp(-z)); r=np.logspace(-2,2,500)   # r = d / h50
fig,ax=plt.subplots(figsize=(9,5.6))
for x in A.itertuples(): ax.plot(r,sig(x.kap*np.log2(1/r)),color='0.72',lw=1,alpha=.85)
ax.plot([],[],color='0.72',lw=1,label=f'Model-specific curves, {len(A)} public models ($\\kappa_m$ = {A.kap.min():.2f}–{A.kap.max():.2f})')
ax.plot(r,sig(K*np.log2(1/r)),color='#c0262d',lw=3.4,label=f'Common curve, $p=\\sigma[{K:.3f}\\,\\log_2(h/d)]$')
ax.axvline(1,color='0.5',lw=.8,ls=':'); ax.axhline(.5,color='0.5',lw=.8,ls=':')
ax.set_xscale('log'); ax.set_ylim(0,1.02); ax.set_xlabel('Human task duration relative to each model’s 50% horizon, $d/h_{50}$ (log scale)')
ax.set_ylabel('Completion probability $p$'); ax.legend(frameon=False,fontsize=9,loc='lower left')
ax.set_title('Model completion curves share one shape once task length is measured relative to the horizon',loc='left',fontsize=11)
for s in ['top','right']: ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig('common_curve.png',dpi=220)
