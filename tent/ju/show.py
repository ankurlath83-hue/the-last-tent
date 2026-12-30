import bpy,math,sys,json
from mathutils import Vector as V
J=json.loads(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath='rig.blend');sc=bpy.context.scene;ar=bpy.data.objects['Rig']
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.render.resolution_x=540;sc.render.resolution_y=520;sc.view_settings.view_transform='Standard'
[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in("CAMERA","LIGHT")];w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.9,.9,.92,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.7,.4,1.2);sc.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.15
from PIL import Image
I=[]
for n,frs,ang in J:
    ar.animation_data.action=bpy.data.actions[n]
    try:ar.animation_data.action_slot=bpy.data.actions[n].slots[0]
    except Exception:pass
    for f in frs:
        sc.frame_set(f);a=math.radians(ang);d=V((math.cos(a),math.sin(a),0));cam.location=d*4+V((0,0,.55));cam.rotation_euler=(math.pi/2,0,a+math.pi/2);sc.render.filepath='/tmp/s.png';bpy.ops.render.render(write_still=True);I.append(Image.open('/tmp/s.png').convert('RGB').copy())
c=3;r=-(-len(I)//c);o=Image.new('RGB',(540*c,520*r))
for i,k in enumerate(I):o.paste(k,(540*(i%c),520*(i//c)))
o.save('m.jpg')
