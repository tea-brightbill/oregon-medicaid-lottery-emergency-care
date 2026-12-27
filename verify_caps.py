"""Offline reconstruction of the post-review results. No scientific packages."""
from pathlib import Path
import csv,json,math,statistics,hashlib
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def unq(data,*names):
    ans={tuple(r[name] for name in names):r for r in data}
    assert len(data)==len(ans)
    return ans
def close(x,y,tol=1e-8):
    assert abs(float(x)-float(y))<=tol,(x,y)
def digest(key):return hashlib.sha256((root/key).read_bytes()).hexdigest()
def audit():
    sha='6c464d96893064dc62ed6647b4540ca9b61da405c0bafbef2ded163dd4aaeb58'
    assert digest('evidence/initial_manifest.sha256')==sha
    assert digest('evidence/supplement_lock.json')=='2b130abe3031364d01b53bdb396ff41fb7e86afdcd10299a60aa859edba0d631'
    lock=json.loads((root/'evidence/supplement_lock.json').read_text('utf8'))
    for k,v in lock['sha256'].items():assert digest(k)==v,k
    old={s[66:]:s[:64] for s in (root/'evidence/initial_manifest.sha256').read_text('utf8').splitlines()}
    edits={'README.md','code/report.py','code/check_editions.py','code/check_html.cjs','docs/Policy.md',
        'docs/Reproduce.md','docs/Results.md','docs/Verification.md','report/Study.pdf','report/Study.html','verify.py'}
    assert len(old)==44 and len(set(old)-edits)==33
    for k in set(old)-edits:assert digest(k)==old[k],k
    print('PASS 33 preserved files, original manifest, locked sources and both protocols')
    effects=unq([r for r in read('results/effects.csv') if r['estimand']=='ITT'],'specification','outcome')
    V=unq(read('results/joint_covariance.csv'),'specification','row','column')
    sub='supplement/results/'
    cap=unq(read(sub+'cap_effects.csv'),'specification','cap','component')
    details=unq(read(sub+'covariance_terms.csv'),'specification','cap')
    refs=unq(read('docs/reviewer_caps.csv'),'cap')
    reviewed=unq(read(sub+'reference_comparison.csv'),'cap','quantity')
    assert len(cap)==48 and len(details)==12 and len(refs)==4 and len(reviewed)==12
    def quant(m,n):
        z=statistics.NormalDist().inv_cdf(1-.025/m)
        return z+(z**3+z)/(4*n)+(5*z**5+16*z**3+3*z)/(96*n**2)+(3*z**7+19*z**5+17*z**3-15*z)/(384*n**3)
    def info(s,x):return effects[s,x]
    def cov(i,j):
        return 1.e6*float(V[s,'ge'+str(i),'ge'+str(j)]['value'])
    counts=[0,0,0];matched=0
    for s in ('adjusted','design','person_share'):
        df=int(info(s,'ge1')['df'])
        assert df==22187
        for k in range(2,6):
            g=str(k)
            parts={'first':[1],'repeat':list(range(2,k+1)),'total':list(range(1,k+1)),'gap':[-1]+list(range(2,k+1))}
            rowcov=details[s,g]
            close(rowcov['added_threshold_effect'],float(info(s,'ge'+g)['estimate'])*1000)
            close(rowcov['cov_first_repeat'],sum(cov(1,j) for j in parts['repeat']))
            for key,idx in parts.items():
                obs=cap[s,g,key]
                a=math.fsum(math.copysign(1,j)*1000*float(info(s,'ge'+str(abs(j)))['estimate']) for j in idx)
                variance=math.fsum((1 if j*l>0 else -1)*cov(abs(j),abs(l)) for j in idx for l in idx)
                close(rowcov['variance_'+key],variance)
                u=math.sqrt(variance)
                close(a,obs['estimate']);close(u,obs['cluster_se'])
                assert df==int(obs['df'])
                t=quant(1,df)
                close(obs['t_pointwise'],t,1e-10)
                lo=a-t*u;hi=a+t*u
                close(obs['lower95'],lo);close(obs['upper95'],hi)
                prev={'first':'A','repeat':'R','total':'T','gap':'R_minus_A'}[key] if k==5 else (
                     {'repeat':'repeat_cap3','total':'total_cap3'}.get(key) if k==3 else None)
                if prev:
                    for col,n in [('estimate',a),('se',u),('lower',lo),('upper',hi)]:close(1000*float(info(s,prev)[col]),n)
                if key!='gap':
                    assert all(obs[c]=='' for c in ['family_size','t_simultaneous','lower_family95','upper_family95'])
                    if key=='repeat':counts[0]+=int(lo>0)
                    continue
                assert int(obs['family_size'])==12
                t12=quant(12,df)
                close(obs['t_simultaneous'],t12,1e-10)
                close(obs['lower_family95'],a-t12*u);close(obs['upper_family95'],a+t12*u)
                counts[1]+=int(lo>0 or hi<0);counts[2]+=int(abs(a)>t12*u)
                if s=='adjusted':
                    for f,field,b in [('estimate','estimate',a),('lower95','lower',lo),('upper95','upper',hi)]:
                        x=reviewed[g,f]
                        target=float(refs[g,][field])
                        close(x['reference'],target);close(x['reconstructed'],b);close(x['difference'],b-target)
                        ok=abs(b-target)<=.005+1e-10
                        assert str(ok)==x['within_precision']
                        matched+=int(ok)
    assert counts==[12,1,0] and matched==12
    checks=read(sub+'R_checks.csv')
    assert len(checks)==16 and sum(int(r['values']) for r in checks)==408
    assert all(0<=float(r['maximum_absolute_error'])<=float(r['tolerance']) for r in checks)
    print('PASS 48 component effects and pointwise intervals, 12 simultaneous intervals, 12 reviewer values and 408 recorded R comparisons')
    print('Positive pointwise repeat intervals:',counts[0],'/ 12. Gaps excluding zero (pointwise, simultaneous):',counts[1:])
if __name__=='__main__':
    if not __debug__:raise SystemExit('Use Python without -O')
    audit()

