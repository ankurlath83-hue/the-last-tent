import bpy,json,math,numpy as np
from mathutils import Vector as V
col=dict(red=(.27,.03,.02),brass=(.50,.32,.11),cream=(.46,.39,.26),dark=(.016,.015,.015),gen=(.055,.13,.10),rubber=(.02,.02,.02),blue=(.03,.07,.28),yellow=(.50,.31,.04),teal=(.03,.22,.20),white=(.36,.37,.35),cwhite=(.30,.31,.30),pink=(.5,.16,.2),hair=(.34,.05,.02),tooth=(.5,.45,.32),tree=(.012,.013,.016),rail=(.16,.15,.15),liquid=(.05,.22,.10),glassd=(.012,.016,.020),web=(.34,.34,.32),rug=(.20,.02,.025),curtain=(.17,.25,.21),flesh=(.32,.12,.09),bottle=(.02,.10,.03),glassy=(.10,.13,.13))
gl=dict(bulb=(1,.62,.28),bulbt=(.35,.95,1),glow_warm=(1,.55,.25),glow_green=(.28,1,.48),glow_red=(1,.12,.07),glow_purple=(.62,.25,1),glow_teal=(.2,.85,.95),eyes=(1,.10,.05),glow_ice=(.75,.92,1),screen=(.10,.55,.22),exitg=(.22,.75,.38))
rd=dict(rbulb=(1,.66,.30),sign=(1,.50,.20),rbulb2=(1,.5,.2),sign2=(1,.14,.07))
def prep(o,lm):
    me=o.data;nm=[m.name[2:].split('.')[0] for m in me.materials]
    grp=['mirror' if n=='mirror' else 'paint' if n in col else 'glow' if n in gl else 'ride' if n in rd else n for n in nm];G=sorted(set(grp))
    c=me.color_attributes.new('Col','BYTE_COLOR','CORNER');arr=np.ones((len(me.loops),4),np.float32);co=np.array([v.co for v in me.vertices]);li=np.array([l.vertex_index for l in me.loops]);pm=np.array([p.material_index for p in me.polygons]);tot=np.array([p.loop_total for p in me.polygons]);lmi=np.repeat(pm,tot);p=co[li]
    for i,n in enumerate(nm):
        v=col.get(n) or gl.get(n) or rd.get(n)
        if not v:continue
        q=lmi==i;k=np.ones(q.sum()) if n in gl or n in rd else .78+.3*np.sin(p[q,0]*7.3+p[q,2]*5.1)*np.sin(p[q,1]*6.7+p[q,2]*3.9);arr[q,:3]=np.array(v)*k[:,None]
        if n in('rbulb2','sign2'):arr[q,3]=0
    c.data.foreach_set('color',arr.ravel());idx=np.array([G.index(g) for g in grp],np.int32)[pm];me.materials.clear()
    for g in G:me.materials.append(bpy.data.materials.get('W_'+g) or bpy.data.materials.new('W_'+g))
    me.polygons.foreach_set('material_index',idx);return G
def save(l,f):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.hide_set(False);o.select_set(True)
    bpy.context.view_layer.objects.active=l[0];bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_format='GLB',export_animations=False,export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
bpy.ops.wm.open_mainfile(filepath='world.blend');W=bpy.data.objects['world'];print(prep(W,1))
# four quarters, so the phone skips what is behind you
import bmesh
qs=[]
for i in range(12):
    o=W.copy();o.data=W.data.copy();bpy.context.scene.collection.objects.link(o);o.name=f'world{i}';b=bmesh.new();b.from_mesh(o.data);bx=i%3;by=i//3
    bmesh.ops.delete(b,geom=[f for f in b.faces if (0 if f.calc_center_median().x<-8.05 else 1 if f.calc_center_median().x<8.05 else 2)!=bx or (0 if f.calc_center_median().y<-7.05 else 1 if f.calc_center_median().y<2.95 else 2 if f.calc_center_median().y<7.05 else 3)!=by],context='FACES');b.to_mesh(o.data);b.free();qs.append(o)
save(qs,'../yworld_raw.glb')
bpy.ops.wm.open_mainfile(filepath='parts.blend');l=[]
for n in('far','tdoor','mbox','drum','dancer','comb','wkey','scissors','note'):o=bpy.data.objects[n];print(n,prep(o,0),len(o.data.polygons));l.append(o)
save(l,'../yprops_raw.glb')
