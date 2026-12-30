import bpy,math,sys
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=sys.argv[1])
me=[o for o in bpy.data.objects if o.type=='MESH' and len(o.data.vertices)>1000][0];arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
bb=[me.matrix_world@V(c) for c in me.bound_box];print('verts',len(me.data.vertices),'faces',len(me.data.polygons),[tuple(round(min(b[i] for b in bb),3) for i in range(3)),tuple(round(max(b[i] for b in bb),3) for i in range(3))])
for b in arm.data.bones:
    if any(k in b.name for k in('Head','Neck','Hand','arm','Thigh','Calf','Foot','Toe','Spine','Waist','Hip','Clav')) and 'Twist' not in b.name:print(b.name,b.parent.name if b.parent else '',[round(x,3) for x in arm.matrix_world@b.head_local])
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=16;sc.render.resolution_x=520;sc.render.resolution_y=640;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.45,.48,1)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=3;l.rotation_euler=(.7,.4,1.2);sc.collection.objects.link(l)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.15
for i,a in enumerate((0,45,90,180)):
    r=math.radians(a);d=V((math.cos(r),math.sin(r),0));cam.location=d*4+V((0,0,.5));cam.rotation_euler=(-d).to_track_quat('-Z','Z').to_euler();cam.rotation_euler=(math.pi/2,0,r+math.pi/2);sc.render.filepath=f'v{i}.png';bpy.ops.render.render(write_still=True)
# which bone drives which part
import colorsys
vc=me.data.color_attributes.new('W','FLOAT_COLOR','POINT');gn={g.index:g.name for g in me.vertex_groups}
def cc(n):
    k=[('R_Upperarm',(1,.2,.2)),('R_Forearm',(1,.6,.1)),('R_Hand',(1,1,.1)),('L_Upperarm',(.2,.3,1)),('L_Forearm',(.1,.8,1)),('L_Hand',(.2,1,.8)),('Thigh',(.6,.2,.8)),('Calf',(.9,.4,.9)),('Foot',(.4,.4,.1)),('Head',(1,1,1)),('Neck',(.6,.6,.6)),('Clav',(.1,.5,.1)),('Spine',(.2,.8,.2)),('Waist',(.3,.5,.2)),('Hip',(.4,.3,.2)),('Pelvis',(.4,.3,.2))]
    for a,c in k:
        if a in n:return c
    return (1,1,.4) if n.startswith('R_') else (.3,1,1) if n.startswith('L_') else (.9,.9,.9)
for v in me.data.vertices:
    g=max(v.groups,key=lambda g:g.weight);vc.data[v.index].color=(*cc(gn[g.group]),1)
m=bpy.data.materials.new('w');m.use_nodes=True;nt=m.node_tree;at=nt.nodes.new('ShaderNodeVertexColor');at.layer_name='W';nt.links.new(at.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']);me.data.materials.clear();me.data.materials.append(m)
r=0;cam.location=(4,0,.5);cam.rotation_euler=(math.pi/2,0,math.pi/2);sc.render.filepath='v4.png';bpy.ops.render.render(write_still=True)
