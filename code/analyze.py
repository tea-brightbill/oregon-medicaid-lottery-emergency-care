"""Run after the protocol is locked and source hashes are checked."""
from pathlib import Path
import json,hashlib,sys
import numpy as np
import pandas as pd
from scipy.stats import t
from estimators import fit,record,linear_map,contrast,twosls,ratios
from ingest import load
R=Path('results')

def save(name,values):
    pd.DataFrame(values).to_csv(R/(name+'.csv'),index=False,lineterminator='\n')

def extension(df):
    v,z,h,hh,d,pre,anypre,miss=[df[k].to_numpy(dtype=float) for k in ('visits','offer','size','house','coverage','pre','preany','missing')]
    thresh=(v[:,None]>=np.arange(1,6)).astype(float)
    labels=['D','ge1','ge2','ge3','ge4','ge5','released']
    y=np.column_stack([d,thresh,v])
    assert (thresh.sum(1)==np.minimum(5,v)).all()
    assert (thresh[:,1:].sum(1)==np.maximum(0,np.minimum(5,v)-1)).all()
    assert (thresh[:,0]==df['any']).all()
    effects=[];cov=[];stages=[]
    L=linear_map(labels)
    base=[anypre,np.minimum(pre,5)]+([miss] if miss.sum() else [])
    for spec,controls in [('adjusted',base),('design',[]),('person_share',[])]:
        b,V,G,k=fit(y,z,h,hh,controls,spec=='person_share')
        for i,o in enumerate(labels):
            for j,q in enumerate(labels):
                cov.append(dict(specification=spec,row=o,column=q,value=V[i,j]))
        assert np.linalg.eigvalsh(V).min()>-1e-12
        strength=b[0]**2/V[0,0]
        stages.append(dict(specification=spec,persons=len(v),households=G,columns=k,first_stage=b[0],se=np.sqrt(V[0,0]),cluster_F=strength))
        if strength<10:raise RuntimeError('Weak first stage. Invert Anderson-Rubin tests before reporting coverage effects.')
        if spec!='person_share':
            iv,IV=ratios(b,V)
            b2,v2=twosls(y[:,1:],d,z,h,hh,controls)
            assert np.max(abs(iv-b2))<1.e-10 and np.max(abs(IV-v2))<1.e-10
        for o,w in L.items():
            fam=5 if o.startswith('ge') else 1
            effects.append(record(o,spec,'ITT',*contrast(b,V,w),G-1,fam))
            if o!='D' and spec!='person_share':
                effects.append(record(o,spec,'IV',*contrast(iv,IV,w[1:]),G-1,fam))
    save('effects',effects);save('joint_covariance',cov);save('first_stages',stages)
    # Arm summaries are descriptive and not adjusted for differential selection chances.
    obs=[]
    for arm in [0,1]:
        j=z==arm
        for name,w in L.items():
            a=y[j]@w
            obs.append(dict(offer=arm,outcome=name,persons=len(a),total=int(a.sum()),mean=a.mean()))
    save('observed',obs)
    print(pd.DataFrame(effects).query("specification=='adjusted' and outcome in ['A','R','T','R_minus_A','D','released']")[['estimand','outcome','estimate','se','lower','upper']].to_string(index=False))

def replicate(df):
    v,z,h,hh,d,pre,anypre,miss=[df[k].to_numpy(dtype=float) for k in ('visits','offer','size','house','coverage','pre','preany','missing')]
    anyv=1.*(v>0)
    result={}
    def mean(name,x,valid):
        result[name+'_control']=(x[(z==0)&valid].mean(),None)
    def basefit(name,x,valid):
        b,V,G,k=fit(x[valid,None],z[valid],h[valid],hh[valid])
        result[name]=(b[0],np.sqrt(V[0,0]))
    full=np.ones(len(v),dtype=bool)
    mean('coverage',d,full)
    basefit('coverage_design',d,full)
    extras=[]
    for name,x,lag in [('any',anyv,anypre),('count',v,pre)]:
        mean(name,x,full)
        mean('pre_'+name,lag,full)
        basefit('pre_'+name+'_diff',lag,full)
        controls=[lag]+([miss] if name=='count' and miss.sum() else [])
        b,V,G,k=fit(np.column_stack([d,x]),z,h,hh,controls)
        iv,IV=twosls(x[:,None],d,z,h,hh,controls)
        rb,rv=ratios(b,V)
        assert np.max(abs(rb-iv))<1.e-10 and np.max(abs(rv-IV))<1.e-10
        if name=='any':result['coverage_baseline']=(b[0],np.sqrt(V[0,0]))
        result[name+'_itt']=(b[1],np.sqrt(V[1,1]))
        result[name+'_iv']=(iv[0],np.sqrt(IV[0,0]))
        for which,est,var in [('FS',b[0],V[0,0]),('ITT',b[1],V[1,1]),('IV',iv[0],IV[0,0])]:
            extras.append(record(name,'published_controls',which,est,var,G-1))
    save('replication_models',extras)
    out=[]
    for ref in pd.read_csv('docs/benchmarks.csv').itertuples():
        val,se=result[ref.metric]
        for x,raw,digits,stat in [(val,ref.estimate,ref.decimals,'estimate'),(se,ref.se,ref.se_decimals,'se')]:
            if x is None:continue
            dif=x-raw
            out.append(dict(source=ref.reference,quantity=ref.metric,statistic=stat,published=raw,public_use=x,difference=dif,
                            within_display_precision=abs(dif)<=.5*10.**(-digits)+1e-12))
    save('comparison',out)
    print(pd.DataFrame(out).query('not within_display_precision').to_string(index=False))


def diagnostics(df):
    q=df.loc[df.raw_pre.notna()&df.raw_post.notna()]
    z,h,hh,d,x,ypre=[q[c].to_numpy(float) for c in ('offer','size','house','coverage','raw_post','raw_pre')]
    b,v,G,k=fit(np.column_stack([d,x]),z,h,hh,[ypre])
    iv,IV=twosls(x[:,None],d,z,h,hh,[ypre])
    obs=[]
    for what,value,variance in [('FS',b[0],v[0,0]),('ITT',b[1],v[1,1]),('IV',iv[0],IV[0,0])]:
        obs.append(dict(n=len(q),**record('count','complete_pairs',what,value,variance,G-1)))
    save('observed_pairs',obs)
    z,h,u,pre,miss,visits=[df[c].to_numpy(float) for c in ('offer','size','preany','pre','missing','visits')]
    X=np.column_stack([h[:,None]==np.unique(h),u,np.minimum(pre,5),miss])
    zr=z-X@np.linalg.lstsq(X,z,rcond=None)[0]
    w=zr/(zr@z)
    withheld=df.raw_post.isna().to_numpy()
    b=w@np.maximum(0,np.minimum(5,visits)-1)
    lo=b-4*w[withheld&(w>0)].sum()
    hi=b-4*w[withheld&(w<0)].sum()
    assert lo<=b<=hi
    save('coarsening',[dict(records=int(withheld.sum()),min_point=lo,reference=b,max_point=hi)])

if __name__=='__main__':
    lock=json.loads(Path('evidence/protocol_lock.json').read_text())
    for file,digest in lock['sha256'].items():
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==digest
    frame=load(Path(sys.argv[1]))
    replicate(frame)
    extension(frame)
    diagnostics(frame)

