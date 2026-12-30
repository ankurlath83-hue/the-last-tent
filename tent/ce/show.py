import bpy,math
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath='rig.blend');sc=bpy.context.scene;ar=bpy.data.objects['Rig'];fm=bpy.data.objects['Centipede'].data.materials[0]
sg=bpy.data.objects['Segment'];tt=bpy.data.objects['TailTip'];sr=bpy.data.objects['SegRig']
for o in(sg,tt):o.data.materials.clear();o.data.materials.append(fm)
L=.1606;A=V((-.185,.173,0));sr.location=A-V((L*.5,0,0));sr.hide_render=False
for k in range(1,6):
    r=sr.copy();sc.collection.objects.link(r);r.location=A-V((L*(k+.5),.05*math.sin(k),0));m=sg.copy();sc.collection.objects.link(m);m.parent=r;m.modifiers['Rig'].object=r
tt.location=A-V((L*6,0,0))
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.render.resolution_x=450;sc.render.resolution_y=400;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.5,.52,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.7,.4,1.2);sc.collection.objects.link(l);bpy.ops.mesh.primitive_plane_add(size=8)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO'
n=0
for a_,fr,ang,sc_,cx in (('Run',5,75,1.9,-.35),('Run',13,30,1.4,0),('Run',5,0,1.3,0),('Run',9,-60,1.9,-.35),('Roar',18,20,1.3,0),('Roar',25,75,1.5,0),('Attack',9,25,1.3,0),('Attack',30,15,1.3,0),('Attack',30,70,1.5,0)):
    ac=bpy.data.actions[a_];ar.animation_data.action=ac;ar.animation_data.action_slot=ac.slots[0];sc.frame_set(fr);a=math.radians(ang);d=V((math.cos(a),math.sin(a),.12)).normalized();cam.data.ortho_scale=sc_;cam.location=V((cx,0,.48))+d*4;cam.rotation_euler=d.to_track_quat('Z','Y').to_euler();sc.render.filepath=f'{sc.render.filepath and "/home/claude/tent/ce"}/m{n}.png';bpy.ops.render.render(write_still=True);n+=1
from PIL import Image
c=Image.new('RGB',(1350,1200))
for i in range(9):c.paste(Image.open(f'm{i}.png').convert('RGB'),((i%3)*450,i//3*400))
c.save('m.jpg',quality=90)
