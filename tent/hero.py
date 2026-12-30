import bpy,math,sys
from mathutils import Vector as V
d,az,h,dist,look=sys.argv[-5],float(sys.argv[-4]),float(sys.argv[-3]),float(sys.argv[-2]),float(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=d+'/raw.glb')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=20;sc.cycles.use_denoising=True
sc.render.resolution_x=720;sc.render.resolution_y=960;sc.cycles.max_bounces=3;sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.02,.03,.045,1)
r=math.radians(az);f=V((math.cos(r),math.sin(r),0));s=V((-f.y,f.x,0))
def mat(n,c,ro,stripe=False):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=ro
    nz=t.nodes.new('ShaderNodeTexNoise');nz.inputs['Scale'].default_value=9;nz.inputs['Detail'].default_value=9
    rp=t.nodes.new('ShaderNodeMapRange');rp.inputs[3].default_value=ro-.3;rp.inputs[4].default_value=ro+.25;t.links.new(nz.outputs[0],rp.inputs[0]);t.links.new(rp.outputs[0],b.inputs['Roughness'])
    bp=t.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.5;bp.inputs['Distance'].default_value=.03;t.links.new(nz.outputs[0],bp.inputs['Height']);t.links.new(bp.outputs[0],b.inputs['Normal']);return m
bpy.ops.mesh.primitive_plane_add(size=20);bpy.context.object.data.materials.append(mat('g',(.05,.035,.025),.5))
A,B=mat('a',(.22,.015,.012),.8),mat('b',(.3,.24,.17),.8);N=48;R=2.6
vs=[];fs=[]
for i in range(N):
    a=2*math.pi*i/N;q=R*(1+.03*(i%2));vs+=[(q*math.cos(a),q*math.sin(a),0),(q*math.cos(a),q*math.sin(a),2.2),(0,0,3.6)]
for i in range(N):
    j=(i+1)%N;fs+=[(3*i,3*j,3*j+1,3*i+1),(3*i+1,3*j+1,3*i+2)]
me=bpy.data.meshes.new('t');me.from_pydata(vs,[],fs);me.materials.append(A);me.materials.append(B)
for k,p in enumerate(me.polygons):p.material_index=(k//4)%2
sc.collection.objects.link(bpy.data.objects.new('t',me))
def L(p,e,c,sz,t=(0,0,.5),k='AREA',ang=60):
    l=bpy.data.lights.new('l',k);l.energy=e;l.color=c
    if k=='SPOT':l.spot_size=math.radians(ang);l.shadow_soft_size=sz;l.spot_blend=.6
    else:l.size=sz
    o=bpy.data.objects.new('l',l);o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();sc.collection.objects.link(o)
L(f*.9+s*.35+V((0,0,2.2)),75,(1,.82,.58),.08,k='SPOT',ang=52)
L(-f*1.3-s*1.2+V((0,0,1.5)),38,(.35,.6,1),.5)
L(-f*1.2+s*1.4+V((0,0,.9)),16,(1,.2,.1),.4)
L(f*2-s*1+V((0,0,.5)),7,(.7,.8,1),.8)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.lens=42
cam.location=f*dist+V((0,0,h));cam.rotation_euler=(V((0,0,look))-cam.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath=f'{d}/hero.png';bpy.ops.render.render(write_still=True)
