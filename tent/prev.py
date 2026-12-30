import bpy,sys,math
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/home/claude/tent/src/clown.glb')
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=12;sc.render.resolution_x=300;sc.render.resolution_y=420
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c'));sc.collection.objects.link(cam);cam.location=(1.9,-1.9,.6);cam.rotation_euler=(math.radians(88),0,math.radians(45));cam.data.lens=60;sc.camera=cam
l=bpy.data.objects.new('l',bpy.data.lights.new('l','SUN'));l.data.energy=4;l.rotation_euler=(.9,.2,.6);sc.collection.objects.link(l)
w=bpy.data.worlds.new('w');sc.world=w;w.color=(.3,.3,.3)
print([a.name for a in bpy.data.actions])
for a in bpy.data.actions:
    for o in bpy.data.objects:
        if o.animation_data: 
            for t in o.animation_data.nla_tracks: t.mute=True
    arm.animation_data.action=a
    if hasattr(arm.animation_data,'action_slot') and a.slots: arm.animation_data.action_slot=a.slots[0]
    r=a.frame_range
    for k in (.15,.6):
        sc.frame_set(int(r[0]+(r[1]-r[0])*k));sc.render.filepath=f'/home/claude/tent/pv/{a.name}_{int(k*100)}.png';bpy.ops.render.render(write_still=True)
