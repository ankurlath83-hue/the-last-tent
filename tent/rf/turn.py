import bpy,math,numpy as np,sys
from mathutils import Vector as V,Matrix as M
from PIL import Image,ImageDraw
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];P=np.array([me.matrix_world@v.co for v in me.data.vertices])
low=P[P[:,2]<.06];from scipy.cluster.vq import kmeans2
c,l=kmeans2(low[:,:2],np.array([[.3,-.35],[.3,.0],[-.1,.35],[-.3,.3]]),minit='matrix');print(c)
f=c[0]+c[1];h=c[2]+c[3];d=(f-h)/2;a=math.degrees(math.atan2(d[1],d[0]));print('dir',a)
R=M.Rotation(math.radians(-a),4,'Z');me.parent=None;me.data.transform(me.matrix_world);me.matrix_world=M();me.data.transform(R)
P=np.array([v.co for v in me.data.vertices]);C=(P.min(0)+P.max(0))/2;me.data.transform(M.Translation((-C[0],-C[1],0)));P=np.array([v.co for v in me.data.vertices]);print(P.min(0),P.max(0))
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath='turned.blend')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.render.resolution_x=sc.render.resolution_y=900;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.82,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.2
o=Image.new('RGB',(1800,1800))
for i,(p,r,lab) in enumerate([((4,0,.5),(math.pi/2,0,math.pi/2),'front +y right'),((0,-4,.5),(math.pi/2,0,0),'from -y: +x right'),((0,4,.5),(math.pi/2,0,math.pi),'from +y: -x right'),((0,0,4),(0,0,0),'top +x right')]):
    cam.location=p;cam.rotation_euler=r;sc.render.filepath='/tmp/q.png';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/q.png').convert('RGB');dr=ImageDraw.Draw(im)
    for k in range(-6,7):
        u=450+k*75;dr.line((u,0,u,900),fill=(255,90,90) if k==0 else (190,190,190));dr.text((u+2,2),f'{k*.1:.1f}',fill=(200,0,0))
        dr.line((0,u,900,u),fill=(190,190,190));dr.text((2,u+1),f'{(-k*.1) if i==3 else .5-k*.1:.1f}',fill=(0,0,200))
    dr.text((300,880),lab,fill=(0,0,0));o.paste(im,(i%2*900,i//2*900))
o.save('grid.jpg',quality=90)
