"""Post-review cap sensitivity from locked aggregates. Run at the candidate root."""
from pathlib import Path
import hashlib,json,csv,datetime
import numpy as np
from scipy.stats import t

root=Path('.')
out=root/'supplement/results'
def read(f):
    with open(f,encoding='utf-8',newline='') as h:return list(csv.DictReader(h))
def write(f,rows):
    with (out/f).open('w',encoding='utf-8',newline='') as h:
        w=csv.DictWriter(h,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def check_lock():
    lock='evidence/supplement_lock.json'
    assert digest(lock)=='2b130abe3031364d01b53bdb396ff41fb7e86afdcd10299a60aa859edba0d631'
    record=json.loads(Path(lock).read_text('utf8'))
    for file,h in record['sha256'].items():assert digest(file)==h,file
    initial={s[66:]:s[:64] for s in Path('evidence/initial_manifest.sha256').read_text('utf8').splitlines()}
    assert len(initial)==44
    for k,v in initial.items():
        if k.startswith('results/'):assert digest(k)==v,k
def require(x,y,tol=1e-8):
    assert np.allclose(x,y,rtol=0,atol=tol),(x,y)
def main():
    print('Started UTC',datetime.datetime.now(datetime.timezone.utc).isoformat(),flush=True)
    check_lock()
    B=read('results/effects.csv');C=read('results/joint_covariance.csv')
    stages=read('results/first_stages.csv')
    order=['D','ge1','ge2','ge3','ge4','ge5','released']
    rows=[];audit=[]
    specs=['adjusted','design','person_share']
    for s in specs:
        st,=[r for r in stages if r['specification']==s]
        df=int(st['households'])-1
        assert int(st['persons'])==24646 and df==22187
        z={r['outcome']:r for r in B if r['specification']==s and r['estimand']=='ITT'}
        assert len(z)==15 and all(int(r['df'])==df for r in z.values())
        b=np.array([float(z[k]['estimate']) for k in order])
        v={(r['row'],r['column']):float(r['value']) for r in C if r['specification']==s}
        V=np.array([[v[i,j] for j in order] for i in order])
        assert len(v)==49 and np.linalg.eigvalsh(V).min()>-1e-12
        require(V,V.T,1e-14)
        require(np.sqrt(V.diagonal()),[float(z[k]['se']) for k in order],1e-12)
        q=t.ppf(1-.05/2,df);q12=t.ppf(1-.05/(2*12),df)
        last=0.
        for K in range(2,6):
            A=np.eye(7)[1]
            R=np.eye(7)[2:K+1].sum(axis=0)
            W=np.array([A,R,A+R,R-A])
            est=1000*(W@b)
            cov=(W@V@W.T)*1e6
            assert min(cov.diagonal())>0
            se=np.sqrt(cov.diagonal())
            require(est[1]-last,1000*b[K]);last=est[1]
            require(est[1]+est[0],est[2]);require(est[1]-est[0],est[3])
            require(cov[1,1]+cov[0,0]-2*cov[0,1],cov[3,3])
            for i,key in enumerate(['first','repeat','total','gap']):
                r=dict(specification=s,cap=K,component=key,estimate=est[i],cluster_se=se[i],df=df,
                    t_pointwise=q,lower95=est[i]-q*se[i],upper95=est[i]+q*se[i],
                    family_size='',t_simultaneous='',lower_family95='',upper_family95='')
                if key=='gap':
                    r.update(family_size=12,t_simultaneous=q12,lower_family95=est[i]-q12*se[i],upper_family95=est[i]+q12*se[i])
                    assert r['lower_family95']<r['lower95']<r['upper95']<r['upper_family95']
                rows.append(r)
                ref=['A','R','T','R_minus_A'][i] if K==5 else ('A' if not i else {3:{1:'repeat_cap3',2:'total_cap3'}}.get(K,{}).get(i))
                if ref:
                    require([r[k] for k in ['estimate','cluster_se','lower95','upper95']],[float(z[ref][k])*1000 for k in ['estimate','se','lower','upper']])
            audit.append(dict(specification=s,cap=K,variance_first=cov[0,0],variance_repeat=cov[1,1],cov_first_repeat=cov[0,1],
                 variance_total=cov[2,2],variance_gap=cov[3,3],added_threshold_effect=1000*b[K]))
    assert len(rows)==48 and len(audit)==12
    write('cap_effects.csv',rows);write('covariance_terms.csv',audit)
    # The reviewer values enter only at this comparison step.
    refs={int(r['cap']):r for r in read('docs/reviewer_caps.csv')}
    compare=[]
    for r in rows:
        if r['component']!='gap':continue
        print(r['specification'],r['cap'],*[round(r[k],5) for k in ['estimate','cluster_se','lower95','upper95','lower_family95','upper_family95']])
        if r['specification']!='adjusted':continue
        for k,f in [('estimate','estimate'),('lower95','lower'),('upper95','upper')]:
            x=r[k];target=float(refs[r['cap']][f])
            compare.append(dict(cap=r['cap'],quantity=k,reconstructed=x,reference=target,difference=x-target,within_precision=abs(x-target)<=.005+1e-10))
    write('reference_comparison.csv',compare)
    print('Reviewer numbers agreeing at displayed precision',sum(x['within_precision'] for x in compare),'of',len(compare))
    print('Critical values',q,q12)
    print('Finished UTC',datetime.datetime.now(datetime.timezone.utc).isoformat())
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    main()

