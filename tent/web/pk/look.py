import bpy,math,json,sys
from mathutils import Vector as V
bpy.ops.wm.open_mainfile(filepath='parts.blend');sc=bpy.context.scene
col=dict(pave=(.12,.12,.13),mud=(.12,.09,.06),plank=(.25,.18,.12),wood=(.2,.13,.08),red=(.4,.04,.03),board=(.35,.28,.2),dark=(.03,.03,.03),metal=(.2,.2,.2),gen=(.1,.25,.2),rubber=(.04,.04,.04),blue=(.05,.12,.4),yellow=(.6,.4,.06),teal=(.05,.35,.32),brass=(.6,.4,.15),white=(.6,.6,.58),cream=(.6,.5,.35),stripe=(.5,.2,.15),mirror=(.4,.45,.5),pink=(.7,.3,.35),cwhite=(.6,.6,.58),hair=(.5,.1,.05),tooth=(.7,.65,.5),tree=(.03,.03,.03),rail=(.3,.3,.32))
for m in bpy.data.materials:
    n=m.name[2:];m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF')
    if not b:continue
    if n in col:b.inputs['Base Color'].default_value=(*col[n],1);b.inputs['Roughness'].default_value=.7
    else:
        c={'glow_green':(.3,1,.5),'glow_red':(1,.1,.05),'glow_teal':(.2,.9,.9),'glow_purple':(.6,.2,1),'eyes':(1,.1,.05)}.get(n,(1,.6,.3));b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=2
for n in('xnav','xsight'):bpy.data.objects[n].hide_render=True
bpy.data.objects['ferris'].location=(-19.5,19.2,9.6);bpy.data.objects['shutter'].location=(0,21.2,0);bpy.data.objects['train'].location=(.9,24.4,0)
for i in range(12):
    a=i*math.pi/6;o=bpy.data.objects['cabin'].copy();sc.collection.objects.link(o);o.location=(-19.5+8.2*math.cos(a),19.2,9.6+8.2*math.sin(a))
bpy.data.objects['cabin'].hide_render=True
sc.render.engine='CYCLES';sc.cycles.samples=12;sc.cycles.use_denoising=False;sc.render.resolution_x=880;sc.render.resolution_y=500;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=2.5;l.rotation_euler=(.7,.4,1.2);sc.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.angle=1.3
V_=json.loads(sys.argv[-1])
for i,(p,t) in enumerate(V_):
    cam.location=p;cam.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'k{i}.png';bpy.ops.render.render(write_still=True)
from PIL import Image
o=Image.new('RGB',(1760,500*((len(V_)+1)//2)))
for i in range(len(V_)):o.paste(Image.open(f'k{i}.png').convert('RGB'),(880*(i%2),500*(i//2)))
o.save('k.jpg',quality=85)
