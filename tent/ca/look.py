import bpy,math
from mathutils import Vector as V
import numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];P=np.array([me.matrix_world@v.co for v in me.data.vertices]);print(len(P),len(me.data.polygons),P.min(0).round(3),P.max(0).round(3));np.save('P.npy',P)
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.render.resolution_x=900;sc.render.resolution_y=900;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.6,.62,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.7,.4,1.2);sc.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.5
C=(P.min(0)+P.max(0))/2
for i,a in enumerate((0,90,180,'top')):
    if a=='top':cam.location=(C[0],C[1],4);cam.rotation_euler=(0,0,math.pi/2)
    else:r=math.radians(a);cam.location=V((C[0]+4*math.cos(r),C[1]+4*math.sin(r),C[2]));cam.rotation_euler=(math.pi/2,0,r+math.pi/2)
    sc.render.filepath=f'v{i}.png';bpy.ops.render.render(write_still=True)
print('centre',C)
