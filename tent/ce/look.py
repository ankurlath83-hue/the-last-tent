import bpy,math
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
m=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=m.matrix_world.copy();m.parent=None;m.data.transform(W);m.matrix_world.identity()
c=[v.co for v in m.data.vertices];lo=[min(q[i] for q in c) for i in range(3)];hi=[max(q[i] for q in c) for i in range(3)];print('B',lo,hi,len(c),len(m.data.polygons))
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.render.resolution_x=s.render.resolution_y=900
w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.1
for i,d in enumerate(((1,0,0),(0,-1,0),(-1,0,0),(0,1,0),(0,0,1),(0,0,-1))):
    d=V(d);cam.location=V((0,0,.5))+d*3;q=d.to_track_quat('Z','Y');
    if abs(d.z)>.5:cam.rotation_euler=(0 if d.z>0 else math.pi,0,math.pi/2)
    else:cam.rotation_euler=q.to_euler()
    s.render.filepath=f'/home/claude/tent/ce/v{i}.png';bpy.ops.render.render(write_still=True)
