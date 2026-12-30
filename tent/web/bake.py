import bpy,json,math,numpy as np,time,sys
from mathutils import Vector as V
R=int(sys.argv[-2]);SPP=int(sys.argv[-1]);S='/home/claude/tent/src/'
bpy.ops.wm.open_mainfile(filepath='world.blend');sc=bpy.context.scene;W=bpy.data.objects['world'];L=json.load(open(S+'level.json'))
for o in list(bpy.data.objects):
    if o is not W:bpy.data.objects.remove(o)
alb=dict(red=(.21,.03,.02),brass=(.4,.26,.1),cream=(.46,.39,.26),dark=(.02,.02,.02),gen=(.06,.13,.1),flesh=(.3,.12,.09),sinew=(.45,.35,.25),stripe=(.34,.18,.12),board=(.25,.2,.13),mud=(.09,.075,.055),plank=(.14,.10,.07),dust=(.28,.21,.13),wood=(.12,.08,.05),metal=(.12,.12,.12))
img=bpy.data.images.new('lm',R,R,float_buffer=True,is_data=True)
for m in W.data.materials:
    n=m.name[2:].split('.')[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(*alb.get(n,(.3,.25,.2)),1);t.links.new(b.outputs[0],o.inputs[0]);i=t.nodes.new('ShaderNodeTexImage');i.image=img;t.nodes.active=i
C=dict(warm=(1,.55,.25),green=(.28,1.,.48),red=(1,.10,.06),purple=(.62,.22,1))
def light(p,c,e,r=.08,kind='POINT',to=None,ang=60):
    d=bpy.data.lights.new('l',kind);d.color=c;d.energy=e;d.shadow_soft_size=r;o=bpy.data.objects.new('l',d);o.location=p;sc.collection.objects.link(o)
    if kind=='SPOT':d.spot_size=math.radians(ang);d.spot_blend=.5;o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler()
for x,y,c in L['lamps']:light((x,y,2.8),C[c],95 if c=='warm' else 110)
light((0,0,7.8),(.45,.62,.75),1500,.3,'SPOT',(0,0,0),62);light((0,17,3),(.35,.5,1),130,.4);light((2.4,12.3,2.5),C['red'],45);light((-21,5.8,1.5),C['warm'],40)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.028,.034,1);w.node_tree.nodes['Background'].inputs[1].default_value=1
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.max_bounces=4;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False
W.data.uv_layers.active=W.data.uv_layers['LM'];bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W
b=sc.render.bake;b.use_pass_direct=True;b.use_pass_indirect=True;b.use_pass_color=False;b.margin=3;t=time.time();bpy.ops.object.bake(type='DIFFUSE');a=np.array(img.pixels[:],dtype=np.float32).reshape(R,R,4);print('bake',time.time()-t,a[...,:3].mean(),np.percentile(a[...,:3],(50,90,99,99.9)));np.save(f'lm{R}.npy',a.astype(np.float16))
