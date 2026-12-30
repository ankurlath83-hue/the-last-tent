import bpy,numpy as np,math
from mathutils import Vector as V,Matrix as M,Quaternion as Q
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world=M()
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.name='Spider';me.data.materials[0].name='S_spider'
P=np.array([v.co for v in me.data.vertices])
def dep(y,z,near=None,r=.016):  # depth of a limb seen from the front
    s=np.sort(P[(abs(P[:,1]-y)<r)&(abs(P[:,2]-z)<r)][:,0])
    if not len(s):return near or 0
    g=np.split(s,np.where(np.diff(s)>.03)[0]+1);c=[(a[0]+a[-1])/2 for a in g if len(a)>4] or [s.mean()]
    return min(c,key=lambda x:abs(x-(near if near is not None else 0)))
j=lambda y,z,n=None:(float(dep(y,z,n)),y,z)
J={'Root':(None,(0,0,0),(0,0,.1)),'Hips':('Root',(-.02,0,.22),(-.03,0,.32)),'Waist':('Hips',(-.03,0,.32),(-.045,0,.42)),'Chest':('Waist',(-.045,0,.42),(-.01,0,.60)),'Neck':('Chest',(-.01,0,.60),(.075,0,.725)),'Head':('Neck',(.075,-.01,.725),(.09,-.01,.95)),'Jaw':('Head',(.10,-.05,.745),(.205,-.06,.64))}
def arm(n,sh,el,wr,ha):
    J['UpA_'+n]=('Chest',sh,el);J['LoA_'+n]=('UpA_'+n,el,wr);J['Hnd_'+n]=('LoA_'+n,wr,ha)
arm('A',(-.03,-.10,.56),j(-.226,.494,0),j(-.283,.64,.03),j(-.36,.672,.06));arm('B',(-.05,.105,.565),j(.20,.494,-.08),j(.267,.64,-.06),j(.275,.695,-.04))
arm('C',(-.02,.118,.535),j(.195,.447,0),j(.293,.416,.04),j(.355,.39,.08));arm('D',(-.02,.115,.475),j(.171,.386,.03),j(.075,.355,.12),(.15,.04,.33));arm('E',(-.02,-.105,.48),j(-.171,.396,.03),j(-.08,.378,.10),(.14,-.05,.34))
LEG={'FL':((.085,.092,.145),(.118,.214,.320),(.183,.293,.156),(.183,.293,.004)),'FR':((.085,-.092,.145),(.118,-.228,.304),(.183,-.312,.152),(.183,-.306,.004)),'RL':((-.104,.11,.15),(-.128,.226,.31),(-.228,.305,.135),(-.235,.293,.004)),'RR':((-.104,-.11,.15),(-.118,-.24,.304),(-.166,-.343,.139),(-.176,-.336,.004))}
for k,(a,b,c,d) in LEG.items():J['L1_'+k]=('Hips',a,b);J['L2_'+k]=('L1_'+k,b,c);J['L3_'+k]=('L2_'+k,c,d)
for k,v in J.items():print(k,[tuple(round(x,3) for x in p) for p in v[1:]]) if 'A_' in k else 0
u,inv=np.unique(np.round(P,5),axis=0,return_inverse=True);inv=inv.reshape(-1);n=len(u);E=inv[np.array([e.vertices for e in me.data.edges])];E=E[E[:,0]!=E[:,1]];L=np.linalg.norm(u[E[:,0]]-u[E[:,1]],axis=1)+1e-6
G=coo_matrix((np.r_[L,L],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();G.data=np.minimum(G.data,.05)
def seg(p,a,b):
    a,b=np.array(a),np.array(b);t=np.clip(((p-a)@(b-a))/((b-a)@(b-a)),0,1);return np.linalg.norm(p-(a+t[:,None]*(b-a)),axis=1),t
limbs={**{k:['UpA_'+k,'LoA_'+k,'Hnd_'+k] for k in 'ABCDE'},**{k:['L1_'+k,'L2_'+k,'L3_'+k] for k in LEG},'T':['Hips','Waist','Chest'],'H':['Neck','Head']};D=[]
for k,bs in limbs.items():
    s=np.zeros(n,bool)
    if k=='T':s=(np.abs(u[:,1])<.06)&(u[:,2]>.2)&(u[:,2]<.62)&(u[:,0]<.085)|(np.abs(u[:,1])<.085)&(u[:,2]>.25)&(u[:,2]<.335)&(u[:,0]>.09)|(np.abs(u[:,1])<.13)&(u[:,2]>.52)&(u[:,2]<.60)&(u[:,0]>.03)&(u[:,0]<.09)|(np.abs(u[:,1])<.05)&(u[:,2]>.13)&(u[:,2]<.25)&(np.abs(u[:,0])<.06)
    elif k=='H':s=(u[:,2]>.74)&(u[:,0]>-.05)|(u[:,2]>.64)&(u[:,0]>.13)
    else:
        for i,b in enumerate(bs):
            d,t=seg(u,*J[b][1:]);s|=(d<(.032 if k in LEG else .026 if i<2 else .035))&(t>=(.45 if i==0 and k not in LEG else .12 if i==0 else 0))
        if k in 'DE':s&=u[:,2]>.345
    print(k,s.sum(),end=' ');D.append(dijkstra(G,indices=np.where(s)[0],min_only=True))
D=np.array(D);bad=~np.isfinite(D.min(0));lab=D.argmin(0);print('\nloose points',bad.sum())
if bad.any():lab[bad]=lab[~bad][cKDTree(u[~bad]).query(u[bad])[1]]
BALL=np.array((float(np.median(P[(abs(P[:,1]+.067)<.012)&(abs(P[:,2]-.696)<.012)&(P[:,0]>.12)][:,0])),-.067,.696));print('ball',BALL);names=[b for b in J if b!='Root'];ix={b:i for i,b in enumerate(names)};w=np.zeros((n,len(names)));sm=lambda x:x*x*(3-2*x);cl=lambda x:np.clip(x,0,1)
for li,(k,bs) in enumerate(limbs.items()):
    I=np.where(lab==li)[0];p=u[I];z=p[:,2]
    if k=='T':
        a=sm(cl((z-.29)/.06));b=sm(cl((z-.39)/.07));bx=p[:,0]>.085;a=np.where(bx&(z<.36),0,a);w[I,ix['Hips']]=1-a;w[I,ix['Waist']]=a*(1-b);w[I,ix['Chest']]=a*b
    elif k=='H':
        s_=((p-np.array((-.01,0,.60)))@np.array((.085,0,.125)))/(.085**2+.125**2);a=np.where((p[:,0]>.10)|(z>.75),1,sm(cl((s_-.72)/.35)));w[I,ix['Neck']]=1-a
        q_=sm(cl((.702-z)/.02))*sm(cl((p[:,0]-.10)/.03))*cl((np.linalg.norm(p-BALL,axis=1)-.034)/.01);w[I,ix['Head']]=a*(1-q_);w[I,ix['Jaw']]=a*q_
    else:
        ds=np.array([seg(p,*J[b][1:])[0] for b in bs]);q=1/np.maximum(ds,.006)**5;q/=q.sum(0)
        for b,r in zip(bs,q):w[I,ix[b]]=r
A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
for _ in range(12):w=.4*w+.6*(A@w)
bm=np.linalg.norm(u-BALL,axis=1)<.036;w[bm]=0;w[bm,ix['Head']]=1;w[w<.02]=0;o=np.sort(w,1)[:,-4][:,None];w[w<o]=0;w/=np.maximum(w.sum(1,keepdims=True),1e-9)
# worms packed inside the open skull
import random;random.seed(3);nv=len(me.data.vertices);bpy.ops.mesh.primitive_uv_sphere_add(segments=28,ring_count=18,radius=1,location=(0,0,0));br=bpy.context.object
for v in br.data.vertices:c=v.co;k=1+.10*math.sin(c.x*9+c.y*7)*math.sin(c.z*8+c.y*5);v.co=V((-.005+c.x*.062*k,-.0+c.y*.088*k,.842+c.z*.060*k))
br.data.materials.append(bpy.data.materials.new('S_worm'))
for f in br.data.polygons:f.use_smooth=True
me.select_set(True);bpy.context.view_layer.objects.active=me;bpy.ops.object.join()
ad=bpy.data.armatures.new('Rig');ar=bpy.data.objects.new('Rig',ad);bpy.context.scene.collection.objects.link(ar);bpy.context.view_layer.objects.active=ar;bpy.ops.object.mode_set(mode='EDIT')
for k,(p,h,t) in J.items():
    e=ad.edit_bones.new(k);e.head=h;e.tail=t;e.roll=0
    if p:e.parent=ad.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT');full=w[inv]
for k in names:
    g=me.vertex_groups.new(name=k);c=full[:,ix[k]]
    for i in np.where(c>0)[0]:g.add([int(i)],float(c[i]),'REPLACE')
me.vertex_groups['Head'].add(list(range(nv,len(me.data.vertices))),1.,'REPLACE');me.parent=ar;mo=me.modifiers.new('Rig','ARMATURE');mo.object=ar
# ================= movements =================
FPS=30;ax=lambda a,d:Q(a,math.radians(d));R=lambda p=0,y=0,r=0:ax((0,0,1),y)@ax((0,1,0),p)@ax((1,0,0),r)
rest={b.name:b.matrix_local.to_quaternion() for b in ad.bones};hd={k:V(v[1]) for k,v in J.items()};last={}
for b in ar.pose.bones:b.rotation_mode='QUATERNION'
def fr(d,nn):
    d=d.normalized();nn=(nn-d*nn.dot(d)).normalized();return M((d,nn,d.cross(nn))).transposed()
def turn(d0,n0,d1,n1):return (fr(d1,n1)@fr(d0,n0).transposed()).to_quaternion()
def pose(f,q,drop=(0,0,0),tips=None,root=None,lift=0):
    w_={'Root':Q()}
    for k,(p,_,_) in J.items():
        if p:w_[k]=w_[p]@q.get(k,Q())
    for k,(a,b,c,d) in LEG.items():
        a,b,c,d=map(V,(a,b,c,d));h0=hd['Hips'];o_=a-h0;o_.rotate(w_['Hips']);a1=o_+h0+V(drop);tx,ty,tz=(tips or {}).get(k,(0,0,0));t=d+V((tx,ty,tz));c1=t+(c-d)
        l1,l2=(b-a).length,(c-b).length;v=c1-a1;l=min(max(v.length,abs(l1-l2)+.01),(l1+l2)*.997);dr=v.normalized();c1=a1+dr*l;up=V((0,0,1));up=(up-dr*up.dot(dr)).normalized();ca=(l1*l1+l*l-l2*l2)/(2*l1*l);sa=math.sqrt(max(0,1-ca*ca));b1=a1+dr*(l1*ca)+up*(l1*sa)
        nr=(b-a).cross(c-b);n1=(b1-a1).cross(c1-b1)
        w_['L1_'+k]=turn(b-a,nr,b1-a1,n1);w_['L2_'+k]=turn(c-b,nr,c1-b1,n1);w_['L3_'+k]=turn(d-c,V((0,1,0)),t-c1,V((0,1,0)))
    for b in ar.pose.bones:
        k=b.name;p=J[k][0];rq=rest[k];loc=(w_[p].inverted()@w_[k]) if p else (root or Q());x=rq.inverted()@loc@rq
        if k in last and last[k].dot(x)<0:x.negate()
        last[k]=x.copy();b.rotation_quaternion=x;b.keyframe_insert('rotation_quaternion',frame=f)
        if k=='Hips':b.location=rq.inverted()@V(drop);b.keyframe_insert('location',frame=f)
        if k=='Root':b.location=rq.inverted()@V((0,0,lift));b.keyframe_insert('location',frame=f)
def clip(name,T,fn):
    last.clear();act=bpy.data.actions.new(name);ar.animation_data_create();ar.animation_data.action=act;N=round(T*FPS)
    for i in range(N+1):fn(i/N,i/FPS,i+1)
    act.use_fake_user=True;tr=ar.animation_data.nla_tracks.new();tr.name=name;tr.strips.new(name,1,act);tr.mute=True;ar.animation_data.action=None;print('clip',name,N)
s1=lambda t,k=1,p=0:math.sin(2*math.pi*(t*k+p));ss=lambda x:0 if x<0 else 1 if x>1 else x*x*(3-2*x);mix=lambda a,b,k:a+(b-a)*k
def key(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b:return x+(y-x)*ss((t-a)/(b-a))
    return ks[-1][1]
def arms(u,c=0,k=1):
    return {'UpA_A':R(-10*c,0,6*c),'LoA_A':R(5*s1(u,k)-10*c),'Hnd_A':R(14*s1(u,2*k,.2)),'UpA_B':R(-14*c,0,-6*c),'LoA_B':R(4*s1(u,k,.4)-14*c),'Hnd_B':R(8*s1(u,k,.7)),'UpA_C':R(-26*c+4*s1(u,k,.3)),'LoA_C':R(-20*c+6*s1(u,k,.5)),'Hnd_C':R(12*s1(u,2*k,.1)),'UpA_D':R(1.5*s1(u,2*k)),'Hnd_D':R(5*s1(u,3*k)),'UpA_E':R(1.5*s1(u,2*k,.5)),'Hnd_E':R(5*s1(u,3*k,.5))}
def idle(u,t,f):
    b=s1(u,2);q=arms(u);q.update({'Hips':R(2*b),'Waist':R(3),'Chest':R(2+2*b,4*s1(u)),'Neck':R(3*b,8*s1(u,1,.1)),'Head':R(-4,6*s1(u,1,.2),14*s1(u,1,.3)+9*math.exp(-((u-.4)/.012)**2)),'Jaw':R(8+7*b)});pose(f,q,(0,.012*s1(u),-.012+.008*b))
HB={'Waist':34,'Chest':52,'Neck':-6,'Head':-46}  # folded up against the ceiling
LIFT=1.38;FL=lambda k:R(180*k)
def hangq(u,a=1,b=0):
    q=arms(u,.5*a);q.update({k:R(v*a+(2*b if k!='Head' else 0)) for k,v in HB.items()});q['Hips']=R(14*a);q['Head']=R(HB['Head']*a,10*s1(u)*a,12*s1(u,1,.3)*a);q['Jaw']=R(12+8*b);q['UpA_C']=R(-50*a,0,0);q['UpA_A']=R(-40*a);q['UpA_B']=R(-40*a);return q
SPL={'FL':(.02,.07,0),'FR':(.02,-.07,0),'RL':(-.03,.07,0),'RR':(-.03,-.07,0)};spl=lambda k,g=0:{n:(v[0]*k,v[1]*k,g) for n,v in SPL.items()}
def hang(u,t,f):b=s1(u,2);pose(f,hangq(u,1,b),(0,0,-.075+.008*b),spl(1),FL(1),LIFT)
def drop(u,t,f):
    k=ss((t-.12)/.34);fall=max(0,min(1,(t-.08)/.40));h=LIFT*(1-fall**2);la=t-.48;sq=(-.115*math.exp(-la*7)*math.cos(la*13) if la>0 else 0);a=1-k;ro=ss((t-.62)/.25)*(1-ss((t-1.0)/.3))
    q=hangq(u,a);c=1-a;q.update({'Chest':R(HB['Chest']*a+16*c*math.exp(-max(0,la)*5)-10*ro),'Neck':R(HB['Neck']*a-10*ro),'Head':R(HB['Head']*a-12*ro,12*math.sin(t*38)*ro*.4,10*ro),'Jaw':R(12+34*ro),'UpA_C':R(-50*a-38*ro),'UpA_A':R(-40*a-18*ro,0,14*ro),'UpA_B':R(-40*a-18*ro,0,-14*ro)})
    air=math.sin(math.pi*min(1,max(0,(t-.08)/.40)));pose(f,q,(0,0,mix(-.075,sq,c)),{n:(v[0]*(1+air),v[1]*(1+air*1.2)*max(a,air*.6),.10*air) for n,v in SPL.items()},FL(a),h)
def climb(u,t,f):
    k=ss((t-.15)/.8);q=hangq(u,k);pose(f,q,(0,0,mix(-.03,-.075,k)),{n:(v[0]*k,v[1]*k,(.05*math.sin(math.pi*u))) for n,v in SPL.items()},FL(ss((t-.35)/.7)),LIFT*ss((t-.1)/1.0)**1.2)
def crawl(u,t,f):
    st=.80*.5;T={}
    for n,ph in (('FL',0),('RR',.04),('FR',.5),('RL',.54)):
        k=(u+ph)%1
        if k<.5:x=st*(.5-k/.5);z=0
        else:g=(k-.5)/.5;x=st*(-.5+ss(g));z=.10*math.sin(math.pi*g)
        T[n]=(x*.8,(.03 if n[1]=='L' else -.03),z)
    q=arms(u,.9);q.update({'Hips':R(7+3*s1(u,2),5*s1(u),4*s1(u,1,.25)),'Waist':R(10),'Chest':R(16+4*s1(u,2,.2),-7*s1(u),-4*s1(u,1,.25)),'Neck':R(8+4*s1(u,2,.3),5*s1(u)),'Head':R(-34-5*s1(u,2,.3),0,10*s1(u,1,.4)),'Jaw':R(16+9*s1(u,2))});pose(f,q,(.02,.014*s1(u,1,.25),-.04+.018*s1(u,2,.1)),T)
def attack(u,t,f):
    r=key(t,((0,0),(.26,1),(.48,-.2),(.7,0),(1.8,0)));l=key(t,((0,0),(.26,0),(.48,1),(1.8,1)));sh=l*(math.sin(t*49)*2.2+math.sin(t*33)*2);q={'Hips':R(-20*r+2*l),'Waist':R(-8*r+3*l),'Chest':R(-10*r+4*l+sh*.4),'Neck':R(-14*r+7*l+sh*.5),'Head':R(-6*r-20*l+sh,sh,8*l+sh),'Jaw':R(14+26*r+26*l+6*math.sin(t*24)*l),'UpA_A':R(-34*r-44*l,0,26*r),'LoA_A':R(-20*l),'Hnd_A':R(20*l+sh*2),'UpA_B':R(-34*r-40*l,0,-26*r),'LoA_B':R(-16*l),'UpA_C':R(-50*r-74*l,0,-20*r),'LoA_C':R(-30*l),'Hnd_C':R(sh*3)}
    g=key(t,((0,0),(.24,1),(.5,.45),(1.8,.5)));wv=.02*math.sin(t*15);pose(f,q,(-.03*r+.03*l,0,.03*r-.02*l),{'FL':(.10*g,.02,.22*g+wv*g),'FR':(.10*g,-.02,.24*g-wv*g)})
for a in (('Hang',4,hang),('Drop',1.4,drop),('Climb',1.3,climb),('Idle',4,idle),('Crawl',.56,crawl),('Attack',1.8,attack)):clip(*a)
bpy.ops.wm.save_as_mainfile(filepath='rig.blend');bpy.ops.export_scene.gltf(filepath='/home/claude/tent/src/clown_spider.glb',export_format='GLB',export_animations=True,export_animation_mode='NLA_TRACKS',export_image_format='AUTO')
