import bpy,json,math,numpy as np,time
from mathutils import Vector as V
S='/home/claude/tent/src/';bpy.ops.wm.open_mainfile(filepath='/home/claude/tent/parts.blend');L=json.load(open(S+'level.json'));sc=bpy.context.scene
src={o.name:o for o in bpy.data.objects if o.type=='MESH'}
for n in('web','bench','stake','thread'):
    pre=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=S+n+'.glb');new=[o for o in bpy.data.objects if o not in pre and o.type=='MESH'];o=new[0];o.data.transform(o.matrix_world);o.parent=None;o.matrix_world.identity();o.name=n;src[n]=o
    for q in list(bpy.data.objects):
        if q not in pre and q is not o:bpy.data.objects.remove(q)
print({n:[m.name for m in src[n].data.materials] for n in('web','bench','stake','thread')})
out=[];thr=[];nav=[]
def put(m,x,y,z,yaw,s=1,sx=None):
    o=src[m].copy();o.data=src[m].data.copy();sc.collection.objects.link(o)
    from mathutils import Matrix as M
    k=M.Translation((x,y,z))@M.Rotation(math.radians(yaw),4,'Z')@M.Diagonal((sx or s,s,s,1));o.data.transform(k);o.matrix_world.identity();return o
for p in L['place']:
    o=put(p['m'],p['x'],p['y'],p['z'],p['yaw'],p['s']);out.append(o)
    if p['m'] not in('roofs','web','bunting','bulbs','cocoon','floors','poster_1','poster_2','poster_3'):nav.append(o)
for x,y,c in L['lamps']:
    o=put('lamp',x,y,3.35,0);
    for i,m in enumerate(o.data.materials):
        if m.name.startswith('S_bulbg'):n='S_glow_'+c;o.data.materials[i]=bpy.data.materials.get(n) or bpy.data.materials.new(n)
    out.append(o)
for x0,y0,x1,y1 in L['threads']:thr.append(put('thread',x0,y0,.03,math.degrees(math.atan2(y1-y0,x1-x0)),1,math.hypot(x1-x0,y1-y0)))
for o in src.values():
    if o.name not in('gateleaf','fuse'):o.hide_render=True
# ---- walking map: what stands between shin and head height
G=.1;X0,Y0=-22.6,-13.6;NX,NY=452,346;grid=np.zeros((NY,NX),bool)
for o in nav:
    me=o.data;me.calc_loop_triangles();P=np.array([v.co for v in me.vertices]);T=np.array([t.vertices for t in me.loop_triangles]);a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]
    lo=np.minimum(np.minimum(a,b),c)[:,2];hi=np.maximum(np.maximum(a,b),c)[:,2];k=(hi>.2)&(lo<1.65);a,b,c=a[k],b[k],c[k]
    n=np.ceil(np.maximum(np.linalg.norm(b-a,axis=1),np.linalg.norm(c-a,axis=1))/.05).astype(int)+1
    for N in np.unique(n):
        q=n==N;uu,vv=np.meshgrid(np.linspace(0,1,N+1),np.linspace(0,1,N+1));f=uu+vv<=1.0001;uu,vv=uu[f],vv[f]
        for s in range(0,q.sum(),4000):
            A,Bb,Cc=a[q][s:s+4000],b[q][s:s+4000],c[q][s:s+4000];p=(A[:,None]+(Bb-A)[:,None]*uu[None,:,None]+(Cc-A)[:,None]*vv[None,:,None]).reshape(-1,3);p=p[(p[:,2]>.2)&(p[:,2]<1.65)]
            ix=((p[:,0]-X0)/G).astype(int);iy=((p[:,1]-Y0)/G).astype(int);g=(ix>=0)&(ix<NX)&(iy>=0)&(iy<NY);grid[iy[g],ix[g]]=True
from PIL import Image
Image.fromarray((grid[::-1]*255).astype('uint8')).save('nav.png');np.save('nav.npy',grid);print('blocked',grid.mean())
# ---- join and bake
def join(l,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.hide_render=False;o.hide_viewport=False;o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=l[0];bpy.ops.object.join();l[0].name=name;return l[0]
T=join(thr,'threads');W=join(out,'world');me=W.data;print('tris',sum(len(p.vertices)-2 for p in me.polygons),[m.name for m in me.materials]);me.uv_layers[0].name='UVMap'
while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[1])
lm=me.uv_layers.new(name='LM');me.uv_layers.active=lm;bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W;t=time.time()
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0008,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');print('uv',time.time()-t)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/tent/web/world.blend')
