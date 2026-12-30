import bpy,json,math,numpy as np,time,sys
from mathutils import Vector as V
WH,R,SPP=sys.argv[-3],int(sys.argv[-2]),int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath='world.blend');sc=bpy.context.scene;W=bpy.data.objects['world'];L=json.load(open('L.json'));C_=bpy.data.objects['carousel']
for o in list(bpy.data.objects):
    if o not in(W,C_):bpy.data.objects.remove(o)
alb=dict(pave=(.13,.13,.13),red=(.21,.03,.02),brass=(.4,.26,.1),cream=(.46,.39,.26),dark=(.02,.02,.02),gen=(.06,.13,.1),stripe=(.34,.18,.12),board=(.25,.2,.13),mud=(.09,.075,.055),plank=(.14,.10,.07),wood=(.12,.08,.05),metal=(.12,.12,.12),blue=(.04,.08,.3),yellow=(.5,.32,.05),teal=(.04,.25,.23),white=(.4,.4,.38),mirror=(.3,.34,.36))
img=bpy.data.images.new('lm',R,R,float_buffer=True,is_data=True)
for o in(C_,W):
    for m in o.data.materials:
        n=m.name[2:].split('.')[0];m.use_nodes=True;t=m.node_tree;t.nodes.clear();q=t.nodes.new('ShaderNodeOutputMaterial');b=t.nodes.new('ShaderNodeBsdfDiffuse');b.inputs[0].default_value=(*alb.get(n,(.3,.25,.2)),1);t.links.new(b.outputs[0],q.inputs[0]);i=t.nodes.new('ShaderNodeTexImage');i.image=img;t.nodes.active=i
C=dict(warm=(1,.55,.25),green=(.28,1.,.48),red=(1,.10,.06),purple=(.62,.22,1),teal=(.2,.85,.9),white=(.85,.95,1))
def light(p,c,e,r=.1):
    d=bpy.data.lights.new('l','POINT');d.color=C[c];d.energy=e;d.shadow_soft_size=r;o=bpy.data.objects.new('l',d);o.location=p;sc.collection.objects.link(o)
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=w.node_tree.nodes['Background']
if WH=='base':
    for x,y,c,z,k in L['lamps']:light((x,y,z-.25),c,150*k)
    light((0,20.2,7.2),'red',30,.2)
    d=bpy.data.lights.new('moon','SUN');d.color=(.55,.72,1);d.energy=.16;d.angle=.03;o=bpy.data.objects.new('moon',d);o.rotation_euler=V((-.55,-.62,-.56)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
    bg.inputs[0].default_value=(.017,.026,.042,1);bg.inputs[1].default_value=1
else:
    bg.inputs[1].default_value=0;bg.inputs[0].default_value=(0,0,0,1)
    for i in range(10):a=2*math.pi*(i+.5)/10;light((5.2*math.cos(a),5.2*math.sin(a),4.0),'warm',95)
    for y in(2.5,6,10,14):light((13.2,y,3.0),'warm' if y!=6 else 'red',80)
    for x in(-24.5,-20.5,-16.5):
        for y in(-2.5,1.5,5.5):light((x,y,3.2),'white' if (x+y)%2 else 'teal',60)
    for y in(-3,1.5,6):light((-12.6,y,3.3),'warm',60)
    for i in range(4):light((11.9+3.75*i,-12.4,2.2),'warm',55);light((12.3+3.75*i,-18.6,2.2),'warm',55);light((11.9+3.75*i,-10.9,2.45),'warm',22);light((12.3+3.75*i,-20.1,2.45),'warm',22)
    for x in(-7,-4,4,7):light((x,20.2,3.7),'red',85)
    for x in(-6,0,6):light((x,24.4,4.0),'red',50)
sc.render.engine='CYCLES';sc.cycles.samples=SPP;sc.cycles.max_bounces=3;sc.cycles.use_adaptive_sampling=False;sc.cycles.use_denoising=False
W.data.uv_layers.active=W.data.uv_layers['LM'];bpy.ops.object.select_all(action='DESELECT');W.select_set(True);bpy.context.view_layer.objects.active=W
b=sc.render.bake;b.use_pass_direct=True;b.use_pass_indirect=True;b.use_pass_color=False;b.margin=2;t=time.time();bpy.ops.object.bake(type='DIFFUSE');a=np.array(img.pixels[:],dtype=np.float32).reshape(R,R,4);print('bake',WH,time.time()-t,a[...,:3].mean(),np.percentile(a[...,:3],(50,90,99,99.9)));np.save(f'lm_{WH}.npy',a.astype(np.float16))
