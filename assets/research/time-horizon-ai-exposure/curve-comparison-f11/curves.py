"""F1.1 four-curve fits, with model-balanced binomial likelihood.
Repeated runs with identical (model, task) are aggregated exactly; family weights
are common to all models. No employment outcomes or protected holdout are read.
"""
from pathlib import Path
import io, zipfile, json
import numpy as np
import pandas as pd
from scipy.interpolate import BSpline
from scipy.special import expit
from scipy.optimize import minimize, brentq

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent
SOURCE=ROOT/'AI_Graduate_Employment_20261114/metr_link_audit_20261115/raw/resources/METR__eval-analysis-public__52cb829c7a2e.zip'
CANDIDATES=('C0','C1','C2','C3')

def load():
    with zipfile.ZipFile(SOURCE) as z:
        name=next(n for n in z.namelist() if n.endswith('1-1/data/raw/runs.jsonl'))
        raw=pd.read_json(io.BytesIO(z.read(name)),lines=True)
    raw=raw[raw.alias!='human'].copy()
    raw['x']=np.log2(raw.human_minutes)
    raw['wy']=raw.invsqrt_task_weight*raw.score_binarized
    d=raw.groupby(['alias','task_family','task_id','x'],as_index=False).agg(w=('invsqrt_task_weight','sum'),wy=('wy','sum'),runs=('wy','size'))
    d['y']=d.wy/d.w
    splits=pd.read_csv(HERE.parent/'100_metr_common_slope_20261202/FAMILY_SPLITS.csv')
    d=d.merge(splits,on='task_family',validate='many_to_one')
    dates=pd.read_csv(HERE.parent/'101_opus_review_response_20261202/PARAMETERS_WITH_DATES.csv').set_index('model').release.to_dict()
    d['release']=d.alias.map(dates)
    assert d.release.notna().all() and len(d.alias.unique())==20
    return d

def weighted_median(x,w):
    order=np.argsort(x);return float(x[order][np.searchsorted(np.cumsum(w[order]),w.sum()/2)])

class Basis:
    def __init__(self,x,w,knots):
        self.center=weighted_median(x,w)
        self.lo=float(x.min());self.hi=float(x.max());self.knots=knots
        if knots:
            # Equal quantiles of unique training tasks, not held-out task durations.
            vals=np.unique(x)
            interior=np.unique(np.quantile(vals,np.arange(1,knots+1)/(knots+1)))
            ts=np.r_[np.repeat(self.lo,3),interior,np.repeat(self.hi,3)]
            nb=len(ts)-3
            self.bs=[BSpline(ts,np.eye(nb)[j],2,extrapolate=False) for j in range(nb)]
            self.ints=[v.antiderivative() for v in self.bs]
        else:self.bs=[];self.ints=[]
        self.zero=self._integrals(np.array([self.center]))[0] if self.ints else np.array([])
        if self.ints:
            grid=np.linspace(self.lo,self.hi,301)
            curv=np.column_stack([v.derivative()(grid) for v in self.bs])
            mat=np.trapezoid(curv[:,:,None]*curv[:,None,:],grid,axis=0)
            self.penalty=np.zeros((1+len(self.bs),1+len(self.bs)));self.penalty[1:,1:]=mat
        else:self.penalty=np.zeros((1,1))
    def _integrals(self,x):
        xc=np.clip(x,self.lo,self.hi)
        vals=np.column_stack([v(xc)-v(self.lo) for v in self.ints])
        # Linear tails retain the positive boundary derivative.
        vals+=np.maximum(x-self.hi,0)[:,None]*np.array([v(self.hi) for v in self.bs])[None,:]
        vals+=np.minimum(x-self.lo,0)[:,None]*np.array([v(self.lo) for v in self.bs])[None,:]
        return vals
    def matrix(self,x):
        x=np.asarray(x,dtype=float)
        return np.column_stack([x-self.center,self._integrals(x)-self.zero]) if self.ints else (x-self.center)[:,None]

class Curve:
    def __init__(self,candidate,names,params,basis=None,knots=0,penalty=0.,status=None):
        self.candidate=candidate;self.names=list(names);self.params=np.asarray(params);self.basis=basis
        self.knots=knots;self.penalty=penalty;self.status=status or {}
    def shape(self,x):
        p=self.params[len(self.names):]
        if self.candidate=='C1':return self.basis.matrix(np.atleast_1d(x))@p
        return p[0]*np.asarray(x)
    def prob(self,x,a):
        eta=np.asarray(a)-self.shape(np.asarray(x))
        if self.candidate=='C3':return np.exp(-np.exp(np.clip(np.log(np.log(2))-eta,-700,40)))
        p=expit(eta)
        return p*self.params[-1] if self.candidate=='C2' else p
    def intercept(self,model):return float(self.params[self.names.index(model)])
    def calibrate(self,g):
        w=g.w.to_numpy();w=w/w.sum();y=g.y.to_numpy();x=g.x.to_numpy()
        offset=self.shape(x)
        q=self.params[-1] if self.candidate=='C2' else 1.
        def score(a):
            eta=a-offset
            if self.candidate=='C3':
                v=np.exp(np.clip(np.log(np.log(2))-eta,-700,40));p=np.exp(-v)
                fac=np.divide(v,-np.expm1(-v),out=np.ones_like(v),where=v>1e-12)
                return np.sum(w*(p-y)*fac)
            l=expit(eta);p=q*l
            one_minus_l=expit(-eta)
            return np.sum(w*(p-y)*one_minus_l/np.maximum((1-q)+q*one_minus_l,1e-300))
        if score(-100)>=0:return -100.
        if score(100)<=0:return 100.
        return float(brentq(score,-100,100,xtol=1e-11))
    def horizon(self,a,u=.5):
        if self.candidate=='C2' and self.params[-1]<=u:return np.nan
        fun=lambda x:float(self.prob(np.array([x]),a)[0]-u)
        if fun(-200)*fun(200)>=0:return np.nan
        return float(2**brentq(fun,-200,200))
    def metadata(self):
        return dict(candidate=self.candidate,knots=self.knots,penalty=self.penalty,shape=self.params[len(self.names):].tolist(),status=self.status)

def fit(data,candidate,knots=0,penalty=.001):
    codes,names=pd.factorize(data.alias,sort=True);M=len(names)
    x=data.x.to_numpy();y=data.y.to_numpy();w=data.w.to_numpy().copy()
    sums=np.bincount(codes,weights=w,minlength=M);w/=sums[codes]
    basis=Basis(x,w,knots) if candidate=='C1' else None
    B=basis.matrix(x) if basis else x[:,None]
    k=B.shape[1]
    init=np.r_[np.repeat(3.,M),np.r_[.6,np.repeat(.03,k-1)]]
    if basis:init[:M]-=.6*basis.center
    if candidate=='C2':init=np.r_[init,.98]
    bounds=[(-100,100)]*M+[(1e-4,10)]+[(0,20)]*(k-1)
    if candidate=='C2':bounds+=[(.500001,1.)]
    def fg(v):
        b=v[M:M+k];eta=v[codes]-B@b
        if candidate=='C3':
            vv=np.exp(np.clip(np.log(np.log(2))-eta,-700,40))
            # log(1-exp(-vv)) computed without cancellation.
            lp=-vv;l1p=np.log(-np.expm1(-vv))
            loss=-np.sum(w*(y*lp+(1-y)*l1p))
            pp=np.exp(-vv);fac=np.divide(vv,-np.expm1(-vv),out=np.ones_like(vv),where=vv>1e-12)
            res=w*(pp-y)*fac
        elif candidate=='C2':
            q=v[-1];l=expit(eta);pp=q*l
            lp=np.log(q)-np.logaddexp(0,-eta);l1p=np.log1p(-np.minimum(pp,1-1e-16))
            loss=-np.sum(w*(y*lp+(1-y)*l1p));res=w*(pp-y)*(1-l)/np.maximum(1-pp,1e-16)
        else:
            loss=np.sum(w*(np.logaddexp(0,eta)-y*eta));res=w*(expit(eta)-y)
        grad=np.r_[np.bincount(codes,weights=res,minlength=M),-B.T@res]
        # Same small slope penalty in every candidate, plus the frozen spline curvature penalty.
        loss+=.5e-5*b[0]**2;grad[M]+=1e-5*b[0]
        if basis:
            loss+=penalty*(b@basis.penalty@b);grad[M:M+k]+=2*penalty*basis.penalty@b
        if candidate=='C2':grad=np.r_[grad,np.sum(w*(pp-y)/np.maximum(q*(1-pp),1e-16))]
        return loss,grad
    attempts=[];best=None
    for restart in range(3):
        v0=init.copy();v0[:M]+=(-.5,0,.5)[restart]
        f=minimize(fg,v0,jac=True,bounds=bounds,method='L-BFGS-B',options={'maxiter':700,'ftol':1e-12,'gtol':2e-7,'maxls':40})
        attempts.append(dict(success=bool(f.success),message=str(f.message),fun=float(f.fun),iterations=int(f.nit)))
        if f.success and np.isfinite(f.fun):best=f;break
    if best is None:raise RuntimeError(json.dumps({'candidate':candidate,'attempts':attempts}))
    return Curve(candidate,names,best.x,basis,knots,penalty,{'attempts':attempts,'q_boundary':bool(candidate=='C2' and (best.x[-1]>.999999 or best.x[-1]<.500002))})

def metric(g,p):
    p=np.clip(p,1e-10,1-1e-10);w=g.w.to_numpy();y=g.y.to_numpy()
    ll=np.average(-y*np.log(p)-(1-y)*np.log1p(-p),weights=w)
    # Aggregated binary-response Brier: E[(p-Y)^2] = p^2-2py+y.
    return float(ll),float(np.average(p*p-2*p*y+y,weights=w))

def select_spline(train):
    # Family assignment is deterministic and independent of success outcomes.
    fam=sorted(train.task_family.unique());rng=np.random.default_rng(20261203)
    inner={f:i%3 for i,f in enumerate(rng.permutation(fam))}
    iv=train.task_family.map(inner).to_numpy();records=[]
    for knots in (0,2,4):
        penalties=(.001,) if knots==0 else (.001,.01,.1,1.)
        for pen in penalties:
            vals=[]
            for k in range(3):
                tr=train[iv!=k];va=train[iv==k];c=fit(tr,'C1',knots,pen)
                losses=[]
                for m,g in va.groupby('alias'):
                    if m in c.names:losses.append(metric(g,c.prob(g.x.to_numpy(),c.intercept(m)))[0])
                vals.append(np.mean(losses))
            records.append((float(np.mean(vals)),knots,pen))
    minimum=min(v[0] for v in records)
    tied=[v for v in records if v[0]<=minimum+1e-8]
    chosen=sorted(tied,key=lambda a:(a[1],-a[2]))[0]
    return chosen[1],chosen[2],records

def four_fits(train):
    knots,pen,records=select_spline(train)
    fits={c:fit(train,c,knots,pen) if c=='C1' else fit(train,c) for c in CANDIDATES}
    return fits,{'knots':knots,'penalty':pen,'inner_scores':records}
