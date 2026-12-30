import bpy,json,math,numpy as np,time
from scipy import ndimage as nd
bpy.ops.wm.open_mainfile(filepath='parts.blend');L=json.load(open('L.json'));G=.1;X0,Y0=-23.,-17.;NX,NY=460,370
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
print('area',(lab==k).sum()*.01,'jars',[any(ok(j[0]+a,j[1]+b) for a in(-1,-.7,0,.7,1) for b in(-1,-.7,0,.7,1)) for j in L['jars']],'nodes',[n for n in L['nodes'] if not ok(*n)],'call',ok(*L['call']),'mach',ok(*L['mach']),'lift',ok(0,17))
print('hides',[ok(h[0]+.95*math.cos(math.radians(h[2])),h[1]+.95*math.sin(math.radians(h[2]))) for h in L['hides']],'bottles',[b for b in L['bottles'] if b[2]==0 and not ok(b[0],b[1])])
g=lab!=k;d=nd.distance_transform_edt(~g)*.1-nd.distance_transform_edt(g)*.1
cg=raster(['solid','xnav'],1.92,2.15);cl,_=nd.label(~cg);cg=cl!=cl[int((-8-Y0)/G),int((-7-X0)/G)];cd=nd.distance_transform_edt(~cg)*.1-nd.distance_transform_edt(cg)*.1
print('ceiling nodes cut',[n for n in L['nodes'] if cd[int((n[1]-Y0)/G),int((n[0]-X0)/G)]<.36],'floor tight',[n for n in L['nodes'] if d[int((n[1]-Y0)/G),int((n[0]-X0)/G)]<.36])
import os;A='../a/lab/';os.makedirs(A,exist_ok=True);open(A+'walk.bin','wb').write(np.clip(d/.02+50,0,255).astype('uint8').tobytes());open(A+'sight.bin','wb').write(np.packbits(t.ravel()).tobytes());open(A+'ceil.bin','wb').write(np.clip(cd/.02+50,0,255).astype('uint8').tobytes())
L['grid']=[NX,NY,X0,Y0];json.dump(L,open(A+'level.json','w'))
from PIL import Image
im=np.stack([g*255,t*255,g*0+40],-1).astype('uint8');Image.fromarray(im[::-1]).save('nav.png')
S,D=bpy.data.objects['solid'],bpy.data.objects['deco'];bpy.ops.object.select_all(action='DESELECT');S.select_set(True);D.select_set(True);bpy.context.view_layer.objects.active=S;bpy.ops.object.join();W=S;W.name='world';me=W.data
while len(me.uv_layers)>1:me.uv_layers.remove(me.uv_layers[1])
print('tris',len(me.polygons));lm=me.uv_layers.new(name='LM');me.uv_layers.active=lm;t0=time.time();bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=math.radians(66),island_margin=.0008,area_weight=0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT');print('uv',time.time()-t0);bpy.ops.wm.save_as_mainfile(filepath='world.blend')
