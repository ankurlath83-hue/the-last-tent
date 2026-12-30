import bpy,math,sys
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath='rig.blend');sc=bpy.context.scene;ar=bpy.data.objects['Rig']
sc.render.engine='CYCLES';sc.cycles.samples=10;sc.render.resolution_x=300;sc.render.resolution_y=400;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.52,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.7,.4,1.2);sc.collection.objects.link(l)
bpy.ops.mesh.primitive_plane_add(size=6)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.55
for r,(n,fr,ang) in enumerate((('Idle',(1,50,100),35),('Walk',(1,10,19,28),75),('Run',(1,5,9,13),75),('Attack',(9,16,30),35),('Peek',(1,30,80),35),('Search',(20,60),35))):
    ar.animation_data.action=bpy.data.actions[n]
    try:ar.animation_data.action_slot=bpy.data.actions[n].slots[0]
    except Exception:pass
    for c,f in enumerate(fr):
        sc.frame_set(f);a=math.radians(ang);d=V((math.cos(a),math.sin(a),0));cam.location=d*4+V((0,0,.62));cam.rotation_euler=(math.pi/2,0,a+math.pi/2);sc.render.filepath=f'm{r}_{c}.png';bpy.ops.render.render(write_still=True)
