src=open('level.py').read();a=src.index('# ================= building');b=src.index('# ================= props');c=src.index('# ================= placement')
g={};exec(src[:a],g);B,M,V,math,random=g['B'],g['M'],g['V'],g['math'],g['random'];random.seed(5)
w=B();N=11;ra=[2.0+random.uniform(-.4,.5) for _ in range(N)];pt=lambda i,k:(ra[i%N]*k*math.cos(i*6.283/N),ra[i%N]*k*math.sin(i*6.283/N),-.02-.10*math.sin(3.14*k)+.05*k)
for i in range(N):w.tube([pt(i,k/8) for k in range(9)],.007,'sinew',5)
for r in range(1,9):
    for i in range(N):
        if random.random()<.14:continue
        p,q=V(pt(i,r/8.6)),V(pt(i+1,r/8.6));w.tube([p.lerp(q,t)+V((0,0,-.05*math.sin(3.14*t)*r/5)) for t in(0,.25,.5,.75,1)],.004,'sinew',4)
for k in range(16):
    a_=random.uniform(0,6.28);r=random.uniform(.5,2);L=random.uniform(.3,1.0);x,y=r*math.cos(a_),r*math.sin(a_);w.tube([(x+.02*math.sin(t*9),y,-.05-L*t) for t in(0,.25,.5,.75,1)],lambda t:.006*(1-t)+.002,'sinew',4)
w.save('web')
w=B();w.box((0,0,.88),(.75,2.2,.08),'plank',.012,rot=True);[w.box((x,y,.42),(.09,.09,.84),'wood',.01,rot=True) for x in(-.28,.28) for y in(-.98,.98)];w.box((0,0,.22),(.62,1.95,.04),'plank',.008)
w.box((.22,.62,.98),(.24,.16,.12),'metal',.02);w.box((.38,.62,1.02),(.05,.20,.16),'metal',.012);w.cyl((.50,.62,.99),.014,.22,'metal',10,ax='x');w.cyl((.60,.62,.99),.008,.20,'metal',8)
for i in range(3):w.cyl((-.05+.1*i,-.75+.28*i,.95),.05+.012*i,.05+.03*i,('red','brass','gen')[i],16)
w.sph((-.12,.12,1.04),.13,'cream',(.8,.9,1.15));w.sph((.0,.12,1.03),.032,'red',seg=14);[w.sph((-.03,.12+s*.055,1.075),.026,'dark',seg=12) for s in(-1,1)]  # a clown puppet's head, half made
for k in range(26):
    a_=k*6.283/26;w.box((0,0,0),(.03,.022,.004),'metal',0,M.Translation((-.12+.17*math.cos(a_),-.35+.17*math.sin(a_),.925))@M.Rotation(a_+.5,4,'Z'))
w.cyl((-.12,-.35,.925),.17,.004,'metal',40);w.box((-.33,0,1.55),(.04,2.1,.5),'plank',.008,rot=True)
for k,y in enumerate((-.8,-.5,-.2,.15,.5,.8)):w.box((-.29,y,1.52-.04*(k%3)),(.02,.03,.30),'metal',.004);w.box((-.29,y,1.70),(.035,.05,.12),'wood',.01)
w.save('bench')
import json;S='/home/claude/tent/src/';I=json.load(open(S+'level.json'));I['place']=[p for p in I['place'] if p['m'] not in('web','bench')];I['place']+=[dict(m='web',x=-17.6,y=-9.6,z=3.24,yaw=0,s=1),dict(m='bench',x=-21.55,y=-9.2,z=0,yaw=0,s=1)];I['spider']=[-17.6,-9.6]
json.dump(I,open(S+'level.json','w'))
