import bpy,json,math,numpy as np,time
from scipy import ndimage as nd
bpy.ops.wm.open_mainfile(filepath='parts.blend');L=json.load(open('L.json'));G=.1;X0,Y0=-23.,-18.;NX,NY=460,370
def raster(names,z0,z1):
    grid=np.zeros((NY,NX),bool)
    for nm in names:
        me=bpy.data.objects[nm].data;me.calc_loop_triangles();P=np.array([v.co for v in me.vertices]);T=np.array([t.vertices for t in me.loop_triangles]);a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]
        lo=np.minimum(np.minimum(a,b),c)[:,2];hi=np.maximum(np.maximum(a,b),c)[:,2];k=(hi>z0)&(lo<z1);a,b,c=a[k],b[k],c[k]
        n=np.ceil(np.maximum(np.linalg.norm(b-a,axis=1),np.linalg.norm(c-a,axis=1))/.05).astype(int)+1
        for N in np.unique(n):
            q=n==N;uu,vv=np.meshgrid(np.linspace(0,1,N+1),np.linspace(0,1,N+1));f=uu+vv<=1.0001;uu,vv=uu[f],vv[f];st=max(1,400000//len(uu))
            for s in range(0,q.sum(),st):
                A,Bb,Cc=a[q][s:s+st],b[q][s:s+st],c[q][s:s+st];p=(A[:,None]+(Bb-A)[:,None]*uu[None,:,None]+(Cc-A)[:,None]*vv[None,:,None]).reshape(-1,3);p=p[(p[:,2]>z0)&(p[:,2]<z1)]
                ix=((p[:,0]-X0)/G).astype(int);iy=((p[:,1]-Y0)/G).astype(int);g=(ix>=0)&(ix<NX)&(iy>=0)&(iy<NY);grid[iy[g],ix[g]]=True
    return grid
g=raster(['solid','xnav'],.2,1.65);t=raster(['solid'],1.35,1.6)
lab,_=nd.label(~g);k=lab[int((L['start'][1]-Y0)/G),int((L['start'][0]-X0)/G)];ok=lambda x,y:bool(lab[int((y-Y0)/G),int((x-X0)/G)]==k)
near=lambda x,y:any(ok(x+a,y+b) for a in(-1.2,-.8,-.4,0,.4,.8,1.2) for b in(-1.2,-.8,-.4,0,.4,.8,1.2))
print('area',(lab==k).sum()*.01,'notes',[(n[3],near(n[0],n[1])) for n in L['notes'] if not near(n[0],n[1])],'bad nodes',[n for n in L['nodes'] if not ok(*n)],'parts',[(p[3],near(*p[:2])) for p in L['parts']],'balls',[b for b in L['balls'] if not ok(*b)],'bat',[b for b in L['bat'] if not ok(*b)],'win',[near(*b) for b in L['win']],'ex',ok(*L['exit']),'sci',near(*L['sci'][:2]),'mar',[ok(*p) for m in L['mar'] for p in m],'tab',near(*L['tab']))
print('hides',[ok(h[0]+.95*math.cos(math.radians(h[2])),h[1]+.95*math.sin(math.radians(h[2]))) for h in L['hides']])
g=lab!=k;d=nd.distance_transform_edt(~g)*.1-nd.distance_transform_edt(g)*.1
import os;A='../a/asy/';os.makedirs(A,exist_ok=True);open(A+'walk.bin','wb').write(np.clip(d/.02+50,0,255).astype('uint8').tobytes());open(A+'sight.bin','wb').write(np.packbits(t.ravel()).tobytes())
L['grid']=[NX,NY,X0,Y0];json.dump(L,open(A+'level.json','w'))
from PIL import Image
im=np.stack([g*255,t*255,g*0+40],-1).astype('uint8');Image.fromarray(im[::-1]).save('nav.png')
S,D=bpy.data.objects['solid'],bpy.data.objects['deco'];bpy.ops.object.select_all(action='DESELECT');S.select_set(True);D.select_set(True);bpy.context.view_layer.objects.active=S;bpy.ops.object.join();W=S;W.name='world';me=W.data
while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[1])
print('tris',len(me.polygons));lm=me.uv_layers.new(name='LM');me.uv_layers.active=lm;t0=time.time();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0008,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');print('uv',time.time()-t0);bpy.ops.wm.save_as_mainfile(filepath='world.blend')
