import bpy,bmesh
bpy.ops.wm.open_mainfile(filepath='rig.blend');sc=bpy.context.scene;ar=bpy.data.objects['Rig'];me=[o for o in bpy.data.objects if o.type=='MESH'][0]
ar.animation_data.action=bpy.data.actions['Stand']
try:ar.animation_data.action_slot=bpy.data.actions['Stand'].slots[0]
except Exception:pass
sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get();m=bpy.data.meshes.new_from_object(me.evaluated_get(dg));O=[]
for n in('body','head'):
    o=bpy.data.objects.new(n,m.copy());sc.collection.objects.link(o);b=bmesh.new();b.from_mesh(o.data);bmesh.ops.delete(b,geom=[f for f in b.faces if (f.calc_center_median().z>.862)!=(n=='head')],context='FACES')
    if n=='head':bmesh.ops.translate(b,verts=b.verts,vec=(0,0,-.86))
    b.to_mesh(o.data);b.free();d=o.modifiers.new('d','DECIMATE');d.ratio=.028 if n=='body' else .09;O.append(o)
bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in O];bpy.context.view_layer.objects.active=O[0]
bpy.ops.export_scene.gltf(filepath='crowd_raw.glb',use_selection=True,export_format='GLB',export_apply=True,export_animations=False);print('TRI',[len(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.polygons) for o in O])
