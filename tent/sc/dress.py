# a wet, torn clown suit over the tank creature
import bpy,bmesh,math,numpy as np
from mathutils import Vector as V,noise
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];W=me.matrix_world.copy();me.parent=None;me.data.transform(W);me.matrix_world.identity();me.name='specimen';me.data.materials[0].name='S_specimen'
bm=bmesh.new();bm.from_mesh(me.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bm.normal_update()
def suit(c):
    x,y,z=c;n=noise.noise(V((x*22,y*22,z*22)))*.03
    if z>.80 or z<.27+n*1.6:return False
    lim=.078 if z>.55 else .078+.012*(.55-z)/.3
    if z>.70:lim=.095
    return abs(y+.006)<lim
fs=[f for f in bm.faces if suit(f.calc_center_median())];d=bmesh.ops.duplicate(bm,geom=fs);nf=[g for g in d['geom'] if isinstance(g,bmesh.types.BMFace)];vs=[g for g in d['geom'] if isinstance(g,bmesh.types.BMVert)]
for _ in range(5):bmesh.ops.smooth_vert(bm,verts=vs,factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.normal_update()
for v in vs:v.co+=v.normal*(.015+.006*noise.noise(v.co*30)+.004*math.sin(v.co.z*90+v.co.y*40))
me.data.materials.append(bpy.data.materials.new('S_suit'))
for f in nf:f.material_index=1
for v in bm.verts:v.co.z*=1.12
bm.to_mesh(me.data);bm.free()
c=me.data.color_attributes.new('Col','BYTE_COLOR','CORNER')
for p in me.data.polygons:
    p.use_smooth=True
    for i in p.loop_indices:
        q=me.data.vertices[me.data.loops[i].vertex_index].co;st=max(0,min(1,.5+math.sin(math.atan2(q.y+.006,q.x)*7)*1.6));k=(.75+.5*noise.noise(q*18));A,B=(.20,.035,.03),(.30,.26,.18)
        c.data[i].color=(1,1,1,1) if p.material_index==0 else (*[k*(x*st+y*(1-st)) for x,y in zip(A,B)],1)
for o in list(bpy.data.objects):
    if o is not me:bpy.data.objects.remove(o)
me.select_set(True);bpy.context.view_layer.objects.active=me;bpy.ops.export_scene.gltf(filepath='dressed.glb',export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
sc=bpy.context.scene;m=me.data.materials[1];m.use_nodes=True;t=m.node_tree;a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='Col';t.links.new(a.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
sc.render.engine='CYCLES';sc.cycles.samples=8;sc.render.resolution_x=sc.render.resolution_y=520;sc.view_settings.view_transform='Standard';w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.6,.6,.62,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.25
from PIL import Image
o=Image.new('RGB',(1560,520))
for i,an in enumerate((20,100,200)):r=math.radians(an);cam.location=(4*math.cos(r),4*math.sin(r),.56);cam.rotation_euler=(math.pi/2,0,r+math.pi/2);sc.render.filepath='/tmp/s.png';bpy.ops.render.render(write_still=True);o.paste(Image.open('/tmp/s.png').convert('RGB'),(520*i,0))
o.save('d.jpg')
