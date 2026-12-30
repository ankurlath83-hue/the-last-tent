import bpy,json,math,numpy as np
bpy.ops.wm.open_mainfile(filepath='world.blend');W=bpy.data.objects['world'];T=bpy.data.objects['threads'];me=W.data
col=dict(red=(.25,.03,.018),brass=(.52,.33,.11),cream=(.46,.39,.26),dark=(.014,.013,.012),gen=(.055,.13,.10),flesh=(.32,.11,.08),sinew=(.42,.32,.22),mirror=(.30,.34,.36))
gl=dict(bulb=(1,.62,.28),glow_warm=(1,.55,.25),glow_green=(.28,1,.48),glow_red=(1,.12,.07),glow_purple=(.62,.25,1))
nm=[m.name[2:].split('.')[0] for m in me.materials];grp=['paint' if n in col else 'glow' if n in gl else n for n in nm];G=sorted(set(grp));print(G)
c=me.color_attributes.new('Col','BYTE_COLOR','CORNER');arr=np.ones((len(me.loops),4),np.float32)
rng=np.random.default_rng(2)
for p in me.polygons:
    n=nm[p.material_index];v=col.get(n) or gl.get(n)
    if v:
        for i in p.loop_indices:
            co=me.vertices[me.loops[i].vertex_index].co;k=1 if n in gl else .78+.3*math.sin(co.x*7.3+co.z*5.1)*math.sin(co.y*6.7+co.z*3.9);arr[i,:3]=[x*k for x in v]
c.data.foreach_set('color',arr.ravel());ms={g:bpy.data.materials.new('W_'+g) for g in G};idx=np.array([G.index(grp[p.material_index]) for p in me.polygons],np.int32);me.materials.clear()
for g in G:me.materials.append(ms[g])
me.polygons.foreach_set('material_index',idx);T.data.materials.clear();T.data.materials.append(bpy.data.materials.new('W_thread'))
sm=[o for o in bpy.data.objects if o.name in('gateleaf','fuse','balloon')]
for o in list(bpy.data.objects):
    if o not in [W,T]+sm:bpy.data.objects.remove(o)
def exp(l,f,**k):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.hide_set(False);o.hide_viewport=False;o.hide_render=False;o.location=(0,0,0);o.select_set(True)
    bpy.context.view_layer.objects.active=l[0];bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format='GLB',export_animations=False,export_yup=True,**k)
exp([W,T],'world_raw.glb',export_vertex_color='ACTIVE',export_all_vertex_colors=False);exp(sm,'props_raw.glb')
