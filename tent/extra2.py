src=open('level.py').read();a=src.index('# ================= building');g={};exec(src[:a],g);B,M,V,math,random=g['B'],g['M'],g['V'],g['math'],g['random'];random.seed(9);import json
w=B()  # one metre of thread: strands at shin, waist and chest height, with drops of slime
for z,r in((.34,.0045),(.80,.0055),(1.22,.0045)):
    for k in range(2):
        ph=random.uniform(0,6);w.tube([(t/24,.010*math.sin(t*.9+ph)*(1 if 0<t<24 else 0),z-.07*math.sin(math.pi*t/24)+.008*math.sin(t*1.7+ph)) for t in range(25)],r,'thread',5)
for k in range(9):x=random.uniform(.1,.9);z=random.choice((.34,.8,1.22))-.07*math.sin(math.pi*x);w.tube([(x,0,z),(x,.002,z-random.uniform(.04,.15))],lambda t:.003*(1-t)+.0008,'thread',4)
w.save('thread')
w=B();w.cyl((0,0,.68),.035,1.36,'wood',10,.026);w.cyl((0,0,1.38),.045,.05,'brass',12);w.sph((0,0,1.44),.05,'red',seg=14)
for z in(.34,.8,1.22):w.cyl((0,0,z),.042,.05,'sinew',10)
w.save('stake')
S='/home/claude/tent/src/';I=json.load(open(S+'level.json'))
TH=[(-6.3,-2.3,-3.4,-.4),(-6.3,2.1,-2.2,1.6),(-3.2,-6.0,-1.6,-3.5),(-.1,-.05,-1.75,-1.15),(0,.1,1.0,4.6),(2.75,1.4,6.2,1.7),(1.9,-6.1,2.9,-2.6),(2.9,-2.6,6.3,-1.3),(-2.2,1.6,-1.7,6.1),(.1,.05,2.45,1.35)]
I['threads']=TH;ST=[(-3.4,-.4),(-2.2,1.6),(-1.6,-3.5),(-1.75,-1.15),(1.0,4.6),(2.9,-2.6)]
I['place']=[p for p in I['place'] if p['m'] not in('stake',)]+[dict(m='stake',x=x,y=y,z=.03,yaw=0,s=1) for x,y in ST]
for p in I['place']:
    if p['m']=='ball' and p['x']<0:p['x'],p['y']=-4.6,4.1
I['pup']=[.55,-2.6];json.dump(I,open(S+'level.json','w'))
import matplotlib;matplotlib.use('Agg')
