import bpy,json,math,sys
from mathutils import Vector as V
S='/home/claude/tent/src/';bpy.ops.wm.open_mainfile(filepath='parts.blend');L=json.load(open(S+'level.json'));sc=bpy.context.scene
src={o.name:o for o in bpy.data.objects if o.type=='MESH'}
flat=dict(red=(.25,.02,.015),brass=(.5,.33,.1),cream=(.5,.45,.33),dark=(.01,.01,.01),gen=(.05,.13,.10),flesh=(.3,.12,.09),sinew=(.45,.35,.25),balloon=(.4,.05,.05),glowa=(1,.5,.1),bulb=(1,.7,.4),bulbg=(.4,1,.5),mirror=(.5,.5,.5),lens=(1,1,1))
for m in bpy.data.materials:
    n=m.name[2:];m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
    if not p:continue
    if n in flat:p.inputs['Base Color'].default_value=(*flat[n],1);
    else:
        import os;f=S+f't_{n}_c.png';t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(f);m.node_tree.links.new(t.outputs[0],p.inputs['Base Color'])
    if n in('bulb','bulbg','glowa'):p.inputs['Emission Color'].default_value=(*flat[n],1);p.inputs['Emission Strength'].default_value=20
for o in src.values():o.hide_render=True;o.hide_viewport=True
roofs=[]
for p in L['place']:
    o=src[p['m']].copy();o.hide_render=False;o.hide_viewport=False;sc.collection.objects.link(o);o.location=(p['x'],p['y'],p['z']);o.rotation_euler=(0,0,math.radians(p['yaw']));o.scale=(p['s'],)*3
    if p['m'] in('roofs','cocoon','bunting'):roofs.append(o)
sc.render.engine='CYCLES';sc.cycles.samples=24;sc.cycles.use_denoising=False
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam
w=bpy.data.worlds.new('w');sc.world=w;w.color=(.6,.6,.6);w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.8,.8,1)
for o in roofs:o.hide_render=True
cam.data.type='ORTHO';cam.data.ortho_scale=46;cam.location=(0,2,40);sc.render.resolution_x=1300;sc.render.resolution_y=980;sc.render.filepath='/home/claude/tent/top.png';bpy.ops.render.render(write_still=True)
for o in roofs:o.hide_render=False
w.node_tree.nodes['Background'].inputs[1].default_value=.0
l=bpy.data.objects.new('l',bpy.data.lights.new('l','POINT'));l.data.energy=500;l.data.shadow_soft_size=.4;sc.collection.objects.link(l)
cam.data.type='PERSP';cam.data.lens=20;sc.render.resolution_x=800;sc.render.resolution_y=450;sc.cycles.samples=40
for i,(a,b,lp) in enumerate((((-7.8,-.5,1.65),(0,.4,2.4),(-3,-3,4.5)),((-11,9,1.65),(-11,-5,1.7),(-11,5,3)),((-14.5,10,1.65),(-21,6,1.2),(-17,8,3)),((14.2,-4,1.65),(20,-9,1),(16.5,-6,3)))):
    cam.location=a;cam.rotation_euler=(V(b)-V(a)).to_track_quat('-Z','Y').to_euler();l.location=lp;sc.render.filepath=f'/home/claude/tent/e{i}.png';bpy.ops.render.render(write_still=True)
