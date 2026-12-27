"""Audit the aggregate evidence offline using Python's standard library only."""
from pathlib import Path
import json,sys,hashlib,csv,math,re,statistics,base64
root=Path(__file__).resolve().parent
def sha(file):return hashlib.sha256((root/file).read_bytes()).hexdigest()
def read(name):
    with (root/'results'/(name+'.csv')).open(encoding='utf8',newline='') as f:return list(csv.DictReader(f))
def near(x,y,tol=1e-9):
    assert math.isclose(float(x),float(y),rel_tol=tol,abs_tol=tol),(x,y)
def files():
    name='MANIFEST.sha256'
    rows=(root/name).read_text('utf8').splitlines()
    mapping={s[66:]:s[:64] for s in rows}
    assert len(mapping)==len(rows)
    for k,v in mapping.items():
        assert '..' not in Path(k).parts and not Path(k).is_absolute() and sha(k)==v,k
    local={f.relative_to(root).as_posix() for f in root.rglob('*') if f.is_file() and '.git' not in f.relative_to(root).parts}
    assert local==set(mapping)|{name},local.symmetric_difference(set(mapping)|{name})
    lock=json.loads((root/'evidence/protocol_lock.json').read_text())
    for k,v in lock['sha256'].items():assert sha(k)==v
    count=0
    for k in mapping:
        if k.endswith('.md'):
            for p in re.findall(r'\]\(([^)]+)\)',(root/k).read_text('utf8')):
                if p.startswith(('https://','http://','#')):continue
                assert ((root/k).parent/p.split('#')[0]).resolve().relative_to(root).as_posix() in local,(k,p)
                if '#' in p:
                    dest,anchor=p.split('#',1)
                    assert 'id="'+anchor+'"' in ((root/k).parent/dest).read_text('utf8')
                count+=1
    print('PASS',len(local),'files including manifest, protocol hashes,',count,'local Markdown links')
def effectchecks():
    rows=read('effects')
    cov=read('joint_covariance')
    stages=read('first_stages')
    col=['D','ge1','ge2','ge3','ge4','ge5','released']
    form={k:[k] for k in col}
    form.update(A=['ge1'],R=col[2:6],T=col[1:6],R_minus_A=col[2:6]+['-ge1'],repeat_cap3=col[2:4],
      total_cap3=col[1:4],repeat_released=['released','-ge1'],above5_released=['released']+['-'+k for k in col[1:6]])
    def weight(keys):
        return {i:keys.count(i)-keys.count('-'+i) for i in col}
    def dot(b,w):
        return math.fsum(w[i]*b[i] for i in col)
    def quantile(p,df):
        # Student-t expansion to third order, verified only for this large number of clusters.
        assert df>10000
        z=statistics.NormalDist().inv_cdf(p)
        return z+(z**3+z)/(4*df)+(5*z**5+16*z**3+3*z)/(96*df**2)+(3*z**7+19*z**5+17*z**3-15*z)/(384*df**3)
    assert len(cov)==147 and len(stages)==3 and len(rows)==73
    done=0
    for stage in stages:
        s=stage['specification']
        c={(r['row'],r['column']):float(r['value']) for r in cov if r['specification']==s}
        for i in col:
            for j in col:near(c[i,j],c[j,i],1e-13)
        m={(r['estimand'],r['outcome']):r for r in rows if r['specification']==s}
        b={k:float(m['ITT',k]['estimate']) for k in col}
        near(b['D'],stage['first_stage'])
        near(b['D']**2/c['D','D'],stage['cluster_F'])
        for k,lst in form.items():
            for mode in ('ITT','IV'):
                if mode=='IV' and (s=='person_share' or k=='D'):continue
                r=m[mode,k]
                w=weight(lst)
                val=dot(b,w)
                if mode=='IV':
                    val/=b['D']
                    w['D']=-val
                    w={i:w[i]/b['D'] for i in col}
                variance=math.fsum(w[i]*w[j]*c[i,j] for i in col for j in col)
                se=math.sqrt(variance)
                near(val,r['estimate']);near(se,r['se'])
                fam=5 if k.startswith('ge') else 1
                assert int(r['interval_family_size'])==fam
                df=int(stage['households'])-1
                assert df==int(r['df'])
                q=quantile(1-.025/fam,df)
                near(val-q*se,r['lower']);near(val+q*se,r['upper'])
                done+=1
    assert done==len(rows)
    obs=read('observed')
    for arm in ['0','1']:
        x={r['outcome']:int(r['total']) for r in obs if r['offer']==arm}
        assert x['ge1']>=x['ge2']>=x['ge3']>=x['ge4']>=x['ge5']>=0
        for k,lst in form.items():near(x[k],dot(x,weight(lst)))
        for r in obs:
            if r['offer']==arm:near(int(r['total'])/int(r['persons']),r['mean'])
    print('PASS',done,'ITT/IV estimates, clustered SE and limits from seven coefficients and covariance per model. Arm identities passed.')
    for r in read('comparison'):near(float(r['public_use'])-float(r['published']),r['difference'])
    checks=read('R_checks')
    assert all(float(r['max_error'])<=float(r['tolerance']) for r in checks)
    print('PASS published differences and',sum(int(r['values']) for r in checks),'stored R comparisons. No participant data read.')
if __name__=='__main__':
    if not __debug__:raise SystemExit('Enable Python assertions')
    files()
    effectchecks()
    from verify_caps import audit
    audit()

