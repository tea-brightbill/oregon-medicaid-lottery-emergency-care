"""Read three authorized Stata inputs in memory. Write aggregate checks only."""
import hashlib,json,zipfile,io
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import f
from estimators import fit,record

def save(n,rows):
    pd.DataFrame(rows).to_csv(Path('results')/(n+'.csv'),index=False,lineterminator='\n')
def load(path):
    proof=json.loads(Path('evidence/sources.json').read_text())['distribution']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==proof['sha256']
    with zipfile.ZipFile(path) as z:
        def take(name,cols,n):
            ref=next(r for r in proof['selected'] if r['member'].endswith('/oregonhie_'+name+'_vars.dta'))
            raw=z.read(ref['member'])
            assert hashlib.sha256(raw).hexdigest()==ref['sha256']
            df=pd.read_stata(io.BytesIO(raw),columns=['person_id']+cols.split(),convert_dates=False,convert_categoricals=False)
            assert len(df)==df.person_id.nunique()==n
            return df
        a=take('descriptive','household_id treatment numhh_list birthyear_list female_list english_list first_day_list',74922)
        d=take('stateprograms','ohp_all_ever_firstn_30sep2009',74922)
        e=take('ed','sample_ed any_visit_ed num_visit_cens_ed any_visit_pre_ed num_visit_pre_cens_ed',24646)
    assert (e.sample_ed==1).all()
    a=a.merge(d,how='inner',on='person_id',validate='1:1')
    assert len(a)==74922 and a.household_id.notna().all()
    g=a.groupby('household_id')
    assert g.treatment.nunique().max()==g.numhh_list.nunique().max()==1
    hh_diff=int((g.numhh_list.first()!=g.size()).sum())
    a['eligible']=a.person_id.isin(e.person_id).astype(int)
    m=a.merge(e,on='person_id',how='inner',validate='1:1')
    assert len(m)==24646 and m.household_id.nunique()==22188
    assert m.groupby('numhh_list').treatment.nunique().min()==2
    m=m.rename(columns=dict(treatment='offer',numhh_list='size',household_id='house',ohp_all_ever_firstn_30sep2009='coverage',
      any_visit_ed='any',any_visit_pre_ed='preany',num_visit_cens_ed='raw_post',num_visit_pre_cens_ed='raw_pre'))
    for k in ['any','preany','coverage','offer','female_list','english_list','first_day_list']:
        assert m[k].isin([0,1]).all(),k
    for k,flag,top,n,dest in [('raw_post','any',22,24,'visits'),('raw_pre','preany',17,12,'pre')]:
        v=m[k]
        assert set(v.dropna())==set(range(top+1)) and v.isna().sum()==n
        assert (m.loc[v.isna(),flag]==1).all()
        # This is a bounded outcome, not an imputation of actual visits.
        m[dest]=v.fillna(top).clip(upper=top).astype(float)
        assert ((m[dest]>0)==m[flag]).all()
    m['missing']=m.raw_pre.isna().astype(int)
    pair=m.raw_pre.notna()&m.raw_post.notna()
    assert pair.sum()==24615
    flow=dict(lottery_list=len(a),state_records=len(d),list_households=a.household_id.nunique(),
      listed_vs_retained_size_discordant_households=hh_diff,selected_list=int(a.treatment.sum()),
      outside_ed=len(a)-len(m),ed_persons=len(m),ed_households=m.house.nunique(),
      offered=int(m.offer.sum()),control=int((m.offer==0).sum()),prior_count_withheld=int(m.raw_pre.isna().sum()),
      followup_count_withheld=int(m.raw_post.isna().sum()),complete_pairs=int(pair.sum()))
    save('cohort',[flow]);print(flow,flush=True)
    bal=[]
    def table(X,z,h,hh,names,sample):
        b,V,G,k=fit(X,z,h,hh)
        for i,o in enumerate(names):
            row=record(o,'design','difference',b[i],V[i,i],G-1)
            row.update(sample=sample,control=X[z==0,i].mean(),offered=X[z==1,i].mean())
            bal.append(row)
        if len(b)>1:
            F=b@np.linalg.solve(V,b)/len(b)
            save('balance_joint',[dict(F=F,numerator_df=len(b),denominator_df=G-1,p=f.sf(F,len(b),G-1))])
    table(a[['eligible']].to_numpy(float),a.treatment.to_numpy(float),a.numhh_list.to_numpy(),a.household_id,['in_ed_sample'],'full')
    names=['birthyear_list','female_list','english_list','first_day_list','preany','pre']
    z=m.offer.to_numpy(float);h=m['size'].to_numpy();hh=m.house
    table(m[names].to_numpy(float),z,h,hh,names,'ED')
    save('balance',bal)
    # Audit realized overlap weights without exposing small arm cells or household data.
    strata=[]
    for size,x in m.groupby('size'):
        p=x.offer.mean()
        strata.append(dict(listed=int(size),persons=len(x),person_weight=len(x)/len(m),weight=len(x)*p*(1-p)))
    total=sum(r['weight'] for r in strata)
    for r in strata:r['weight']=r.pop('weight')/total
    # Pool the two multiple-entry strata in the public display only.
    grouped=[]
    for key,part in [('one',strata[:1]),('multiple',strata[1:])]:
        grouped.append(dict(listed=key,persons=sum(t['persons'] for t in part),
          person_weight=sum(t['person_weight'] for t in part),weight=sum(t['weight'] for t in part)))
    save('weights',grouped)
    return m

