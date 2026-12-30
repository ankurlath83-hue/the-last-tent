import bpy,math,numpy as np
from PIL import Image,ImageDraw
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='raw.glb')
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=8;sc.render.resolution_x=sc.render.resolution_y=900;sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(1.3,1.3,1.3,1)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);sc.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=1.2
o=Image.new('RGB',(1800,1800))
for i,(p,r,cl) in enumerate([((4,0,.5),(math.pi/2,0,math.pi/2),0),((0,-4,.5),(math.pi/2,0,0),0),((0,4,.5),(math.pi/2,0,math.pi),0),((0,0,4),(0,0,0),3.4)]):
    cam.location=p;cam.rotation_euler=r;cam.data.clip_start=cl or .1;sc.render.filepath='/tmp/q.png';bpy.ops.render.render(write_still=True);im=Image.open('/tmp/q.png').convert('RGB');dr=ImageDraw.Draw(im)
    for k in range(-6,7):
        u=450+k*75;dr.line((u,0,u,900),fill=(200,200,200));dr.text((u+2,2),f'{k*.1:.1f}',fill=(200,0,0));dr.line((0,u,900,u),fill=(200,200,200));dr.text((2,u+1),f'{(-k*.1) if i==3 else .5-k*.1:.1f}',fill=(0,0,200))
    o.paste(im,(i%2*900,i//2*900))
o.save('grid.jpg',quality=90)
