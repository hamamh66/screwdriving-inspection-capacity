"""Regenerate manuscript vector figures from the included feature and decision arrays."""
from pathlib import Path
import numpy as np,pandas as pd
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
root=Path(__file__).resolve().parents[1]
D=root/'Analysis/s04_results'
p=pd.read_csv(D/'all_predictions.csv')
f=np.load(D/'features.npz')
assert np.array_equal(f['run_id'],p.run_id)
X=f['X']
C=pd.read_csv(D/'capacity.csv')
nav='#15344B';green='#00796C';red='#B5481A';mid='#476376';light='#D8E4EA'
def start(name,h):
 global c
 c=Canvas(str(root/name),pagesize=(600,h))
 c.setTitle(Path(name).stem)
def tx(x,y,s,size=12,b=False,col=nav,align='left'):
 c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.setFillColor(HexColor(col))
 {'left':c.drawString,'mid':c.drawCentredString,'right':c.drawRightString}[align](x,y,s)
def line(x,y,u,v,col=light,w=1):
 c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,y,u,v)
def poly(points,color,w=1,fill=False):
 a=c.beginPath();a.moveTo(*points[0])
 for point in points[1:]:a.lineTo(*point)
 if fill:a.close()
 c.setStrokeColor(HexColor(color));c.setFillColor(HexColor(color));c.setLineWidth(w);c.drawPath(a,stroke=int(not fill),fill=int(fill))
def box(x,y,w,h,col):
 c.setFillColor(HexColor(col));c.rect(x,y,w,h,fill=1,stroke=0)
def arrow(x,y,u):
 line(x,y,u,y,mid,1.5);poly([(u,y),(u-6,y+4),(u-6,y-4)],mid,fill=True)
def screw(x,y,offset):
 # Section through a polymer boss and the upper plate
 for sign in [-1,1]:
  a=x-44 if sign<0 else x+12
  box(a,y,32,43,'#B6DAD5');box(a,y+45,32,13,'#94AABC')
  for i in range(4):
   line(a+4,y+3+i*8,a+12,y+11+i*8,green,.6)
 yy=y+58+offset
 box(x-20,yy,40,10,nav);box(x-8,yy-51,16,51,'#416379')
 for i in range(7):line(x-11,yy-49+7*i,x+11,yy-43+7*i,nav,2)
 box(x-5,yy+5,10,5,'#FFFFFF')
start('Figures/Framework.pdf',380)
tx(8,360,'A   From thread formation to the station decision',15,True)
for i,(label,desc) in enumerate([('Thread forming','Torque trend and work'),('Head seating','Contact angle and slope'),('Torque release','Spring-back and unloading')]):
 x=90+i*195;screw(x,230,[25,0,0][i]);tx(x,211,label,13,True,nav,'mid');tx(x,194,desc,11,False,mid,'mid')
 if i<2:arrow(x+64,265,x+127)
line(7,180,593,180)
tx(8,158,'B   Secondary screening of recorded assembly runs',15,True)
for x,w,title,t,u in [(8,142,'Station verdict','5,000 runs','693 rejected'),(176,170,'Accepted traces','4,307 runs','1,978 deviations'),(372,220,'Rank for inspection','4 basic or 18 physical features','Workpiece-grouped testing')]:
 box(x,78,w,64,'#EAF1F4');tx(x+9,124,title,12,True);tx(x+9,106,t,11);tx(x+9,89,u,11)
arrow(151,110,174);arrow(347,110,370)
for x,title,s,col in [(8,'Fixed nominal alarm target','Compare recall and workload at 5%.',green),(305,'Fixed inspection capacity','Compare the same number of reviews.',red)]:
 line(x,64,x+287,64,col,2);tx(x+6,43,title,13,True,col);tx(x+6,22,s,12)
c.save()
start('Figures/Seating.pdf',337)
tx(10,315,'A   Torque at the end of loading',15,True)
for x,col,s in [(347,green,'Nominal'),(449,red,'Deviation')]:
 line(x,319,x+19,319,col,2.8);tx(x+24,315,s,11,True,col)
data=[]
for j,(cl,title) in enumerate([('201','Damaged contact surface'),('303','Reduced glass fibre'),('305','Gap between parts')]):
 left=34+j*195
 tx(left+78,287,title,11.5,True,nav,'mid')
 for tick in [0,.5,1,1.5]:
  y=147+tick*82;line(left,y,left+156,y)
  if j==0:tx(left-5,y-4,str(tick),10,False,mid,'right')
 for k,v in enumerate([-400,-200,0]):tx(left+k*78,132,str(v),10,False,mid,'mid')
 for r,(cond,color) in enumerate([('normal',green),('faulty',red)]):
  a=X[p.class_value.str.startswith(cl)&p.scenario_condition.eq(cond)]
  vals=np.median(a[:,274:338],axis=0)
  c.setDash([5,2] if r else [])
  poly([(left+156*i/63,147+82*v) for i,v in enumerate(vals)],color,2)
  c.setDash([])
  q=np.quantile(a[:,10],[.25,.5,.75]);data.append([cl,cond,len(a),np.median(a[:,2]),*q,np.median(a[:,12])])
  tx(left+78,75-r*18,('%s    %.1f°   (n = %d)'%(['Nominal','Deviation'][r],q[1],len(a))),10.5,True,color,'mid')
tx(300,114,'Rotation relative to peak torque (degrees)',11,False,mid,'mid')
tx(10,91,'B   Median fitted contact angle from the start of pre-tightening',13,True)
tx(10,26,'Torque in N m. Each curve is a pointwise median across station-accepted runs.',11,False,mid)
c.save()
pd.DataFrame(data,columns='class condition n peak_Nm q25_deg contact_deg q75_deg slope_Nm_deg'.split()).to_csv(D/'seating.csv',index=False)
def chart(ybase,height):
 x=lambda u:52+u*10.35
 y=lambda v:ybase+height*(v+4)/16
 for v in [-4,0,4,8,12]:
  line(x(0),y(v),x(50),y(v),mid if v==0 else light,1)
  tx(42,y(v)-4,str(v),11,False,mid,'right')
 for k in range(0,51,10):tx(x(k),ybase-16,str(k),11,False,mid,'mid')
 u=C.percent.to_numpy();v=C.gap_basic.to_numpy();r=C.band_radius_basic.iloc[0]
 poly(list(zip(x(u),y(v+r)))+list(zip(x(u[::-1]),y(v[::-1]-r))),'#D3EDE7',fill=True)
 line(x(0),y(0),x(50),y(0),mid)
 poly(list(zip(x(u),y(v))),green,2.5)
 for k in [10,30]:
  a=x(k);b=y(v[k-1]);c.setFillColor(HexColor(red));c.circle(a,b,3.8,stroke=0,fill=1)
  tx(a,b+height*.19,'%+.2f pp'%v[k-1],12,True,red,'mid')
 tx(306,ybase-35,'Share of accepted runs sent for inspection (%)',12,False,nav,'mid')
start('Figures/Capacity.pdf',385)
tx(10,363,'A   Recall gain from physical descriptors (percentage points)',15,True)
chart(183,157)
tx(10,120,'B   Change in detected deviations at 30% inspection capacity',14,True)
a=pd.read_csv(D/'family_yield.csv').query('budget_pct==30')
for i,(_,r) in enumerate(a.iterrows()):
 x=56+i*97;v=int(r.physical-r.basic);col=red if v<0 else green
 box(x-17,48+min(0,v)*.62,34,abs(v)*.62,col);tx(x,53+max(0,v)*.62,'%+d'%v,11,True,col,'mid')
 tx(x,18,['Control','Screw','Surface','Component','Environment','Settings'][i],10.5,True,nav,'mid')
line(10,48,588,48,mid)
c.save()
start('Submission/Graphical_Abstract.pdf',321)
tx(14,296,'When do seating measurements improve screwdriving inspection?',17,True)
line(14,281,586,281,nav,1.5)
screw(66,192,2)
tx(130,241,'4,307 accepted runs',15,True)
tx(130,218,'1,978 process deviations',12)
tx(130,198,'2,329 nominal runs',12)
tx(339,241,'18 descriptors versus 4',15,True)
tx(339,218,'10% budget     414 vs 420 detected',12,True,red)
tx(339,198,'30% budget  1,146 vs 1,043 detected',12,True,green)
tx(16,165,'Recall difference (percentage points) with a 95% simultaneous bootstrap band',12,True)
chart(44,105)
c.save()
