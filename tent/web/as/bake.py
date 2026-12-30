import bpy,json,math,numpy as np,time,sys
from mathutils import Vector as V
WH,R,SPP=sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath='world.blend');sc=bpy.context.scene;W=bpy.data.objects['world'];L=json.load(open('L.json'))
for o in list(bpy.data.objects):
    if o is not W:bpy.data.objects.remove(o)
alb=dict(tile=(.30,.31,.27),gen=(.06,.13,.1),curtain=(.17,.25,.21),liquid=(.05,.2,.1),glassy=(.3,.35,.35),gold=(.4,.26,.1),conc=(.15,.15,.14),glassd=(.02,.02,.02),web=(.4,.4,.38),dust=(.28,.21,.13),rug=(.2,.03,.03),rubber=(.02,.02,.02),pink=(.4,.15,.18),pave=(.13,.13,.13),red=(.21,.03,.02),brass=(.4,.26,.1),cream=(.46,.39,.26),dark=(.02,.02,.02),stripe=(.34,.18,.12),board=(.25,.2,.13),mud=(.09,.075,.055),plank=(.14,.10,.07),wood=(.12,.08,.05),metal=(.12,.12,.12),blue=(.04,.08,.3),yellow=(.5,.32,.05),teal=(.04,.25,.23),white=(.4,.4,.38),mirror=(.3,.34,.36))
img=bpy.data.images.new('lm',R,R,float_buffer=True,is_data=True)
for o in(W,):
    for m in o.data.materials:
        n=m.name[2:].split('.')[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();q=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(*alb.get(n,(.3,.25,.2)),1);t.links.new(b.outputs[0],q.inputs[0]);i=t.nodes.new('ShaderNodeTexImage');i.image=img;t.nodes.active=i
C=dict(warm=(1,.55,.25),green=(.28,1.,.48),red=(1,.10,.06),purple=(.62,.22,1),teal=(.2,.85,.9),white=(.85,.95,1),ice=(.72,.9,1))
def light(p,c,e,r=.1):
    d=bpy.data.lights.new('l','POINT');d.color=C[c];d.energy=e;d.shadow_soft_size=r;o=bpy.data.objects.new('l',d);o.location=p;sc.collection.objects.link(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
def spot(p,to,c,e,ang):
    d=bpy.data.lights.new('l','SPOT');d.color=c;d.energy=e;d.shadow_soft_size=.08;d.spot_size=math.radians(ang);d.spot_blend=.6;o=bpy.data.objects.new('l',d);o.location=p;sc.collection.objects.link(o);o.rotation_euler=(V(to)-V(p)).to_track_quat('-Z','Y').to_euler()
if WH=='base':
    for x,y,c,z,k in L['lamps']:light((x,y,z-.14),c,(230 if z>4 else 150)*k,.1)
    bg.inputs[0].default_value=(.010,.012,.016,1);bg.inputs[1].default_value=.4
else:
    bg.inputs[1].default_value=0;bg.inputs[0].default_value=(0,0,0,1)
    for x in(-5,0,5):light((x,13.6,.5),'warm',90,.2)
    light((0,9.4,1.6),'warm',60,.1);light((0,12,5.8),'red',260,.4);light((-6.5,11,4.5),'purple',90,.3);light((6.5,11,4.5),'purple',90,.3)
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.max_bounces=3;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False
W.data.uv_layers.active=W.data.uv_layers['LM'];bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W
b=sc.render.bake;b.use_pass_direct=True;b.use_pass_indirect=True;b.use_pass_color=False;b.margin=2;t=time.time();bpy.ops.object.bake(type='DIFFUSE');a=np.array(img.pixels[:],dtype=np.float32).reshape(R,R,4);print('bake',WH,time.time()-t,a[...,:3].mean(),np.percentile(a[...,:3],(50,90,99,99.9)));np.save(f'lm_{WH}.npy',a.astype(np.float16))
