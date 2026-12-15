"""Run with Python 3. No third-party dependencies. Inputs are rounded Tables 2, 4, 6 and 7."""
import csv
from pathlib import Path
def save(name,header,rows):
    with Path(__file__).with_name(name+'.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def interval(d,s):
    return max(0,d-s)/(1-s),min(d,1-s)/(1-s)
families=[]
for name,s,d,f in [('Screw',.128,.398,.282),('Surface',.386,.866,.910),('Component',.364,.650,.372),('Environment',.286,.624,.690),('Process',.019,.512,.235)]:
    a,b=interval(d,s);c,e=interval(f,s)
    families.append([name,s,d,f,a,b,c,e,a-e,b-c])
    print(name,*(round(100*z,2) for z in (a,b,c,e,a-e,b-c)))
save('family_bounds','family station fixed forest fixed_lo fixed_hi forest_lo forest_hi difference_lo difference_hi',families)
alerts=[]
for p in [.001,.01,.05,.514]:
    for name,r,h in [('Fixed',.470,.047),('Selected',.559,.047),('SVM',.517,.047),('Forest',.628,.044),('Hybrid',.620,.04)]:
        tp=1000*p*.77*r;fp=1000*(1-p)*.958*h
        alerts.append([p,name,tp,fp,tp+fp,tp/(tp+fp)])
save('alerts','prevalence model true_per_1000 nominal_per_1000 total_per_1000 precision',alerts)
costs=[]
for name,e,b,i in [('Station',.770,.042,0),('DT-SA',.264,.052,.172),('Hybrid',.231,.050,.155),('Forest',.217,.049,.163)]:
    print(name,'reconstructed',1000*(.514*20*e+.486*b+.2*i))
    for p in [.001,.01,.05,.514]:
        for i0 in ([.04,.08,.12] if i else [0]):
            i1=(i-.486*i0)/.514
            assert 0<=i1<=.770-e and 0<=i0<=1-b
            for cap in [1,.05]:
                for sens in [1,.9]:
                    demand=p*i1+(1-p)*i0
                    q=min(1,cap/demand) if demand else 1
                    loss=e+(1-q*sens)*i1
                    cost=1000*(20*p*loss+(1-p)*b+.2*q*demand)
                    costs.append([p,name,i0,i1,cap,sens,demand,q,loss,cost])
                    if i0 in (0,.08) and cap==.05 and sens==.9:print(p,round(cost,2))
save('policies','prevalence policy nominal_inspection deviation_inspection cap sensitivity demand served_fraction escape cost_per_1000',costs)
