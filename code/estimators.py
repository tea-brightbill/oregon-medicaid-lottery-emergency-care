"""Person-level linear projections. All influence arrays stay in memory."""
import numpy as np
from scipy import stats
import pandas as pd

def fit(y,z,h,hh,adjust=(),standard=False):
    """Household CR1. Standard=True uses observed stratum shares on separate slopes."""
    strata=np.unique(h)
    B=(h[:,None]==strata).astype(float)
    one=z[:,None]
    x=np.column_stack([B,B*one if standard else one,*adjust])
    n,k=x.shape
    assert np.linalg.matrix_rank(x)==k and np.isfinite(x).all()
    load=np.zeros(k)
    if standard:
        load[len(strata):2*len(strata)]=B.mean(axis=0)
    else:
        load[len(strata)]=1
    v=np.linalg.solve(x.T@x,load)
    weights=x@v
    coef=np.linalg.lstsq(x,y,rcond=None)[0]
    beta=load@coef
    assert np.allclose(weights@y,beta,atol=1e-10,rtol=0)
    res=y-x@coef
    code=pd.factorize(hh)[0]
    G=int(code.max()+1)
    assert code.min()>=0 and G>k
    score=np.zeros((G,y.shape[1]))
    np.add.at(score,code,weights[:,None]*res)
    adj=G/(G-1)*(n-1)/(n-k)
    U=score*np.sqrt(adj)
    assert abs(U.sum(0)).max()<1e-10
    return beta,U.T@U,G,k

def twosls(y,d,z,h,hh,adjust):
    """Solve X'Z moment system and use actual structural residuals."""
    B=(h[:,None]==np.unique(h)).astype(float)
    x=np.column_stack([B,*adjust,d])
    inst=np.column_stack([B,*adjust,z])
    n,k=x.shape
    m=inst.T@x
    coeff=np.linalg.solve(m,inst.T@y)
    u=(y-x@coeff)*(inst@np.linalg.inv(m)[-1])[:,None]
    code=pd.factorize(hh)[0]
    G=int(code.max()+1)
    agg=np.zeros((G,y.shape[1]))
    np.add.at(agg,code,u)
    return coeff[-1],agg.T@agg*(G/(G-1)*(n-1)/(n-k))

def ratios(b,V):
    # First element is the uptake contrast, remaining entries are reduced forms.
    m=len(b)-1
    ratio=b[1:]/b[0]
    jac=np.column_stack([-ratio,np.eye(m)])/b[0]
    return ratio,jac@V@jac.T

def record(label,model,scale,b,s2,df,tests=1):
    se=float(np.sqrt(s2))
    q=stats.t.ppf(1-.025/tests,df)
    return dict(specification=model,estimand=scale,outcome=label,estimate=b,se=se,
                lower=b-q*se,upper=b+q*se,df=df,interval_family_size=tests,
                p_unadjusted=2*stats.t.sf(abs(b/se),df))

def contrast(b,V,w):
    return w@b,w@V@w

def linear_map(labels):
    K=5
    m=np.eye(len(labels))
    assert labels==['D','ge1','ge2','ge3','ge4','ge5','released']
    L={name:w for name,w in zip(labels,m)}
    L['A']=m[1]
    L['R']=m[2:K+1].sum(0)
    L['T']=m[1:K+1].sum(0)
    L['R_minus_A']=L['R']-L['A']
    L['repeat_cap3']=m[2]+m[3]
    L['total_cap3']=m[1]+m[2]+m[3]
    L['repeat_released']=m[-1]-m[1]
    L['above5_released']=m[-1]-L['T']
    return L

