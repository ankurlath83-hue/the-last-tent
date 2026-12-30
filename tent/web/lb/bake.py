import bpy,json,math,numpy as np,time,sys
from mathutils import Vector as V
WH,R,SPP=sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath='world.blend');sc=bpy.context.scene;W=bpy.data.objects['world'];L=json.load(open('L.json'))
for o in list(bpy.data.objects):
    if o is not W:bpy.data.objects.remove(o)
alb=dict(tile=(.36,.38,.35),conc=(.15,.15,.14),glassy=(.2,.3,.3),liquid=(.05,.2,.1),rug=(.2,.03,.03),curtain=(.15,.22,.19),flesh=(.3,.12,.1),pave=(.13,.13,.13),red=(.21,.03,.02),brass=(.4,.26,.1),cream=(.46,.39,.26),dark=(.02,.02,.02),gen=(.06,.13,.1),stripe=(.34,.18,.12),board=(.25,.2,.13),mud=(.09,.075,.055),plank=(.14,.10,.07),wood=(.12,.08,.05),metal=(.12,.12,.12),blue=(.04,.08,.3),yellow=(.5,.32,.05),teal=(.04,.25,.23),white=(.4,.4,.38),mirror=(.3,.34,.36))
img=bpy.data.images.new('lm',R,R,float_buffer=True,is_data=True)
for o in(W,):
    for m in o.data.materials:
        n=m.name[2:].split('.')[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();q=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(*alb.get(n,(.3,.25,.2)),1);t.links.new(b.outputs[0],q.inputs[0]);i=t.nodes.new('ShaderNodeTexImage');i.image=img;t.nodes.active=i
C=dict(warm=(1,.55,.25),green=(.28,1.,.48),red=(1,.10,.06),purple=(.62,.22,1),teal=(.2,.85,.9),white=(.85,.95,1))
def light(p,c,e,r=.1):
    d=bpy.data.lights.new('l','POINT');d.color=C[c];d.energy=e;d.shadow_soft_size=r;o=bpy.data.objects.new('l',d);o.location=p;sc.collection.objects.link(o)
C['ice']=(.72,.9,1)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
def tube(x,y,c,z,k):
    d=bpy.data.lights.new('l','AREA');d.color=C[c];d.energy=k;d.shape='RECTANGLE';d.size=1.0;d.size_y=.12;o=bpy.data.objects.new('l',d);o.location=(x,y,z-.06);sc.collection.objects.link(o)
if WH=='base':
    for x,y,c,z,k in L['lamps']:
        if c=='warm':light((x,y,z),c,42*k,.15)
        else:tube(x,y,c,z,34*k);light((x,y,z-.35),c,16*k,.12)
    for x,y,s in L['tanks']:
        if s<2:light((x,y,2.2),'green' if s==0 else 'teal',16,.3);light((x,y,1.0),'green' if s==0 else 'teal',10,.3)
    light((20.9,1.3,1.5),'warm',4);light((0,.2,1.6),'green',4)
else:
    for x,y in((-9,0),(-9,10),(0,10.3),(9,10),(9,0),(0,-8),(-6,-8),(6,-8),(0,13.4),(0,5),(-5.5,1),(5.5,1),(-16,-9),(-15,10.6),(16,11),(16,2.2),(15,-7),(0,-12.6)):light((x,y,2.75),'red',38,.12)
    light((0,17.3,2.3),'white',40,.2);light((0,15.2,2.4),'white',18,.2)
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.max_bounces=5;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False
W.data.uv_layers.active=W.data.uv_layers['LM'];bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W
b=sc.render.bake;b.use_pass_direct=True;b.use_pass_indirect=True;b.use_pass_color=False;b.margin=2;t=time.time();bpy.ops.object.bake(type='DIFFUSE');a=np.array(img.pixels[:],dtype=np.float32).reshape(R,R,4);print('bake',WH,time.time()-t,a[...,:3].mean(),np.percentile(a[...,:3],(50,90,99,99.9)));np.save(f'lm_{WH}.npy',a.astype(np.float16))
