"""From Analysis run python capacity.py after the supplied notebook, or use the included CSV.
Whole-workpiece bootstrap within test folds, with raw scores held fixed and cutoffs recomputed.
"""
import numpy as np
import pandas as pd
from pathlib import Path
out=Path(__file__).resolve().parent/'s04_results'
p=pd.read_csv(out/'all_predictions.csv')
assert p.run_id.is_unique and p.groupby('workpiece_id').fold.nunique().max()==1
assert len(p)==4307 and p.workpiece_result.eq('OK').all()
methods=['basic','physical','no_seat','no_unload','fixed']
cuts=np.arange(1,51)
rng=np.random.default_rng(2702)
B=3000
hits=np.zeros((B+1,len(cuts),len(methods)),int)
budget=np.zeros((B+1,len(cuts)),int)
den=np.zeros(B+1,int)
detail=[]
for k,t in p.groupby('fold'):
    t=t.reset_index(drop=True)
    g=pd.factorize(t.workpiece_id)[0]
    n=g.max()+1
    y=t.scenario_condition.eq('faulty').to_numpy(int)
    orders=[t.sort_values(['raw_'+m,'run_id'],ascending=[False,True]).index.to_numpy() for m in methods]
    for start in range(0,B+1,100):
        sl=slice(start,min(B+1,start+100))
        l=sl.stop-start
        w=rng.multinomial(n,np.ones(n)/n,l)[:,g]
        if start==0:w[0]=1
        den[sl]+=w@y
        K=w.sum(1)[:,None]*cuts//100
        budget[sl]+=K
        for m,order in enumerate(orders):
            for j,weights in enumerate(w[:,order]):
                ix=np.repeat(order,weights)
                hits[start+j,:,m]+=np.r_[0,y[ix].cumsum()][K[j]]
    for q in [10,20,30,40]:
        mark=np.zeros((len(t),len(methods)),int)
        for i,o in enumerate(orders):mark[o[:len(t)*q//100],i]=1
        d=t[['run_id','fold','class_value','scenario_condition']].copy()
        d['budget_pct']=q
        d[methods]=mark
        detail.append(d)
assert np.all(hits<=budget[:,:,None])
diff=100*(hits[:,:,1,None]-hits[:,:,[0,2]])/den[:,None,None]
rows=pd.DataFrame(hits[0],columns=methods)
rows.insert(0,'reviews',budget[0]);rows.insert(0,'percent',cuts)
for j,name in enumerate(['basic','no_seat']):
    rows['gap_'+name]=diff[0,:,j]
    rows['low_'+name],rows['high_'+name]=np.quantile(diff[1:,:,j],[.025,.975],axis=0)
    # Simultaneous approximation across all 50 budgets for this contrast
    r=np.quantile(np.max(abs(diff[1:,:,j]-diff[0,:,j]),axis=1),.95)
    rows['band_radius_'+name]=r
print(rows[rows.percent%5==0].round(2).to_string(index=False))
rows.to_csv(out/'capacity.csv',index=False)
d=pd.concat(detail)
d.to_csv(out/'selections.csv',index=False)
pos=d[d.scenario_condition=='faulty'].copy()
pos['family']=pos.class_value.str[0]
res=pos.groupby(['budget_pct','family'])[methods].sum()
res.to_csv(out/'family_yield.csv')
print(res.loc[30])
for q,b in pos.groupby('budget_pct'):
    print(q,'gained, displaced',int((b.physical>b.basic).sum()),int((b.physical<b.basic).sum()))
print('above band',cuts[diff[0,:,0]>rows.band_radius_basic.iloc[0]])

