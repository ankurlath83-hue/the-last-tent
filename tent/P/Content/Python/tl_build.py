# The Last Tent: builds the first tent area from SourceArt, writes the gameplay Blueprints and play-tests them
import unreal, os, json, math, time, traceback, random
PROJ = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()); OUT = os.path.join(PROJ, 'Renders'); SRC = os.path.join(PROJ, 'SourceArt')
AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary; MEL = unreal.MaterialEditingLibrary; BL = unreal.BlueprintEditorLibrary
EAS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LES = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); UES = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
V = unreal.Vector; MP = unreal.MaterialProperty; CT = unreal.CustomMaterialOutputType; F1, F3 = CT.CMOT_FLOAT1, CT.CMOT_FLOAT3; ST = unreal.MaterialSamplerType; U = unreal.MaterialUsage
ROOT = '/Game/TLT'; LEVEL = ROOT + '/Tent01'; CL = 'clown2'; KS_ = 2.3 if CL == 'clown2' else 2.3 / .981   # CL: which clown hunts you ('clown' = the first stand-in)
ME = lambda n: getattr(unreal, 'MaterialExpression' + n)
def R(p=0, y=0, r=0): return unreal.Rotator(roll=r, pitch=p, yaw=y)
def world(): return UES.get_editor_world()
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a); unreal.log('[TLT] ' + s)
    with open(os.path.join(OUT, 'log.txt'), 'a', encoding='utf8') as f: f.write(s + '\n')
def con(c, w=None): unreal.SystemLibrary.execute_console_command(w or world(), c)
def col(r, g, b, a=1): return unreal.LinearColor(r, g, b, a)
def INFO(): return json.load(open(os.path.join(SRC, 'level.json')))
def try_(f, *a):
    try: return f(*a)
    except Exception as e: log('  skipped', e)
def find(n, cls=unreal.StaticMesh):
    d = ROOT + '/Models/' + n
    for p in EAL.list_assets(d, True) if EAL.does_directory_exist(d) else []:
        a = EAL.load_asset(p.split('.')[0])
        if isinstance(a, cls): return a

# ---------- import ----------
def job_import(again=()):
    fs = sorted(f for f in os.listdir(SRC) if f.endswith('.glb'))
    for f in fs:
        n = f[:-4]; cls = unreal.SkeletalMesh if n.startswith('clown') else unreal.StaticMesh
        if find(n, cls) and n not in again: continue
        t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, f); t.destination_path = ROOT + '/Models/' + n; t.automated = True; t.save = True; t.replace_existing = True; AT.import_asset_tasks([t]); yield 3
        for _ in range(1500):
            if find(n, cls): break
            yield 2
        m = find(n, cls); b = m and m.get_bounds(); log('model', n, b and [round(x) for x in (b.origin.x, b.origin.y, b.origin.z, b.box_extent.x, b.box_extent.y, b.box_extent.z)])
    yield 20
    log('clown assets', [type(a).__name__ + ':' + a.get_name() for a in (EAL.load_asset(p.split('.')[0]) for p in EAL.list_assets(ROOT + '/Models/' + CL, True))])
    TC = unreal.TextureCompressionSettings
    for f in sorted(os.listdir(SRC)):
        if f.startswith('t_') and f.endswith('.png'): d, n = '/Tex', 'T_' + f[2:-4]
        elif f.startswith('s_') and f.endswith('.wav'): d, n = '/Snd', 'S_' + f[2:-4]
        else: continue
        if EAL.does_asset_exist(ROOT + d + '/' + n) and n not in again: continue
        t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, f); t.destination_path = ROOT + d; t.destination_name = n; t.automated = True; t.save = True; t.replace_existing = True; AT.import_asset_tasks([t]); yield 2
        x = None
        for _ in range(400):
            x = EAL.load_asset(ROOT + d + '/' + n)
            if x: break
            yield 2
        if d == '/Snd': x.set_editor_property('looping', n[2:] in ('drone', 'musicbox', 'breath', 'genloop', 'chase'))
        elif f.startswith('t_ui'): x.set_editor_property('compression_settings', TC.TC_EDITOR_ICON); x.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI); x.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property('never_stream', True)
        elif f.endswith('_n.png'): x.set_editor_property('compression_settings', TC.TC_NORMALMAP); x.set_editor_property('srgb', False)
        elif f.endswith('_r.png'): x.set_editor_property('compression_settings', TC.TC_MASKS); x.set_editor_property('srgb', False)
        EAL.save_loaded_asset(x)
    p = ROOT + '/Snd/A_Near'
    if not EAL.does_asset_exist(p):
        a = AT.create_asset('A_Near', ROOT + '/Snd', unreal.SoundAttenuation, unreal.SoundAttenuationFactory()); s = a.get_editor_property('attenuation'); s.set_editor_property('falloff_distance', 2200.); s.set_editor_property('attenuation_shape_extents', V(180, 0, 0)); a.set_editor_property('attenuation', s); EAL.save_loaded_asset(a)
    log('textures and sounds in'); yield 10

# ---------- materials ----------
FBM = '''struct F{
 float h(float3 p){p=frac(p*.1031);p+=dot(p,p.zyx+31.32);return frac((p.x+p.y)*p.z);}
 float n(float3 x){float3 i=floor(x),f=frac(x);f=f*f*(3-2*f);
  return lerp(lerp(lerp(h(i),h(i+float3(1,0,0)),f.x),lerp(h(i+float3(0,1,0)),h(i+float3(1,1,0)),f.x),f.y),lerp(lerp(h(i+float3(0,0,1)),h(i+float3(1,0,1)),f.x),lerp(h(i+float3(0,1,1)),h(i+float3(1,1,1)),f.x),f.y),f.z);}
 float b(float3 p,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*n(p);p=p.yzx*2.03+17.1;a*=.5;}return s;}
};F f;float3 q=W/100;
'''
def newmat(name, **k):
    p = ROOT + '/Mat/' + name
    if EAL.does_asset_exist(p): m = EAL.load_asset(p); MEL.delete_all_material_expressions(m)
    else: m = AT.create_asset(name, ROOT + '/Mat', unreal.Material, unreal.MaterialFactoryNew())
    for a, b in k.items(): m.set_editor_property(a, b)
    return m
def ex(m, c, x, y, **k):
    n = MEL.create_material_expression(m, ME(c), x, y)
    for a, b in k.items(): n.set_editor_property(a, b)
    return n
def link(a, ao, b, bi):
    if not MEL.connect_material_expressions(a, ao, b, bi): log('  LINK FAILED', a.get_name(), repr(ao), b.get_name(), bi)
def out(a, ao, p):
    if not MEL.connect_material_property(a, ao, p): log('  OUT FAILED', a.get_name(), ao, p)
def tex(n): return EAL.load_asset(ROOT + '/Tex/T_' + n)
def custom(m, code, ins, o=F3, x=-500, y=0, extra=()):
    n = ex(m, 'Custom', x, y); n.set_editor_property('code', code); n.set_editor_property('output_type', o); L = []
    for i in ins: c = unreal.CustomInput(); c.set_editor_property('input_name', i); L.append(c)
    n.set_editor_property('inputs', L); E = []
    for a, t in extra: c = unreal.CustomOutput(); c.set_editor_property('output_name', a); c.set_editor_property('output_type', t); E.append(c)
    n.set_editor_property('additional_outputs', E)
    for i, (src, so) in ins.items(): link(src, so, n, i)
    return n
def done(m, *use):
    for u in use: MEL.set_material_usage(m, u)
    MEL.recompile_material(m); EAL.save_loaded_asset(m)
TEXD = dict(stripe=(1., 'c*=.92;', .95, 1.), board=(1., '', 1., 1.1), dust=(1., 'c*=.85;', 1., .9), mud=(1., 'c*=.9;r=lerp(r,.10,smoothstep(.56,.66,f.b(q*.45+3,3)));', 1., 1.), plank=(1., 'c*=1.15;', .9, 1.1), wood=(1., '', .9, .9), metal=(1., 'c*=.75;', .85, .9), cloth=(1., '', 1., 1.))
FLAT = dict(red=('float3(.21,.014,.010)', 'float3(.055,.030,.018)', .42, .5, 0), cream=('float3(.46,.39,.26)', 'float3(.13,.09,.05)', .55, .5, 0), brass=('float3(.60,.38,.12)', 'float3(.09,.055,.02)', .34, .52, .85), dark=('float3(.012,.011,.010)', 'float3(.03,.026,.02)', .5, .5, 0), gen=('float3(.040,.115,.088)', 'float3(.12,.045,.018)', .42, .54, .1),
            flesh=('float3(.105,.026,.020)', 'float3(.15,.095,.060)', .30, .48, 0), sinew=('float3(.36,.26,.17)', 'float3(.20,.06,.05)', .30, .5, 0), mirror=('float3(.42,.44,.42)', 'float3(.03,.028,.022)', .05, .56, .95), lens=('float3(.7,.7,.7)', 'float3(.6,.6,.6)', .1, .6, 0))
def thread_mat():
    p = ROOT + '/Mat/MPC_Threads'
    if not EAL.does_asset_exist(p):
        c = AT.create_asset('MPC_Threads', ROOT + '/Mat', unreal.MaterialParameterCollection, unreal.MaterialParameterCollectionFactoryNew()); q = unreal.CollectionScalarParameter(); q.set_editor_property('parameter_name', 'Alarm'); q.set_editor_property('default_value', 0.); c.set_editor_property('scalar_parameters', [q]); EAL.save_loaded_asset(c)
    c = EAL.load_asset(p); m = newmat('M_thread', shading_model=unreal.MaterialShadingModel.MSM_UNLIT); a = ex(m, 'CollectionParameter', -900, 200); a.set_editor_property('collection', c); a.set_editor_property('parameter_name', 'Alarm'); W = ex(m, 'WorldPosition', -900, 0); T = ex(m, 'Time', -900, 400)
    k = custom(m, 'float d=dot(W.xy,float2(.021,.017));float p=pow(.5+.5*sin(d-T*lerp(2.2,16.,A)),6.);return lerp(float3(.05,.62,.50),float3(2.6,.06,.04),A)*(.45+2.6*p);', {'W': (W, ''), 'A': (a, ''), 'T': (T, '')}); out(k, '', MP.MP_EMISSIVE_COLOR); done(m); log('  threads', c.get_name())
def skinmat(model, name, sat, gain):
    T = {}
    for p in EAL.list_assets(ROOT + '/Models/' + model, True):
        a = EAL.load_asset(p.split('.')[0])
        if isinstance(a, unreal.Texture2D):
            for z in ('normal', 'basecolor', 'rm'):
                if a.get_name().lower().endswith(z): T[z] = a
    log('  skin of', model, sorted(T))
    m = newmat(name); m.set_editor_property('used_with_skeletal_mesh', True); b = ex(m, 'TextureSample', -700, 200, texture=T['basecolor']); nm = ex(m, 'TextureSample', -700, 450, texture=T['normal'], sampler_type=ST.SAMPLERTYPE_NORMAL); rm = ex(m, 'TextureSample', -700, 700, texture=T['rm'], sampler_type=ST.SAMPLERTYPE_COLOR if T['rm'].get_editor_property('srgb') else ST.SAMPLERTYPE_LINEAR_COLOR)
    c = custom(m, 'float l=dot(b,float3(.3,.6,.1));return lerp(l.xxx,b,%g)*%g;' % (sat, gain), {'b': (b, 'RGB')}, F3, -400, 200); out(c, '', MP.MP_BASE_COLOR); out(nm, 'RGB', MP.MP_NORMAL); ro = custom(m, 'return clamp(r*.62,.08,1);', {'r': (rm, 'G')}, F1, -400, 700); out(ro, '', MP.MP_ROUGHNESS)
    if model != CL: g = custom(m, 'float k=saturate((b.r-b.g*3.2-b.b*1.2-.16)*7.);return b*k*float3(1.6,.10,.08)*.8;', {'b': (b, 'RGB')}, F3, -400, 1000); out(g, '', MP.MP_EMISSIVE_COLOR)
    done(m)
def job_mats():
    for n, (s, code, rk, nk) in TEXD.items():
        m = newmat('M_' + n); W = ex(m, 'WorldPosition', -1200, -300); uv = ex(m, 'TextureCoordinate', -1500, 0)
        c = ex(m, 'TextureSample', -1100, 0, texture=tex(n + '_c')); nn = ex(m, 'TextureSample', -1100, 250, texture=tex(n + '_n'), sampler_type=ST.SAMPLERTYPE_NORMAL); r = ex(m, 'TextureSample', -1100, 500, texture=tex(n + '_r'), sampler_type=ST.SAMPLERTYPE_MASKS); c2 = ex(m, 'TextureSample', -1100, 750, texture=tex(n + '_c'))
        u2 = ex(m, 'TextureCoordinate', -1500, 750, u_tiling=.37, v_tiling=.37 if n in ('dust', 'mud', 'wood', 'metal', 'cloth') else 1.)
        link(u2, '', c2, 'UVs')
        body = FBM + 'float3 c=C;float r=Rg.x;float big=f.b(q*.55,4),fine=f.b(q*5.,4);' + ('c=lerp(c,C2,smoothstep(.35,.65,f.b(q*.8+7,3))*.7);' if n in ('dust', 'mud', 'wood', 'metal') else '') + 'c*=.62+.72*big;c*=.84+.32*fine;' + ('float lo=smoothstep(.55,.0,q.z+.35*(fine-.5));c*=lerp(1.,float3(.38,.33,.27),lo*.85);r=lerp(r,.95,lo*.5);' if n in ('stripe', 'board') else '') + code + 'Rgh=saturate(r*%g+.10*(fine-.5));Nrm=normalize(float3(Nm.x*%g,-Nm.y*%g,Nm.z));return c;' % (rk, nk, nk)
        k = custom(m, body, {'W': (W, ''), 'C': (c, 'RGB'), 'C2': (c2, 'RGB'), 'Nm': (nn, 'RGB'), 'Rg': (r, 'RGB')}, extra=(('Rgh', F1), ('Nrm', F3))); out(k, 'return', MP.MP_BASE_COLOR); out(k, 'Rgh', MP.MP_ROUGHNESS); out(k, 'Nrm', MP.MP_NORMAL)
        if n == 'metal': out(ex(m, 'Constant', -300, 700, r=.6), '', MP.MP_METALLIC)
        done(m); log('  material', n); yield 2
    for n, (a, b, rg, th, met) in FLAT.items():
        m = newmat('M_' + n, tangent_space_normal=False); W = ex(m, 'WorldPosition', -1200, -300); N = ex(m, 'VertexNormalWS', -1200, 0); fl = n in ('flesh', 'sinew')
        H = '(.6*f.b((%s)*' + ('16.' if fl else '34.') + ',4)+.4*smoothstep(' + '%g,%g' % (th, th + .05) + ',f.b((%s)*7.,4)))'; h = lambda x: H % (x, x)
        body = FBM + 'float w=smoothstep(%g,%g,f.b(q*7.,4));float d=f.b(q*3.,4);float e=.004,h0=%s;float3 g=float3(%s-h0,%s-h0,%s-h0)/e;g-=N*dot(g,N);Nrm=normalize(N-g*%g);Rgh=saturate(lerp(%g,%g,w)+.25*(f.b(q*11.,3)-.45));Met=%g*(1-w);return lerp(%s,%s,w)*(.55+.9*d);' % (th, th + .05, h('q'), h('q+float3(e,0,0)'), h('q+float3(0,e,0)'), h('q+float3(0,0,e)'), .010 if fl else .0035, rg, .22 if fl else .82, met, a, b)
        k = custom(m, body, {'W': (W, ''), 'N': (N, '')}, extra=(('Rgh', F1), ('Nrm', F3), ('Met', F1))); out(k, 'return', MP.MP_BASE_COLOR); out(k, 'Rgh', MP.MP_ROUGHNESS); out(k, 'Nrm', MP.MP_NORMAL); out(k, 'Met', MP.MP_METALLIC); done(m)
    log('  worn paint, brass, flesh'); yield 2
    for i in (1, 2, 3):
        m = newmat('M_poster%d' % i); W = ex(m, 'WorldPosition', -1200, -300); c = ex(m, 'TextureSample', -1100, 0, texture=tex('poster%d_c' % i)); uv = ex(m, 'TextureCoordinate', -1400, 300)
        k = custom(m, FBM + 'float t=smoothstep(.52,.56,f.b(q*3.3,5)+.25*max(abs(Uv.x-.5),abs(Uv.y-.5)));float3 c=C*float3(1.,.86,.62)*.62*(.6+.8*f.b(q*2.,4));Rgh=.78;return lerp(c,float3(.17,.12,.075)*(.6+.8*f.b(q*9.,3)),t);', {'W': (W, ''), 'C': (c, 'RGB'), 'Uv': (uv, '')}, extra=(('Rgh', F1),)); out(k, 'return', MP.MP_BASE_COLOR); out(k, 'Rgh', MP.MP_ROUGHNESS); done(m)
    for n, c, p in (('bulb', (1, .56, .24), 2.5), ('bulbg', (.25, 1, .45), 3), ('glowa', (1, .42, .06), 3.5)):
        m = newmat('M_' + n, shading_model=unreal.MaterialShadingModel.MSM_UNLIT); out(ex(m, 'Constant3Vector', -400, 0, constant=col(c[0] * p, c[1] * p, c[2] * p)), '', MP.MP_EMISSIVE_COLOR); done(m)
    m = newmat('M_balloon', tangent_space_normal=False); W = ex(m, 'WorldPosition', -1200, -300); N = ex(m, 'VertexNormalWS', -1200, 0); Cm = ex(m, 'CameraVectorWS', -1200, 200); O = ex(m, 'ObjectPositionWS', -1200, 400)
    k = custom(m, FBM + 'q=(W-O)/100;float v=abs(f.b(q*7.,3)-.44);float ve=smoothstep(.035,.008,v);float worm=.5+.5*sin(f.b(q*6.+3.,3)*42.);float fr=pow(1-saturate(dot(N,Cm)),2.);Em=lerp(float3(.10,.022,.012)*worm,float3(.20,.02,.02),ve)*(1-fr)*.35;Rgh=.10;return lerp(float3(.30,.045,.035)*(.4+.8*worm),float3(.20,.008,.010),ve);', {'W': (W, ''), 'N': (N, ''), 'Cm': (Cm, ''), 'O': (O, '')}, extra=(('Rgh', F1), ('Em', F3))); out(k, 'return', MP.MP_BASE_COLOR); out(k, 'Rgh', MP.MP_ROUGHNESS); out(k, 'Em', MP.MP_EMISSIVE_COLOR); out(N, '', MP.MP_NORMAL); done(m)
    skinmat(CL, 'M_' + CL, 1.10 if CL == 'clown2' else .9, .72 if CL == 'clown2' else .85); skinmat('clown_spider', 'M_spider', 1.12, .46); skinmat('clown_puppeteer', 'M_pup', 1.12, .50); skinmat('clown_centipede', 'M_centi', 1.12, .62)
    thread_mat()
    if CL == 'clown2':
        m = newmat('M_wormballoon', tangent_space_normal=False); m.set_editor_property('used_with_skeletal_mesh', True); W0 = ex(m, 'PreSkinnedPosition', -1500, -300); W = ex(m, 'VertexInterpolator', -1200, -300); link(W0, '', W, ''); N = ex(m, 'VertexNormalWS', -1200, 0); Cm = ex(m, 'CameraVectorWS', -1200, 200)
        k = custom(m, FBM + 'q=W/100*2.3;float v=abs(f.b(q*7.,3)-.44);float ve=smoothstep(.035,.008,v);float worm=.5+.5*sin(f.b(q*6.+3.,3)*42.);float fr=pow(1-saturate(dot(N,Cm)),2.);Em=lerp(float3(.10,.022,.012)*worm,float3(.20,.02,.02),ve)*(1-fr)*.35;Rgh=.10;return lerp(float3(.30,.045,.035)*(.4+.8*worm),float3(.20,.008,.010),ve);', {'W': (W, ''), 'N': (N, ''), 'Cm': (Cm, '')}, extra=(('Rgh', F1), ('Em', F3))); out(k, 'return', MP.MP_BASE_COLOR); out(k, 'Rgh', MP.MP_ROUGHNESS); out(k, 'Em', MP.MP_EMISSIVE_COLOR); out(N, '', MP.MP_NORMAL); done(m); m = M('cream'); m.set_editor_property('used_with_skeletal_mesh', True); done(m)
    log('  clown skin'); yield 60

# ---------- level ----------
def M(n): return EAL.load_asset(ROOT + '/Mat/M_' + n)
def dress(m):
    for i, s in enumerate(m.get_editor_property('static_materials')):
        k = str(s.get_editor_property('material_slot_name')).replace('S_', '').split('_')[0]; a = EAL.does_asset_exist(ROOT + '/Mat/M_' + k) and M(k)
        if a: m.set_material(i, a)
        else: log('  no material for slot', k)
    bs = m.get_editor_property('body_setup'); bs.set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
    if m.get_num_triangles(0) > 300: ns = m.get_editor_property('nanite_settings'); ns.set_editor_property('enabled', m.get_name() not in ('floors',)); m.set_editor_property('nanite_settings', ns)
    EAL.save_loaded_asset(m)
def P(x, y, z=0): return V(x * 100, -y * 100, z * 100)
NOCOL = ('web', 'thread', 'ctail', 'roofs', 'cocoon', 'bunting', 'bulbs', 'lamp', 'poster_1', 'poster_2', 'poster_3', 'balloon', 'fuse')
def spawn(cls, loc, rot=None, name=None, folder=None):
    a = EAS.spawn_actor_from_class(cls, loc, rot or R())
    if name: a.set_actor_label(name)
    if folder: a.set_folder_path(folder)
    return a
def mesh(n, loc, yaw=0, s=1, name=None, folder='Props', tag=None, movable=False):
    a = spawn(unreal.StaticMeshActor, loc, R(0, yaw), name or n, folder); c = a.static_mesh_component
    if movable: c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(find(n)); a.set_actor_scale3d(V(s, s, s))
    if n in NOCOL: c.set_collision_profile_name('NoCollision'); c.set_editor_property('can_ever_affect_navigation', False)
    if tag: a.set_editor_property('tags', [tag])
    return a
def light(loc, c, i, rad, name, shadow=False, cls=unreal.PointLight, rot=None, src=4, vol=1., tag=None):
    a = spawn(cls, loc, rot, name, 'Lights'); l = a.get_component_by_class(unreal.LocalLightComponent) if cls is not unreal.DirectionalLight else a.get_component_by_class(unreal.DirectionalLightComponent)
    l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property('light_color', col(*c).to_rgbe() if hasattr(col(*c), 'to_rgbe') else unreal.Color(int(c[2] * 255), int(c[1] * 255), int(c[0] * 255), 255)); l.set_editor_property('cast_shadows', shadow); l.set_editor_property('volumetric_scattering_intensity', vol)
    if cls is not unreal.DirectionalLight: l.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS); l.set_editor_property('attenuation_radius', rad); l.set_editor_property('source_radius', src)
    l.set_editor_property('intensity', i)
    if tag: a.set_editor_property('tags', [tag])
    return a
COL = dict(warm=(1, .55, .25), green=(.28, 1., .48), red=(1, .10, .06), purple=(.62, .22, 1))
def glow(c):
    n = 'M_glow_' + c; k = COL[c]
    if not EAL.does_asset_exist(ROOT + '/Mat/' + n): m = newmat(n, shading_model=unreal.MaterialShadingModel.MSM_UNLIT); out(ex(m, 'Constant3Vector', -400, 0, constant=col(k[0] * 5, k[1] * 5, k[2] * 5)), '', MP.MP_EMISSIVE_COLOR); done(m)
    return EAL.load_asset(ROOT + '/Mat/' + n)
def job_level():
    I = INFO()
    for a in EAS.get_all_level_actors():
        if not isinstance(a, unreal.WorldSettings): EAS.destroy_actor(a)
    yield 5
    for n in {p['m'] for p in I['place']} | {'gateleaf', 'fuse', 'balloon', 'lamp', 'torch'}: dress(find(n)); yield 1
    for i, p in enumerate(I['place']): mesh(p['m'], P(p['x'], p['y'], p['z']), -p['yaw'], p['s'] * (.68 if p['m'] == 'cocoon' and p['z'] < 4 else 1), '%s_%d' % (p['m'], i), 'Building' if p['m'] in ('walls', 'floors', 'roofs') else 'Props', 'Hide' if p['m'] == 'wardrobe' else 'Gen' if p['m'] == 'generator' else None)
    yield 5
    # the gate: two leaves that swing
    mesh('gateleaf', P(-1.45, 13.0), 90, 1, 'GateL', 'Gate', 'GateL', True); mesh('gateleaf', P(1.45, 13.0), -90, 1, 'GateR', 'Gate', 'GateR', True).set_actor_scale3d(V(1, 1, 1))
    for i, (x, y, z) in enumerate(I['fuses']):
        a = mesh('fuse', P(x, y, z), i * 40, 1.5, 'Fuse_%d' % i, 'Goals', 'Fuse', True)
    dress(find('thread')); n = 0
    for i, (x0, y0, x1, y1) in enumerate(I['threads']):
        L = math.hypot(x1 - x0, y1 - y0); a = mesh('thread', P(x0, y0, .03), -math.degrees(math.atan2(y1 - y0, x1 - x0)), 1, 'Thread_%d' % i, 'Threads', None, False); a.set_actor_scale3d(V(L, 1, 1)); a.static_mesh_component.set_editor_property('cast_shadow', False); K = max(2, int(L / .35))
        for j in range(K + 1): t = spawn(unreal.TargetPoint, P(x0 + (x1 - x0) * j / K, y0 + (y1 - y0) * j / K, .9), None, 'Feel_%d_%d' % (i, j), 'Threads'); t.set_editor_property('tags', ['Feel']); n += 1
    log('  threads', len(I['threads']), 'feeling points', n)
    for i, (x, y) in enumerate(I['nodes']): a = spawn(unreal.TargetPoint, P(x, y, .5), None, 'Node_%d' % i, 'AI'); a.set_editor_property('tags', ['Node'])
    a = spawn(unreal.TargetPoint, P(*I['gate'], .5), None, 'GatePoint', 'AI'); a.set_editor_property('tags', ['GateP'])
    spawn(unreal.PlayerStart, P(I['start'][0], I['start'][1], 1.0), R(0, 60), 'Start', 'AI')
    for i, (x, y, c) in enumerate(I['lamps']):
        mesh('lamp', P(x, y, 3.35), 0, 1, 'Lamp_%d' % i, 'Lights').static_mesh_component.set_material([str(z.get_editor_property('material_slot_name')) for z in find('lamp').get_editor_property('static_materials')].index('S_bulbg'), glow(c)); light(P(x, y, 2.85), COL[c], 8 if c == 'warm' else 9, 1100, 'LampLight_%d' % i, src=6, vol=1.6)
    light(P(0, 0, 7.8), (.45, .62, .75), 260, 1500, 'RingBeam', True, unreal.SpotLight, R(-90), 10, 2.5); a = EAS.get_all_level_actors()[-1]
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == 'RingBeam': l = a.get_component_by_class(unreal.SpotLightComponent); l.set_editor_property('outer_cone_angle', 30.); l.set_editor_property('inner_cone_angle', 8.)
    light(P(0, 16, 3), (.35, .5, 1), 14, 900, 'Moon', src=30); light(P(2.4, 12.3, 2.6), (1, .05, .03), 5, 500, 'GateRed', tag='GateRed'); light(P(-21, 5.8, 1.5), COL['warm'], 5, 500, 'Dresser')
    s = spawn(unreal.SkyLight, V(0, 0, 900), None, 'Sky', 'Lights'); c = s.get_component_by_class(unreal.SkyLightComponent); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('source_type', unreal.SkyLightSourceType.SLS_SPECIFIED_CUBEMAP); c.set_editor_property('cubemap', EAL.load_asset('/Engine/EngineResources/GrayLightTextureCube') or EAL.load_asset('/Engine/MapTemplates/Sky/DaylightAmbientCubemap')); c.set_editor_property('intensity', .06); c.set_editor_property('light_color', unreal.Color(255, 190, 150, 255)); c.set_editor_property('cast_shadows', False)
    g = spawn(unreal.ExponentialHeightFog, V(0, 0, 0), None, 'Fog', 'Lights'); c = g.get_component_by_class(unreal.ExponentialHeightFogComponent)
    for a, b in (('fog_density', .035), ('fog_height_falloff', .12), ('enable_volumetric_fog', True), ('volumetric_fog_scattering_distribution', .35), ('volumetric_fog_extinction_scale', 1.3), ('volumetric_fog_distance', 3500.)): try_(c.set_editor_property, a, b)
    p = spawn(unreal.PostProcessVolume, V(0, 0, 0), None, 'Look', 'Lights'); p.set_editor_property('unbound', True); s = p.get_editor_property('settings')
    for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_apply_physical_camera_exposure=False, auto_exposure_bias=2.9, vignette_intensity=.55, film_grain_intensity=.28, motion_blur_amount=0., bloom_intensity=.6, scene_fringe_intensity=.25, color_saturation=unreal.Vector4(1, 1, 1, .92), color_contrast=unreal.Vector4(1, 1, 1, 1.05), lumen_scene_detail=1., ambient_occlusion_intensity=.6).items(): try_(s.set_editor_property, 'override_' + k, True); try_(s.set_editor_property, k, v)
    p.set_editor_property('settings', s)
    if EAL.does_asset_exist(ROOT + '/BP_Clown'): put_clown(I); put_spider(I); put_pup(I); put_centi(I)
    navbox(); con('RebuildNavigation'); yield 300
    log('level built', len(EAS.get_all_level_actors()), 'saved', LES.save_current_level()); yield 10
def put_clown(I):
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == 'BalloonClown': EAS.destroy_actor(a)
    a = EAS.spawn_actor_from_class(BL.generated_class(EAL.load_asset(ROOT + '/BP_Clown')), P(*I['clown'], 1.25), R(0, 180)); a.set_actor_label('BalloonClown')

def put_spider(I):
    if not EAL.does_asset_exist(ROOT + '/BP_Spider'): return
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == 'SkullSpider': EAS.destroy_actor(a)
    a = EAS.spawn_actor_from_class(BL.generated_class(EAL.load_asset(ROOT + '/BP_Spider')), P(*I['spider'], 1.0), R(0, 0)); a.set_actor_label('SkullSpider')

def put_pup(I):
    if not EAL.does_asset_exist(ROOT + '/BP_Puppeteer'): return
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == 'Puppeteer': EAS.destroy_actor(a)
    a = EAS.spawn_actor_from_class(BL.generated_class(EAL.load_asset(ROOT + '/BP_Puppeteer')), P(*I['pup'], 1.05), R(0, 180)); a.set_actor_label('Puppeteer')

CS_, SEGN, SEGL, CSTART = 2.35, 11, 37.2, (-5.5, -11.0)
def put_centi(I):
    """the centipede and its tail wait, invisible, in the dark south corridor until the generator starts"""
    if not EAL.does_asset_exist(ROOT + '/BP_Centipede'): return
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() == 'Centipede' or a.get_actor_label().startswith('CentiTail'): EAS.destroy_actor(a)
    a = EAS.spawn_actor_from_class(BL.generated_class(EAL.load_asset(ROOT + '/BP_Centipede')), P(*CSTART, 1.05), R(0, 0)); a.set_actor_label('Centipede'); a.set_editor_property('hidden', True); a.set_folder_path('Centipede')
    sm = find('clown_cseg', unreal.SkeletalMesh); w = [EAL.load_asset(p.split('.')[0]) for p in EAL.list_assets(ROOT + '/Models/clown_cseg', True)]; w = [x for x in w if isinstance(x, unreal.AnimSequence)][0]; o = P(*CSTART, .03) + V(-43.5, -40.6, 0)
    for i in range(SEGN):
        a = EAS.spawn_actor_from_class(unreal.SkeletalMeshActor, o + V(-SEGL * (i + .5), 0, 0), R(0, 0)); a.set_actor_label('CentiTail_%d' % i); a.set_folder_path('Centipede'); a.set_actor_scale3d(V(CS_, CS_, CS_)); a.set_editor_property('tags', ['Seg%d' % i]); a.set_editor_property('hidden', True); a.set_actor_enable_collision(False)
        c = a.skeletal_mesh_component; c.set_editor_property('skeletal_mesh_asset', sm); c.set_editor_property('override_materials', [M('centi')]); c.set_collision_profile_name('NoCollision'); c.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE); d = unreal.SingleAnimationPlayData(); L = w.get_play_length()
        for k, v in dict(anim_to_play=w, saved_looping=True, saved_playing=True, saved_position=(i * .37 % 1.) * L, saved_play_rate=1.).items(): d.set_editor_property(k, v)
        c.set_editor_property('animation_data', d); try_(c.set_editor_property, 'bounds_scale', 1.5)
    a = mesh('ctail', o + V(-SEGL * SEGN, 0, 0), 0, CS_, 'CentiTail_end', 'Centipede', None, True); a.set_editor_property('tags', ['Seg%d' % SEGN]); a.set_editor_property('hidden', True); a.static_mesh_component.set_editor_property('override_materials', [M('centi')]); a.static_mesh_component.set_collision_profile_name('NoCollision'); a.set_actor_enable_collision(False); log('  centipede placed with', SEGN, 'tail pieces')

# ---------- Blueprints ----------
def parts(bp, want):
    """add components once: want = [(name, class, parent name or None)]"""
    sd = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); FL = unreal.SubobjectDataBlueprintFunctionLibrary; res = {}
    def scan():
        d = {}
        for h in sd.k2_gather_subobject_data_for_blueprint(bp):
            q = sd.k2_find_subobject_data_from_handle(h); o = FL.get_object(q); d[str(FL.get_variable_name(q))] = (h, o)
        return d
    for n, cls, par in want:
        d = scan(); 
        if n not in d:
            ph = d[par][0] if par else sd.k2_gather_subobject_data_for_blueprint(bp)[0]
            h, why = sd.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=ph, new_class=cls, blueprint_context=bp)); 
            if not sd.rename_subobject(h, unreal.Text(n)): log('  rename failed', n, why)
    d = scan(); log('  parts', list(d)); return {k: v[1] for k, v in d.items()}
def fresh(name, parent):
    p = ROOT + '/' + name
    if not EAL.does_asset_exist(p): BL.create_blueprint_asset_with_parent(p, parent)
    return EAL.load_asset(p)
def cdo(name): return unreal.get_default_object(BL.generated_class(EAL.load_asset(ROOT + '/' + name)))
def skin_():
    if CL != 'clown2': return [M('clown')]
    L = []
    for x in find(CL, unreal.SkeletalMesh).get_editor_property('materials'):
        n = str(x.get_editor_property('material_slot_name')); L.append(M('wormballoon') if 'balloon' in n else M('cream') if 'cream' in n else M(CL))
    log('  skin parts', [a.get_name() for a in L]); return L
def job_clownmat():
    global TEXD, FLAT; TEXD = {}; FLAT = {'cream': FLAT['cream']}
    for _ in job_mats(): yield _
def job_bps():
    # player
    bp = fresh('BP_Player', unreal.Character); q = parts(bp, [('Cam', unreal.CameraComponent, None), ('Torch', unreal.SpotLightComponent, 'Cam'), ('Fill', unreal.PointLightComponent, 'Cam')]); BL.compile_blueprint(bp); yield 5
    c = q['Cam']; c.set_editor_property('relative_location', V(0, 0, 72)); c.set_editor_property('field_of_view', 82.); c.set_editor_property('use_pawn_control_rotation', True)
    t = q['Torch']; t.set_editor_property('relative_location', V(6, 16, -18)); t.set_editor_property('relative_rotation', R(1.5, -2)); t.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    for a, b in (('intensity', 60.), ('attenuation_radius', 2600.), ('outer_cone_angle', 27.), ('inner_cone_angle', 9.), ('source_radius', 2.), ('volumetric_scattering_intensity', .55), ('cast_shadows', True), ('light_color', unreal.Color(196, 226, 255, 255))): t.set_editor_property(a, b)
    t = q['Fill']; t.set_editor_property('component_tags', ['Glow']); t.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
    for a, b in (('intensity', .22), ('attenuation_radius', 500.), ('cast_shadows', False), ('source_radius', 20.), ('volumetric_scattering_intensity', 0.)): t.set_editor_property(a, b)
    d = cdo('BP_Player'); d.capsule_component.set_capsule_size(32., 88.); mv = d.character_movement; mv.set_editor_property('max_walk_speed', 230.); mv.set_editor_property('max_acceleration', 1400.); mv.set_editor_property('braking_deceleration_walking', 1400.); d.mesh.set_editor_property('can_ever_affect_navigation', False)
    BL.compile_blueprint(bp); EAL.save_asset(ROOT + '/BP_Player', False)
    # clown
    bp = fresh('BP_Clown', unreal.Character); q = parts(bp, [('Balloon', unreal.StaticMeshComponent, None)]); BL.compile_blueprint(bp); yield 5
    b = q['Balloon']; b.set_editor_property('static_mesh', None if CL == 'clown2' else find('balloon')); b.set_editor_property('relative_location', V(-20, 62, 190)); b.set_collision_profile_name('NoCollision')
    d = cdo('BP_Clown'); d.capsule_component.set_capsule_size(34., 98.); k = d.mesh; k.set_editor_property('skeletal_mesh_asset', find(CL, unreal.SkeletalMesh)); k.set_editor_property('relative_location', V(0, 0, -99)); k.set_editor_property('relative_scale3d', V(KS_, KS_, KS_)); k.set_editor_property('override_materials', skin_()); k.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE); try_(k.set_editor_property, 'bounds_scale', 1.6)
    mv = d.character_movement; mv.set_editor_property('can_walk_off_ledges', True); mv.set_editor_property('orient_rotation_to_movement', True); mv.set_editor_property('rotation_rate', R(0, 260)); mv.set_editor_property('max_walk_speed', 160.); mv.set_editor_property('max_acceleration', 900.); d.set_editor_property('use_controller_rotation_yaw', False); d.set_editor_property('auto_possess_ai', unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED); d.set_editor_property('ai_controller_class', unreal.AIController); d.set_editor_property('tags', ['Clown'])
    BL.compile_blueprint(bp); EAL.save_asset(ROOT + '/BP_Clown', False); log('player and clown made'); yield 5
    bp = fresh('BP_Spider', unreal.Character); BL.compile_blueprint(bp); d = cdo('BP_Spider'); k = d.mesh; sm = find('clown_spider', unreal.SkeletalMesh)
    d.capsule_component.set_capsule_size(34., 98.); d.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
    k.set_editor_property('skeletal_mesh_asset', sm); k.set_editor_property('relative_location', V(0, 0, -99)); k.set_editor_property('relative_scale3d', V(2.3, 2.3, 2.3)); k.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE); try_(k.set_editor_property, 'bounds_scale', 5.)
    k.set_editor_property('override_materials', [M('wormballoon') if 'worm' in str(x.get_editor_property('material_slot_name')) else M('spider') for x in sm.get_editor_property('materials')])
    mv = d.character_movement; mv.set_editor_property('orient_rotation_to_movement', True); mv.set_editor_property('rotation_rate', R(0, 300)); mv.set_editor_property('max_acceleration', 1600.); d.set_editor_property('use_controller_rotation_yaw', False); d.set_editor_property('auto_possess_ai', unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED); d.set_editor_property('ai_controller_class', unreal.AIController); d.set_editor_property('tags', ['Spider'])
    BL.compile_blueprint(bp); EAL.save_asset(ROOT + '/BP_Spider', False); log('spider made'); yield 5
    bp = fresh('BP_Puppeteer', unreal.Character); BL.compile_blueprint(bp); d = cdo('BP_Puppeteer'); k = d.mesh; sm = find('clown_puppeteer', unreal.SkeletalMesh); d.capsule_component.set_capsule_size(38., 98.); d.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
    k.set_editor_property('skeletal_mesh_asset', sm); k.set_editor_property('relative_location', V(0, 0, -100)); k.set_editor_property('relative_scale3d', V(2.45, 2.45, 2.45)); k.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE); try_(k.set_editor_property, 'bounds_scale', 2.); k.set_editor_property('override_materials', [M('pup')])
    mv = d.character_movement; mv.set_editor_property('orient_rotation_to_movement', True); mv.set_editor_property('rotation_rate', R(0, 200)); mv.set_editor_property('max_acceleration', 900.); d.set_editor_property('use_controller_rotation_yaw', False); d.set_editor_property('auto_possess_ai', unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED); d.set_editor_property('ai_controller_class', unreal.AIController); d.set_editor_property('tags', ['Pup'])
    BL.compile_blueprint(bp); EAL.save_asset(ROOT + '/BP_Puppeteer', False); log('puppeteer made'); yield 5
    bp = fresh('BP_Centipede', unreal.Character); BL.compile_blueprint(bp); d = cdo('BP_Centipede'); k = d.mesh; sm = find('clown_centipede', unreal.SkeletalMesh); d.capsule_component.set_capsule_size(36., 98.); d.capsule_component.set_collision_response_to_channel(unreal.CollisionChannel.ECC_PAWN, unreal.CollisionResponseType.ECR_IGNORE)
    k.set_editor_property('skeletal_mesh_asset', sm); k.set_editor_property('relative_location', V(0, 0, -100)); k.set_editor_property('relative_scale3d', V(CS_, CS_, CS_)); k.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_SINGLE_NODE); try_(k.set_editor_property, 'bounds_scale', 2.); k.set_editor_property('override_materials', [M('centi')])
    mv = d.character_movement; mv.set_editor_property('orient_rotation_to_movement', True); mv.set_editor_property('rotation_rate', R(0, 330)); mv.set_editor_property('max_acceleration', 2200.); d.set_editor_property('use_controller_rotation_yaw', False); d.set_editor_property('auto_possess_ai', unreal.AutoPossessAI.PLACED_IN_WORLD_OR_SPAWNED); d.set_editor_property('ai_controller_class', unreal.AIController); d.set_editor_property('tags', ['Centi'])
    BL.compile_blueprint(bp); EAL.save_asset(ROOT + '/BP_Centipede', False); log('centipede made'); yield 5
    for _ in job_brain(): yield _
    g = fresh('BP_TentMode', unreal.GameModeBase); d = cdo('BP_TentMode'); d.set_editor_property('default_pawn_class', BL.generated_class(EAL.load_asset(ROOT + '/BP_Player'))); d.set_editor_property('hud_class', BL.generated_class(EAL.load_asset(ROOT + '/BP_TentDirector'))); BL.compile_blueprint(g); EAL.save_asset(ROOT + '/BP_TentMode', False)
    put_clown(INFO()); put_spider(INFO()); put_pup(INFO()); put_centi(INFO()); put_extras(INFO()); LES.save_current_level(); log('game mode ready'); yield 5

def sanim(n, model='clown_spider'):
    for p in EAL.list_assets(ROOT + '/Models/' + model, True):
        a = EAL.load_asset(p.split('.')[0])
        if isinstance(a, unreal.AnimSequence) and a.get_name() == model + n: return a.get_path_name()
    log('  no movement called', model, n)
def anim(n):
    for p in EAL.list_assets(ROOT + '/Models/' + CL, True):
        a = EAL.load_asset(p.split('.')[0])
        if isinstance(a, unreal.AnimSequence) and (a.get_name() == n or a.get_name() == CL + n): return a.get_path_name()
    log('  no movement called', n)
def tick_paused(bp):
    d = unreal.get_default_object(BL.generated_class(bp)); t = d.get_editor_property('primary_actor_tick'); t.set_editor_property('tick_even_when_paused', True); d.set_editor_property('primary_actor_tick', t); log('  keeps running while paused:', d.get_editor_property('primary_actor_tick').get_editor_property('tick_even_when_paused'))
def mem():
    try:
        import ctypes as C
        class S(C.Structure): _fields_ = [('l', C.c_ulong), ('load', C.c_ulong)] + [(n, C.c_ulonglong) for n in ('tp', 'ap', 'tpf', 'apf', 'tv', 'av', 'x')]
        class Q(C.Structure): _fields_ = [('cb', C.c_ulong), ('pf', C.c_ulong)] + [(n, C.c_size_t) for n in ('pw', 'ws', 'a', 'b', 'c', 'd', 'pagefile', 'peak')]
        m_ = S(); m_.l = C.sizeof(S); C.windll.kernel32.GlobalMemoryStatusEx(C.byref(m_)); q_ = Q(); q_.cb = C.sizeof(Q); k_ = C.windll.kernel32; k_.GetCurrentProcess.restype = C.c_void_p; f_ = k_.K32GetProcessMemoryInfo; f_.argtypes = [C.c_void_p, C.c_void_p, C.c_ulong]; f_(k_.GetCurrentProcess(), C.byref(q_), q_.cb)
        return 'memory: Unreal %.1f GB (peak %.1f), PC free RAM %.1f of %.1f GB' % (q_.pagefile / 2**30, q_.peak / 2**30, m_.ap / 2**30, m_.tp / 2**30)
    except Exception as e: return 'memory ? %s' % e
def job_done():
    open(os.path.join(OUT, '..', 'jobs.json'), 'w').write('{"id": 0, "jobs": []}'); log('finished: ready to play'); yield 1
def job_mem(): log(mem()); yield 1
def job_onlyone():
    """if this project is open twice, the older window closes itself"""
    import ctypes as C, glob
    k_ = C.windll.kernel32; k_.GetCurrentProcess.restype = C.c_void_p; t_ = [C.c_ulonglong() for _ in range(4)]; k_.GetProcessTimes(C.c_void_p(k_.GetCurrentProcess()), *[C.byref(x) for x in t_]); me_ = t_[0].value; d_ = os.path.join(OUT, '..', 'Saved'); open(os.path.join(d_, 'open_%d.txt' % os.getpid()), 'w').write(str(me_))
    t0 = time.time()
    while time.time() - t0 < 25: yield 5
    L = [int(open(f).read()) for f in glob.glob(os.path.join(d_, 'open_*.txt')) if time.time() - os.path.getmtime(f) < 60]; log('windows open:', len(L), 'this one is', 'the newest' if me_ == max(L) else 'older, closing')
    if me_ != max(L): yield 10; unreal.SystemLibrary.quit_editor()
    yield 5
MENU_D = .082; MENU_Y = {1: .545, 2: .40, 3: .46, 4: .40}
SETS = [('Diff', 2, 1), ('Bri', 8, 4), ('Vol', 10, 8), ('Mou', 10, 5), ('Bob', 1, 1)]   # setting, highest value, normal value
def job_brain():
    """The director: player controls, goals, the clown's hunting, and everything written on screen. An ordinary Blueprint that can be opened and changed by hand."""
    path = ROOT + '/BP_TentDirector'; old = EAL.does_asset_exist(path)
    if old: bp = EAL.load_asset(path)
    else: bp = BL.create_blueprint_asset_with_parent(path, unreal.HUD)
    G = BL.find_event_graph(bp); g = unreal.BlueprintGraphEditor.get_graph_editor(G); Pin = unreal.BlueprintGraphPin; bad = []
    if old:
        # empty it and compile it empty first: otherwise every small change queues a copy of the whole old logic in memory
        L_ = list(g.list_all_nodes())
        for i_ in range(0, len(L_), 60): g.remove_nodes(L_[i_:i_ + 60]); yield 2
        BL.compile_blueprint(bp); EAL.save_asset(path, False); unreal.SystemLibrary.collect_garbage(); yield 30; log('  emptied', mem())
    KM, KS, GP, EN, AI = '/Script/Engine.KismetMathLibrary', '/Script/Engine.KismetSystemLibrary', '/Script/Engine.GameplayStatics', '/Script/Engine.', '/Script/AIModule.'
    def pin(n, k): return BL.find_self_pin(n) if k == 'self' else BL.find_input_pin(n, k)
    def fill(n, kv):
        for k, x in sorted(kv.items(), key=lambda z: not isinstance(z[1], Pin)):
            q = pin(n, k); ok = q and (x.try_create_connection(q) if isinstance(x, Pin) else q.set_pin_value(str(x)))
            if not ok: bad.append((names.get(n.get_name(), n.get_name()).split('/')[-1], k, 'NO PIN; has ' + ','.join(str(z.get_name()) if hasattr(z, 'get_name') else str(z) for z in BL.list_input_pins(n))[:200] if not q else str(x)[:40]))
    names = {}
    def fn(p, **kv):
        n = None
        for z in (p, p[::-1].replace('.', ':', 1)[::-1]):
            try: n = g.add_call_function_node(z)
            except Exception: pass
            if n: break
        if not n: raise Exception('no function ' + p)
        names[n.get_name()] = p; fill(n, kv); return n
    res = lambda n, k='ReturnValue': BL.find_output_pin(n, k)
    m = lambda f, **kv: res(fn(KM + '.' + f, **kv)); isP = lambda x: isinstance(x, Pin)
    def two(f, a, b, comm=False):
        if comm and not isP(a): a, b = b, a
        return m(f, A=a, B=b)
    add = lambda a, b: two('Add_DoubleDouble', a, b, True); sub = lambda a, b: two('Subtract_DoubleDouble', a, b); mul = lambda a, b: two('Multiply_DoubleDouble', a, b, True); lt = lambda a, b: two('Less_DoubleDouble', a, b); gt = lambda a, b: two('Greater_DoubleDouble', a, b)
    def AND(*a):
        r = a[0]
        for b in a[1:]: r = m('BooleanAND', A=r, B=b)
        return r
    def OR(*a):
        r = a[0]
        for b in a[1:]: r = m('BooleanOR', A=r, B=b)
        return r
    NOT = lambda a: m('Not_PreBool', A=a); sel = lambda c, a, b: m('SelectFloat', A=a, B=b, bPickA=c); clamp = lambda x, a, b: m('FClamp', Value=x, Min=a, Max=b); eqi = lambda a, b: m('EqualEqual_IntInt', A=a, B=b); vadd = lambda a, b: m('Add_VectorVector', A=a, B=b); vsub = lambda a, b: m('Subtract_VectorVector', A=a, B=b); vmul = lambda a, f: m('Multiply_VectorVector', A=a, B=m('MakeVector', X=f, Y=f, Z=f))
    cur = {'p': []}
    def do(n, then=None):
        e = BL.find_execute_pin(n)
        for q in cur['p']:
            if not q.try_create_connection(e): bad.append(('exec', names.get(n.get_name(), n.get_name())))
        cur['p'] = [then or BL.find_then_pin(n)]; return n
    def when(c, a, b=None):
        br = g.add_branch_node(); fill(br, {'Condition': c}); do(br, BL.find_then_pin(br)); el = BL.find_else_pin(br) if hasattr(BL, 'find_else_pin') else BL.find_output_pin(br, 'else'); a(); e1 = cur['p']; cur['p'] = [el]
        if b: b()
        cur['p'] = e1 + cur['p']
    B_ = BL.get_basic_type_by_name; real, bl, it = B_('real'), B_('bool'), B_('int'); vec = BL.get_struct_type(unreal.Vector.static_struct()); act = BL.get_object_reference_type(unreal.Actor); chrt = BL.get_object_reference_type(unreal.Character); ac = BL.get_object_reference_type(unreal.AudioComponent)
    VARS = dict(Boot=bl, Menu=it, Sel=it, FKey=it, FStart=bl, MX=real, MY=real, PlayT=real, Who=it, WinS=it, AmbT=real, Hint=bl, **{q[0]: it for q in SETS}, **{'Fl%d' % i: act for i in range(4)}, State=it, Fuses=it, Anim=it, Hiding=bl, GenOn=bl, TorchOn=bl, SawHide=bl, See=bl, FE=bl, FSpace=bl, FShift=bl, Tense=bl, T=real, SeeT=real, LostT=real, Rep=real, Stam=real, Breath=real, StepD=real, CStep=real, Voice=real, Over=real, GateT=real, HeartT=real, MsgT=real, Dist=real, Goal=vec, Last=vec, Back=vec, Clown=act, Box=act, Spider=act, Killer=act, SS=it, SAnim=it, ST=real, SRep=real, SStep=real, SD=real, SFlat=real, KDist=real, KZ=real, SHome=vec, SSaw=bl, SIn=bl, Pup=act, PS=it, PAnim=it, PT=real, PRep=real, PD=real, PFlat=real, PStep=real, PCool=real, Alarm=real, PHome=vec, PGoal=vec, PTouch=bl, PHint=bl, Stk=real, StkT=real, StkP=vec, Cen=act, CS=it, CAnim=it, CT=real, CRep=real, CD=real, CStp=real, CRoar=real, CJ=vec, CDir=vec, **{'Seg%d' % i: act for i in range(SEGN + 1)}, Chase=ac, Music=ac, Wheeze=ac, Eng=ac)
    have = [str(x) for x in BL.list_member_variable_names(bp)] if hasattr(BL, 'list_member_variable_names') else []
    for n, t in VARS.items():
        if n not in have: BL.add_member_variable(bp, n, t)
    if 'Msg' not in have: BL.add_member_variable(bp, 'Msg', B_('string'))
    for n in ('FE', 'FSpace', 'FShift', 'State', 'Fuses', 'Hiding', 'GenOn', 'Over', 'Stam', 'Breath', 'SeeT', 'LostT', 'Dist', 'T', 'Goal', 'See', 'TorchOn', 'GateT', 'Anim', 'SS', 'ST', 'SD', 'SFlat', 'SIn', 'SAnim', 'SSaw', 'PS', 'PT', 'PD', 'PFlat', 'PTouch', 'Alarm', 'PGoal', 'PCool', 'CS', 'CT', 'CD', 'Menu', 'Sel', 'FKey', 'FStart', 'WinS', 'PlayT', 'Diff', 'Bri', 'Vol', 'Mou', 'Bob'): BL.set_blueprint_variable_instance_editable(bp, n, True)
    BL.compile_blueprint(bp)
    get = lambda n: BL.find_output_pin(g.add_get_member_variable_node(n), n)
    def put(n, x): s = g.add_set_member_variable_node(n); fill(s, {n: x}); return do(s)
    ev = lambda n: g.find_event_node(n) or BL.add_event_override(bp, n, unreal.IntPoint(0, 0))
    snd = lambda n: ROOT + '/Snd/S_%s.S_%s' % (n, n)
    s2d = lambda n, v=1., p=1.: do(fn(GP + '.PlaySound2D', Sound=snd(n), VolumeMultiplier=v, PitchMultiplier=p)); s3d = lambda n, loc, v=1., p=1.: do(fn(GP + '.PlaySoundAtLocation', Sound=snd(n), Location=loc, VolumeMultiplier=v, PitchMultiplier=p, AttenuationSettings=ROOT + '/Snd/A_Near.A_Near'))
    I2D = lambda x: m('Conv_IntToDouble', InInt=x); D3 = lambda e, n, h: sel(eqi(get('Diff'), 0), e, sel(eqi(get('Diff'), 1), n, h))   # easy, normal, hard
    say = lambda s, t=4.: (put('Msg', s), put('MsgT', t))
    # ---- start
    cur['p'] = [BL.find_then_pin(ev('ReceiveBeginPlay'))]
    for c in ('sg.GlobalIlluminationQuality 2', 'sg.ReflectionQuality 1', 'sg.ShadowQuality 2', 'sg.PostProcessQuality 2', 'sg.EffectsQuality 2', 'sg.TextureQuality 3', 'sg.ShadingQuality 2', 'r.ScreenPercentage 62', 'r.VSync 1'): do(fn(KS + '.ExecuteConsoleCommand', Command=c))
    put('TorchOn', 'true'); put('T', 18.); put('Stam', 1.); put('Breath', 1.); put('Voice', 9.); s2d('drone', .55)
    for n, f, v in (('Wheeze', 'breath', .001), ('Music', 'musicbox', .001), ('Eng', 'genloop', .001), ('Chase', 'chase', .001)): q = do(fn(GP + '.SpawnSound2D', Sound=snd(f), VolumeMultiplier=v, bPersistAcrossLevelTransition='false', bAutoDestroy='false')); put(n, res(q))
    # ---- every frame
    e = ev('ReceiveTick'); dt = BL.find_output_pin(e, 'DeltaSeconds'); cur['p'] = [BL.find_then_pin(e)]
    pc = res(fn(GP + '.GetPlayerController', PlayerIndex=0)); me = res(fn(GP + '.GetPlayerCharacter', PlayerIndex=0)); A = lambda f, who, **k: res(fn(EN + 'Actor.' + f, self=who, **k)); loc = lambda who: res(fn(EN + 'Actor.K2_GetActorLocation', self=who))
    key = lambda k: res(fn(EN + 'PlayerController.IsInputKeyDown', self=pc, Key=k)); hit = lambda k: res(fn(EN + 'PlayerController.WasInputKeyJustPressed', self=pc, Key=k)); clown = get('Clown'); comp = lambda who, c: res(fn(EN + 'Actor.GetComponentByClass', self=who, ComponentClass='/Script/Engine.' + c)); mym = comp(me, 'CharacterMovementComponent'); hism = comp(clown, 'CharacterMovementComponent'); skin = comp(clown, 'SkeletalMeshComponent'); cam = comp(me, 'CameraComponent')
    speed = lambda who: m('VSizeXY', A=A('GetVelocity', who)); fwd = lambda who: A('GetActorForwardVector', who)
    def near(tag, origin): # nearest actor with a tag
        q = do(fn(GP + '.GetAllActorsWithTag', Tag=tag)); n = fn(GP + '.FindNearestActor', Origin=origin, ActorsToCheck=res(q, 'OutActors')); return res(n), res(n, 'Distance')
    val = lambda x: res(fn(KS + '.IsValid', Object=x))
    def find_clown():
        q = do(fn(GP + '.GetActorOfClass', ActorClass=ROOT + '/BP_Clown.BP_Clown_C'))
        put('Clown', res(q)); put('Goal', loc(get('Clown')))
    when(NOT(val(clown)), find_clown)
    spd = get('Spider'); skin2 = comp(spd, 'SkeletalMeshComponent')
    def find_spider(): q, _ = near('Spider', '0,0,0') if 0 else near('Spider', loc(clown)); put('Spider', q); put('SHome', loc(get('Spider'))); put('ST', 9.)
    when(NOT(val(spd)), find_spider)
    pup = get('Pup'); skin3 = comp(pup, 'SkeletalMeshComponent')
    def find_pup(): q, _ = near('Pup', loc(clown)); put('Pup', q); put('PHome', loc(get('Pup')))
    when(NOT(val(pup)), find_pup)
    cen = get('Cen'); skin4 = comp(cen, 'SkeletalMeshComponent')
    def find_cen():
        q, _ = near('Centi', loc(clown)); put('Cen', q); put('CD', 9999.)
        for i in range(SEGN + 1): q, _ = near('Seg%d' % i, loc(clown)); put('Seg%d' % i, q)
    when(NOT(val(cen)), find_cen)
    def tail():   # every piece is pulled along by the one in front of it
        put('CJ', vadd(vadd(vadd(loc(cen), vmul(fwd(cen), -43.5)), vmul(A('GetActorRightVector', cen), -40.6)), m('MakeVector', X=0., Y=0., Z=-99.)))
        for i in range(SEGN + 1):
            sg = get('Seg%d' % i); dv = fn(KM + '.BreakVector', InVec=vsub(get('CJ'), loc(sg)))
            put('CDir', m('Normal', A=m('MakeVector', X=res(dv, 'X'), Y=res(dv, 'Y'), Z=0.), Tolerance=.0001))
            do(fn(EN + 'Actor.K2_SetActorLocationAndRotation', self=sg, NewLocation=vsub(get('CJ'), vmul(get('CDir'), SEGL * .5 if i < SEGN else 2.)), NewRotation=m('MakeRotFromX', X=get('CDir')), bSweep='false', bTeleport='true'))
            if i < SEGN: put('CJ', vsub(get('CJ'), vmul(get('CDir'), SEGL)))
    gate_ = AND(val(me), val(clown)); br = g.add_branch_node(); fill(br, {'Condition': gate_}); do(br, BL.find_then_pin(br))
    put('MsgT', m('FMax', A=sub(get('MsgT'), dt), B=0.)); put('T', add(get('T'), dt)); put('Dist', res(fn(EN + 'Actor.GetDistanceTo', self=clown, OtherActor=me)))
    state = lambda n: eqi(get('State'), n)
    def setstate(n): put('State', n); put('T', 0.); put('Rep', 0.)
    def unease():
        # lamps that fail now and then, and noises somewhere in the tent
        put('PlayT', add(get('PlayT'), dt))
        for i in range(4):
            q = m('Multiply_DoubleDouble', A=m('Sin', A=add(mul(get('PlayT'), 11.3 + i * 1.7), i * 2.)), B=m('Sin', A=add(mul(get('PlayT'), 2.9 + i * .37), float(i)))); do(fn(EN + 'LightComponent.SetIntensity', self=comp(get('Fl%d' % i), 'PointLightComponent'), NewIntensity=sel(gt(q, sel(get('GenOn'), .15, .62)), 1.6, 9.)))
        put('AmbT', sub(get('AmbT'), dt))
        def far():
            put('AmbT', m('RandomFloatInRange', Min=15., Max=34.)); w_ = vadd(loc(me), m('MakeVector', X=m('RandomFloatInRange', Min=-1500., Max=1500.), Y=m('RandomFloatInRange', Min=-1500., Max=1500.), Z=120.)); pt = m('RandomFloatInRange', Min=.7, Max=.95); half = m('RandomBoolWithWeight', Weight=.5)
            when(m('RandomBoolWithWeight', Weight=.42), lambda: s3d('creak', w_, .8, pt), lambda: when(m('RandomBoolWithWeight', Weight=.6), lambda: s3d('squeak', w_, .6, pt), lambda: s3d('laugh', w_, .35, pt)))
        when(AND(lt(get('AmbT'), 0.), NOT(get('GenOn'))), far)
        when(AND(gt(get('PlayT'), 10.), NOT(get('Hint'))), lambda: (put('Hint', 'true'), say('SHIFT to run.  F for the torch.  Hide in a wardrobe if he sees you.', 7.)))
    def playing():
        unease()
        # looking and walking
        md = fn(EN + 'PlayerController.GetInputMouseDelta', self=pc); do(fn(EN + 'Pawn.AddControllerYawInput', self=me, Val=mul(res(md, 'DeltaX'), mul(add(.3, mul(I2D(get('Mou')), .14)), .95)))); do(fn(EN + 'Pawn.AddControllerPitchInput', self=me, Val=mul(res(md, 'DeltaY'), mul(add(.3, mul(I2D(get('Mou')), .14)), -.95))))
        rot = res(fn(EN + 'Pawn.GetControlRotation', self=me)); ry = fn(KM + '.BreakRotator', InRot=rot); flat = m('MakeRotator', Roll=0., Pitch=0., Yaw=res(ry, 'Yaw'))
        ax = lambda a, b: sub(sel(key(a), 1., 0.), sel(key(b), 1., 0.)); run = AND(OR(key('LeftShift'), get('FShift')), gt(get('Stam'), .02), gt(speed(me), 20.))
        put('Stam', clamp(add(get('Stam'), mul(dt, sel(run, sel(get('GenOn'), D3(-.05, -.06, -.085), D3(-.11, -.14, -.17)), D3(.16, .13, .10)))), 0., 1.)); p = g.add_set_member_variable_node if 0 else None
        smv = res(fn(KM + '.SelectFloat', A=465., B=235., bPickA=run)); sp = g.add_set_property_node(mym, 'MaxWalkSpeed') if hasattr(g, 'add_set_property_node') else None
        if sp: fill(sp, {'MaxWalkSpeed': smv}); do(sp)
        else: do(fn(KS + '.SetDoublePropertyByName', Object=mym, PropertyName='MaxWalkSpeed', Value=smv))
        def walk():
            do(fn(EN + 'Pawn.AddMovementInput', self=me, WorldDirection=m('GetForwardVector', InRot=flat), ScaleValue=ax('W', 'S'), bForce='false')); do(fn(EN + 'Pawn.AddMovementInput', self=me, WorldDirection=m('GetRightVector', InRot=flat), ScaleValue=ax('D', 'A'), bForce='false'))
            put('StepD', add(get('StepD'), mul(speed(me), dt)))
            when(gt(get('StepD'), 165.), lambda: (put('StepD', 0.), s2d('step', sel(gt(speed(me), 300.), .75, .32), m('RandomFloatInRange', Min=.88, Max=1.12))))
            do(fn(EN + 'SceneComponent.K2_SetRelativeLocation', self=cam, NewLocation=m('MakeVector', X=0., Y=0., Z=add(72., mul(m('Sin', A=mul(get('StepD'), .01904)), mul(mul(speed(me), .0085), I2D(get('Bob')))))), bSweep='false', bTeleport='false'))
        when(NOT(get('Hiding')), walk)
        when(hit('F'), lambda: (put('TorchOn', NOT(get('TorchOn'))), s2d('click')))
        do(fn(EN + 'SceneComponent.SetVisibility', self=comp(me, 'SpotLightComponent'), bNewVisibility=AND(get('TorchOn'), NOT(get('Hiding'))), bPropagateToChildren='false'))
        do(fn(EN + 'LightComponent.SetIntensity', self=comp(me, 'SpotLightComponent'), NewIntensity=clamp(mul(m('FMin', A=m('FMin', A=m('FMin', A=get('Dist'), B=mul(get('CD'), .7)), B=mul(get('PD'), .75)), B=sel(eqi(get('SS'), 0), 9999., mul(get('SD'), .55))), .11), 7., 60.)))
        do(fn(EN + 'LightComponent.SetIntensity', self=res(fn(EN + 'Actor.FindComponentByTag', self=me, ComponentClass='/Script/Engine.PointLightComponent', Tag='Glow')), NewIntensity=sel(get('Hiding'), .11, .22)))
        # breath
        hold = AND(get('Hiding'), OR(key('SpaceBar'), get('FSpace')), gt(get('Breath'), .01)); put('Breath', clamp(add(get('Breath'), mul(dt, sel(hold, D3(-.10, -.13, -.16), D3(.18, .15, .12)))), 0., 1.))
        do(fn(EN + 'AudioComponent.SetVolumeMultiplier', self=get('Wheeze'), NewVolumeMultiplier=add(.001, sel(hold, 0., clamp(add(mul(sub(1., get('Stam')), .8), sel(get('Hiding'), .5, 0.)), 0., .8)))))
        # E: fuses, wardrobes, generator
        eye = loc(me); fz, fd = near('Fuse', eye); bx, bd = near('Hide', eye); gn, gd = near('Gen', eye); press = OR(hit('E'), get('FE')); canF = AND(val(fz), lt(fd, 190.), NOT(get('Hiding'))); canG = AND(lt(gd, 230.), NOT(get('GenOn'))); canH = AND(lt(bd, 190.), NOT(get('GenOn')))
        def out_():
            do(fn(EN + 'Actor.K2_SetActorLocation', self=me, NewLocation=get('Back'), bSweep='false', bTeleport='true')); do(fn(EN + 'Actor.SetActorEnableCollision', self=me, bNewActorEnableCollision='true')); do(fn(EN + 'CharacterMovementComponent.SetMovementMode', self=mym, NewMovementMode='MOVE_Walking')); put('Hiding', 'false'); s2d('creak', .5)
        def in_():
            put('Box', bx); put('SawHide', AND(state(1), lt(get('LostT'), .7))); put('SSaw', AND(eqi(get('SS'), 2), lt(get('SD'), 480.))); put('Back', vadd(vadd(loc(get('Box')), vmul(fwd(get('Box')), 105.)), V3(0, 0, 95))); do(fn(EN + 'CharacterMovementComponent.DisableMovement', self=mym)); do(fn(EN + 'Actor.SetActorEnableCollision', self=me, bNewActorEnableCollision='false')); do(fn(EN + 'Actor.K2_SetActorLocation', self=me, NewLocation=vadd(vadd(loc(get('Box')), vmul(fwd(get('Box')), 2.)), V3(0, 0, 90)), bSweep='false', bTeleport='true')); do(fn(EN + 'Controller.SetControlRotation', self=pc, NewRotation=res(fn(EN + 'Actor.K2_GetActorRotation', self=get('Box'))))); put('Hiding', 'true'); s2d('creak', .6)
        def pick():
            do(fn(EN + 'Actor.K2_DestroyActor', self=fz)); put('Fuses', m('Add_IntInt', A=get('Fuses'), B=1)); s2d('pick', .7); when(m('GreaterEqual_IntInt', A=get('Fuses'), B=4), lambda: say('You have all the fuses. Find the generator.', 6.))
        def gen():
            def on():
                put('GenOn', 'true'); s2d('genstart', .8); say('The gate is opening. Something big woke up. RUN.', 7.); setstate(0); put('See', 'false'); put('SeeT', 0.); put('CS', 1); put('CT', 0.)
                do(fn(EN + 'PlayerCameraManager.StartCameraFade', self=res(fn(GP + '.GetPlayerCameraManager', PlayerIndex=0)), FromAlpha=1., ToAlpha=0., Duration=.9, Color='(R=0,G=0,B=0,A=1)', bShouldFadeAudio='false', bHoldWhenFinished='false')); do(fn(EN + 'Controller.StopMovement', self=res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=clown)))); do(fn(EN + 'Actor.K2_SetActorLocation', self=clown, NewLocation='-1950, -1150, 110', bSweep='false', bTeleport='true'))   # the lights blink; the balloon clown leaves the rest to the big one
                do(fn(EN + 'AudioComponent.SetVolumeMultiplier', self=get('Music'), NewVolumeMultiplier=.001)); s3d('gate', V3(0, -1300, 150), 1.); do(fn(EN + 'AudioComponent.SetVolumeMultiplier', self=get('Eng'), NewVolumeMultiplier=.22))
            when(m('GreaterEqual_IntInt', A=get('Fuses'), B=4), on, lambda: (say('It needs 4 fuses.', 3.), s2d('click', .8, .6)))
        when(press, lambda: (put('FE', 'false'), when(get('Hiding'), out_, lambda: when(canF, pick, lambda: when(canG, gen, lambda: when(canH, in_))))))
        when(AND(get('GenOn'), lt(get('GateT'), 1.)), open_gate)
        ml = fn(KM + '.BreakVector', InVec=loc(me)); when(lt(res(ml, 'Y'), -1560.), lambda: (put('State', 5), put('Over', .001), do(fn(EN + 'AudioComponent.FadeOut', self=get('Chase'), FadeOutDuration=1.6, FadeVolumeLevel=0.)), out_of_tent()))
        when(NOT(get('GenOn')), lambda: (brain(), unstick())); spider(); puppeteer(); when(gt(m('Conv_IntToDouble', InInt=get('CS')), .5), centipede)
    def V3(x, y, z): return m('MakeVector', X=x, Y=y, Z=z)
    def swing(k):   # both halves of the gate, k degrees open
        for t_, y0, s_ in (('GateL', 90., 1.), ('GateR', -90., -1.)): q, _ = near(t_, loc(me)); do(fn(EN + 'Actor.K2_SetActorRotation', self=q, NewRotation=m('MakeRotator', Roll=0., Pitch=0., Yaw=add(y0, mul(k, s_))), bTeleportPhysics='false'))
    fade_ = lambda a, b, t_: do(fn(EN + 'PlayerCameraManager.StartCameraFade', self=res(fn(GP + '.GetPlayerCameraManager', PlayerIndex=0)), FromAlpha=a, ToAlpha=b, Duration=t_, Color='(R=0,G=0,B=0,A=1)', bShouldFadeAudio='false', bHoldWhenFinished='false'))
    def view(who): do(fn(EN + 'PlayerController.SetViewTargetWithBlend', self=pc, NewViewTarget=who, BlendTime=0., BlendFunc='VTBlend_Linear', BlendExp=0., bLockOutgoing='false'))
    def out_of_tent():
        # the ending: seen from outside, the gate swings shut in front of the centipede
        put('WinS', 0); q, _ = near('EndCam', loc(me)); view(q); fade_(1., 0., .5); do(fn(EN + 'Controller.StopMovement', self=res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=cen)))); do(fn(EN + 'CharacterMovementComponent.DisableMovement', self=comp(cen, 'CharacterMovementComponent')))
        do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin4, NewAnimToPlay=sanim('Run', 'clown_centipede'), bLooping='true')); do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=skin4, Rate=1.2)); do(fn(EN + 'LightComponent.SetIntensity', self=comp(me, 'SpotLightComponent'), NewIntensity=0.))
        for a_ in [cen] + [get('Seg%d' % i) for i in range(SEGN + 1)]: do(fn(EN + 'Actor.SetActorHiddenInGame', self=a_, bNewHidden='false'))
    def won():
        ov = get('Over'); swing(mul(95., sub(1., m('Ease', A=0., B=1., Alpha=clamp(mul(sub(ov, .35), .8), 0., 1.), EasingFunc='EaseIn', BlendExp=2.4, Steps=2))))
        do(fn(EN + 'Actor.K2_SetActorLocationAndRotation', self=cen, NewLocation=m('MakeVector', X=40., Y=add(-760., mul(clamp(mul(ov, .62), 0., 1.), -375.)), Z=100.), NewRotation='0, -90, 0', bSweep='false', bTeleport='true')); tail()
        ws = lambda n: eqi(get('WinS'), n)
        def shut(): put('WinS', 1); s2d('slam', 1.); s2d('centiroar', .8); do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin4, NewAnimToPlay=sanim('Roar', 'clown_centipede'), bLooping='true'))
        def quiet(): put('WinS', 2); s2d('slam', .55, .8); s2d('musicbox', .3)
        def giggle(): put('WinS', 3); s2d('laugh', .55, .9)
        when(AND(ws(0), gt(ov, 1.55)), shut, lambda: when(AND(ws(1), gt(ov, 3.4)), quiet, lambda: when(AND(ws(2), gt(ov, 7.4)), giggle)))
        q, _ = near('EndBalloon', loc(me)); do(fn(EN + 'Actor.K2_SetActorLocation', self=q, NewLocation=m('MakeVector', X=add(-62., mul(m('Sin', A=mul(ov, 1.3)), 6.)), Y=-1740., Z=add(-60., mul(clamp(sub(ov, 4.6), 0., 9.), 46.))), bSweep='false', bTeleport='true'))
    def open_gate():
        put('GateT', add(get('GateT'), mul(dt, .35))); swing(m('Ease', A=0., B=95., Alpha=clamp(get('GateT'), 0., 1.), EasingFunc='EaseInOut', BlendExp=2., Steps=2))
        q, _ = near('GateRed', loc(me)); when(val(q), lambda: do(fn(EN + 'LightComponent.SetLightColor', self=comp(q, 'PointLightComponent'), NewLightColor='(R=0.1,G=1.0,B=0.3,A=1.0)', bSRGB='false')))
    def brain():
        ctl = res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=clown)); los = res(fn(EN + 'Controller.LineOfSightTo', self=ctl, Other=me, ViewPoint='0, 0, 0', bAlternateChecks='false')); to = m('Normal', A=vsub(loc(me), loc(clown)), Tolerance=.0001); dot = m('Dot_VectorVector', A=fwd(clown), B=to)
        put('See', AND(NOT(get('Hiding')), los, OR(AND(lt(get('Dist'), sel(get('TorchOn'), D3(1200., 1450., 1700.), D3(700., 850., 1000.))), gt(dot, .25)), lt(get('Dist'), 260.), AND(state(1), lt(get('Dist'), 1700.))))); put('SeeT', clamp(add(get('SeeT'), mul(dt, sel(get('See'), 1., -.6))), 0., 1.))
        def spot(): setstate(1); put('LostT', 0.); s2d('sting', .9); s3d('laugh', loc(clown), 1.)
        when(AND(gt(get('SeeT'), D3(.9, .65, .4)), NOT(state(1))), spot)
        when(AND(gt(speed(me), 320.), lt(get('Dist'), D3(850., 1050., 1300.)), OR(state(0), state(2)), gt(get('T'), 1.)), lambda: (setstate(2), put('Goal', loc(me))))
        there = lt(m('VSizeXY', A=vsub(get('Goal'), loc(clown))), 130.); front = vadd(loc(get('Box')), vmul(fwd(get('Box')), 95.)); face = lambda tgt: do(fn(EN + 'Actor.K2_SetActorRotation', self=clown, NewRotation=m('RInterpTo', Current=res(fn(EN + 'Actor.K2_GetActorRotation', self=clown)), Target=m('MakeRotator', Roll=0., Pitch=0., Yaw=res(fn(KM + '.BreakRotator', InRot=m('FindLookAtRotation', Start=loc(clown), Target=tgt)), 'Yaw')), DeltaTime=dt, InterpSpeed=6.), bTeleportPhysics='false'))
        def roam():
            def pickn():
                rp = m('MakeVector', X=m('RandomFloatInRange', Min=-2100., Max=2100.), Y=m('RandomFloatInRange', Min=-1250., Max=1250.), Z=50.); org = m('SelectVector', A=loc(me), B=rp, bPickA=m('RandomBoolWithWeight', Weight=.38)); q = do(fn(GP + '.GetAllActorsWithTag', Tag='Node')); put('Last', org); put('Goal', loc(res(fn(GP + '.FindNearestActor', Origin=get('Last'), ActorsToCheck=res(q, 'OutActors'))))); put('T', 0.)
            when(OR(gt(get('T'), 22.), AND(there, gt(get('T'), 3.5))), pickn)
        def chase():
            when(get('See'), lambda: (put('LostT', 0.), put('Goal', loc(me))), lambda: put('LostT', add(get('LostT'), dt)))
            when(AND(get('Hiding'), get('SawHide')), lambda: (put('Goal', front), when(lt(m('VSizeXY', A=vsub(front, loc(clown))), 150.), caught)), lambda: when(gt(get('LostT'), D3(1.6, 2., 2.6)), lambda: (setstate(2))))
            when(AND(NOT(get('Hiding')), lt(get('Dist'), 135.)), caught)
        def search():
            when(OR(gt(get('T'), 14.), there), lambda: when(AND(get('Hiding'), lt(get('Dist'), 900.)), lambda: (setstate(3), put('Goal', front)), lambda: when(gt(get('T'), 6.), lambda: setstate(0))))
        def peek():
            put('Goal', front); at = lt(m('VSizeXY', A=vsub(front, loc(clown))), 140.)
            def look():
                face(loc(get('Box'))); put('LostT', add(get('LostT'), dt)); when(AND(gt(get('LostT'), 1.3), lt(get('LostT'), 4.2), get('Hiding'), NOT(AND(OR(key('SpaceBar'), get('FSpace')), gt(get('Breath'), .01)))), caught); when(gt(get('LostT'), 5.), lambda: (put('LostT', 0.), setstate(0)))
            when(at, look, lambda: put('LostT', 0.)); when(OR(NOT(get('Hiding')), gt(get('T'), 25.)), lambda: setstate(0))
        when(state(0), roam, lambda: when(state(1), chase, lambda: when(state(2), search, lambda: when(state(3), peek))))
        sp2 = sel(state(1), D3(375., 415., 455.), sel(state(2), 270., 160.)); do(fn(KS + '.SetDoublePropertyByName', Object=hism, PropertyName='MaxWalkSpeed', Value=sp2))
        put('Rep', sub(get('Rep'), dt)); when(AND(lt(get('Rep'), 0.), m('Less_IntInt', A=get('State'), B=4)), lambda: (put('Rep', .3), do(fn(AI + 'AIBlueprintHelperLibrary.SimpleMoveToLocation', Controller=ctl, Goal=get('Goal')))))
        # footsteps, balloon and voice
        put('CStep', add(get('CStep'), mul(speed(clown), dt))); when(gt(get('CStep'), sel(state(1), 190., 118.)), lambda: (put('CStep', 0.), s3d('cstep', loc(clown), sel(state(1), 1., .6), m('RandomFloatInRange', Min=.85, Max=1.1))))
        put('Voice', sub(get('Voice'), dt)); when(lt(get('Voice'), 0.), lambda: (put('Voice', m('RandomFloatInRange', Min=7., Max=17.)), when(m('RandomBool'), lambda: s3d('squeak', loc(clown), .7), lambda: s3d('laugh', loc(clown), .55, .92))))
        do(fn(EN + 'AudioComponent.SetVolumeMultiplier', self=get('Music'), NewVolumeMultiplier=add(.001, mul(clamp(sub(1., mul(get('Dist'), .00055)), 0., 1.), .38))))
        put('HeartT', sub(get('HeartT'), dt)); nearK = clamp(sub(1., mul(get('Dist'), .0009)), 0., 1.); when(AND(lt(get('HeartT'), 0.), gt(nearK, .1)), lambda: (put('HeartT', sub(1.15, mul(nearK, .6))), s2d('heart', mul(nearK, .9))))
        # movement picture
        want = {}
        def show(i, n, loop='true'): when(m('NotEqual_IntInt', A=get('Anim'), B=i), lambda: (put('Anim', i), do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin, NewAnimToPlay=anim(n), bLooping=loop))))
        mvg = gt(speed(clown), 25.); when(m('Less_IntInt', A=get('State'), B=4), lambda: when(mvg, lambda: when(state(1), lambda: show(3, 'Run'), lambda: show(2, 'Walk')), lambda: when(state(3), lambda: show(5, 'Peek'), lambda: when(state(2), lambda: show(6, 'Search'), lambda: show(1, 'Idle')))))
        do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=skin, Rate=sel(mvg, sel(state(1), mul(speed(clown), .00167), mul(speed(clown), .00625)), 1.)))
    def spider():
        # he hangs folded on the workshop ceiling, drops when you walk under him, and never leaves his room
        put('ST', add(get('ST'), dt)); put('SRep', sub(get('SRep'), dt)); put('SD', res(fn(EN + 'Actor.GetDistanceTo', self=spd, OtherActor=me))); put('SFlat', m('VSizeXY', A=vsub(get('SHome'), loc(me)))); mp = fn(KM + '.BreakVector', InVec=loc(me)); put('SIn', AND(lt(res(mp, 'X'), -1285.), gt(res(mp, 'Y'), 0.)))
        ss = lambda n: eqi(get('SS'), n); ctl2 = res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=spd)); mv2 = comp(spd, 'CharacterMovementComponent')
        def go(n): put('SS', n); put('ST', 0.); put('SRep', 0.)
        def show(i, n, loop='true'): when(m('NotEqual_IntInt', A=get('SAnim'), B=i), lambda: (put('SAnim', i), do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin2, NewAnimToPlay=sanim(n), bLooping=loop)), do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=skin2, Rate=1.))))
        lookyaw = res(fn(KM + '.BreakRotator', InRot=m('FindLookAtRotation', Start=loc(spd), Target=loc(me))), 'Yaw')
        def face2(sp): do(fn(EN + 'Actor.K2_SetActorRotation', self=spd, NewRotation=m('RInterpTo', Current=res(fn(EN + 'Actor.K2_GetActorRotation', self=spd)), Target=m('MakeRotator', Roll=0., Pitch=0., Yaw=lookyaw), DeltaTime=dt, InterpSpeed=sp), bTeleportPhysics='false'))
        def walk2(goal, sp): do(fn(KS + '.SetDoublePropertyByName', Object=mv2, PropertyName='MaxWalkSpeed', Value=sp)); when(lt(get('SRep'), 0.), lambda: (put('SRep', .25), do(fn(AI + 'AIBlueprintHelperLibrary.SimpleMoveToLocation', Controller=ctl2, Goal=goal))))
        def hang():
            show(1, 'Hang'); when(AND(get('SIn'), gt(get('SRep') if 0 else m('Percent_FloatFloat', A=get('ST'), B=3.2) if 0 else get('ST'), 3.)), lambda: when(AND(lt(get('SFlat'), 330.), NOT(get('Hiding'))), lambda: (go(1), face2(0.) if 0 else None, do(fn(EN + 'Actor.K2_SetActorRotation', self=spd, NewRotation=m('MakeRotator', Roll=0., Pitch=0., Yaw=lookyaw), bTeleportPhysics='false')), show(2, 'Drop', 'false'), s2d('spider', .95))))
            when(AND(lt(get('SFlat'), 1100.), lt(get('SRep'), 0.)), lambda: (put('SRep', m('RandomFloatInRange', Min=2.2, Max=5.)), s3d('drip', get('SHome'), .8)))
        def dropping(): face2(5.); when(gt(get('ST'), 1.3), lambda: go(2))
        def hunt():
            walk2(loc(me), D3(285., 315., 345.)); show(3, 'Crawl'); do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=skin2, Rate=clamp(mul(speed(spd), .00303), .25, 1.4)))
            put('SStep', add(get('SStep'), mul(speed(spd), dt))); when(gt(get('SStep'), 95.), lambda: (put('SStep', 0.), s3d('skitter', loc(spd), .8, m('RandomFloatInRange', Min=.85, Max=1.15))))
            when(OR(NOT(get('SIn')), AND(get('Hiding'), NOT(get('SSaw')))), lambda: go(3)); when(AND(lt(get('SD'), sel(get('Hiding'), 215., 165.)), OR(NOT(get('Hiding')), get('SSaw'))), lambda: caught(2))
        def home():
            walk2(get('SHome'), 210.); show(3, 'Crawl'); do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=skin2, Rate=clamp(mul(speed(spd), .00303), .2, 1.4)))
            when(AND(get('SIn'), NOT(get('Hiding')), lt(get('SD'), 520.), gt(get('ST'), 1.)), lambda: go(2)); when(lt(m('VSizeXY', A=vsub(get('SHome'), loc(spd))), 70.), lambda: (go(4), do(fn(EN + 'Controller.StopMovement', self=ctl2)), show(4, 'Climb', 'false')))
        def climb(): do(fn(EN + 'Actor.K2_SetActorLocation', self=spd, NewLocation=m('VInterpTo', Current=loc(spd), Target=get('SHome'), DeltaTime=dt, InterpSpeed=4.), bSweep='false', bTeleport='true')); when(gt(get('ST'), 1.28), lambda: go(0))
        when(ss(0), hang, lambda: when(ss(1), dropping, lambda: when(ss(2), hunt, lambda: when(ss(3), home, climb))))
    def puppeteer():
        # she is blind: she only knows what touches her threads, what runs in her ring, and what bumps into her
        put('PT', add(get('PT'), dt)); put('PRep', sub(get('PRep'), dt)); put('PCool', sub(get('PCool'), dt)); put('PD', res(fn(EN + 'Actor.GetDistanceTo', self=pup, OtherActor=me))); put('PFlat', m('VSizeXY', A=loc(me)))
        when(AND(lt(get('PFlat'), 900.), NOT(get('PHint'))), lambda: (put('PHint', 'true'), say('She is blind. Do not touch her threads, and do not run.', 6.)))
        ps = lambda n: eqi(get('PS'), n); ctl3 = res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=pup)); mv3 = comp(pup, 'CharacterMovementComponent')
        def go(n): put('PS', n); put('PT', 0.); put('PRep', 0.)
        def show(i, n, loop='true'): when(m('NotEqual_IntInt', A=get('PAnim'), B=i), lambda: (put('PAnim', i), do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin3, NewAnimToPlay=sanim(n, 'clown_puppeteer'), bLooping=loop))))
        put('PTouch', 'false')
        def feel_(): q, dd = near('Feel', loc(me)); put('PTouch', AND(val(q), lt(m('VSizeXY', A=vsub(loc(q), loc(me))), 34.), NOT(get('Hiding'))))
        when(AND(lt(get('PFlat'), 700.), lt(get('PCool'), 0.)), feel_)
        loud = AND(lt(get('PFlat'), 700.), gt(speed(me), 330.)); bump = lt(get('PD'), 120.)
        def alert():
            put('PCool', 1.1); put('PGoal', loc(me)); s2d('twang', .9); when(OR(state(0), state(2)), lambda: (setstate(2), put('Goal', loc(me))))
        when(OR(get('PTouch'), AND(loud, lt(get('PCool'), 0.)), AND(bump, ps(0))), lambda: (alert(), when(OR(ps(0), ps(4)), lambda: (go(1), show(2, 'Alarm', 'false'), s3d('pupscream', loc(pup), 1.)), lambda: when(ps(3), lambda: go(2)))))
        put('Alarm', m('FInterpTo', Current=get('Alarm'), Target=sel(OR(ps(1), ps(2)), 1., 0.), DeltaTime=dt, InterpSpeed=5.)); do(fn('/Script/Engine.KismetMaterialLibrary.SetScalarParameterValue', Collection=ROOT + '/Mat/MPC_Threads.MPC_Threads', ParameterName='Alarm', ParameterValue=get('Alarm')))
        def move(goal, sp):
            do(fn(KS + '.SetDoublePropertyByName', Object=mv3, PropertyName='MaxWalkSpeed', Value=sp)); when(lt(get('PRep'), 0.), lambda: (put('PRep', .3), do(fn(AI + 'AIBlueprintHelperLibrary.SimpleMoveToLocation', Controller=ctl3, Goal=goal)))); show(3, 'Glide')
            put('PStep', add(get('PStep'), mul(speed(pup), dt))); when(gt(get('PStep'), 170.), lambda: (put('PStep', 0.), s3d('drag', loc(pup), .9, m('RandomFloatInRange', Min=.85, Max=1.1))))
        def scream(): do(fn(EN + 'Actor.K2_SetActorRotation', self=pup, NewRotation=m('RInterpTo', Current=res(fn(EN + 'Actor.K2_GetActorRotation', self=pup)), Target=m('MakeRotator', Roll=0., Pitch=0., Yaw=res(fn(KM + '.BreakRotator', InRot=m('FindLookAtRotation', Start=loc(pup), Target=get('PGoal'))), 'Yaw')), DeltaTime=dt, InterpSpeed=7.), bTeleportPhysics='false')); when(gt(get('PT'), 1.25), lambda: go(2))
        def hunt():
            move(get('PGoal'), D3(240., 270., 300.)); when(AND(lt(get('PD'), 230.), lt(get('PFlat'), 760.)), lambda: put('PGoal', loc(me)))   # that close she feels you move
            when(AND(lt(get('PD'), 150.), NOT(get('Hiding'))), lambda: caught(3)); when(OR(lt(m('VSizeXY', A=vsub(get('PGoal'), loc(pup))), 90.), gt(get('PT'), 9.), gt(m('VSizeXY', A=loc(pup)), 760.)), lambda: go(3))
        def search_(): show(4, 'Feel'); when(AND(lt(get('PD'), 150.), gt(speed(me), 60.)), lambda: caught(3)); when(gt(get('PT'), 2.9), lambda: go(4))
        def home(): move(get('PHome'), 150.); when(lt(m('VSizeXY', A=vsub(get('PHome'), loc(pup))), 80.), lambda: go(0))
        when(ps(0), lambda: show(1, 'Idle'), lambda: when(ps(1), scream, lambda: when(ps(2), hunt, lambda: when(ps(3), search_, home))))
    def unstick():
        # once a second: has he really changed place? If not for three seconds, he is wedged in the scenery
        put('StkT', add(get('StkT'), dt))
        def look():
            put('Stk', sel(AND(NOT(state(3)), NOT(get('Hiding')), lt(m('VSizeXY', A=vsub(get('StkP'), loc(clown))), 25.), gt(m('VSizeXY', A=vsub(get('Goal'), loc(clown))), 250.)), add(get('Stk'), 1.), 0.)); put('StkP', loc(clown)); put('StkT', 0.)
        when(gt(get('StkT'), 1.), look)
        def free():
            put('Stk', 0.)
            def away(): q, _ = near('Node', loc(clown)); do(fn(EN + 'Actor.K2_SetActorLocation', self=clown, NewLocation=vadd(loc(q), V3(0., 0., 60.)), bSweep='false', bTeleport='true'))   # you are far: carry on from the nearest patrol point
            def hop(): do(fn(EN + 'Actor.K2_SetActorLocation', self=clown, NewLocation=vsub(loc(clown), vmul(m('Normal', A=m('MakeVector', X=res(fn(KM + '.BreakVector', InVec=loc(clown)), 'X'), Y=res(fn(KM + '.BreakVector', InVec=loc(clown)), 'Y'), Z=0.), Tolerance=.0001), 130.)), bSweep='false', bTeleport='true'))   # you are near: over the ring's edge
            when(gt(get('Dist'), 700.), away, lambda: when(lt(m('VSizeXY', A=loc(clown)), 900.), hop))
        when(gt(get('Stk'), 2.5), free)
    def centipede():
        # the last chase: it wakes when the generator starts, and follows you all the way to the gate
        put('CT', add(get('CT'), dt)); put('CRep', sub(get('CRep'), dt)); cs = lambda n: eqi(get('CS'), n); ctl4 = res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=cen)); mv4 = comp(cen, 'CharacterMovementComponent')
        def show(i, n, loop='true'): when(m('NotEqual_IntInt', A=get('CAnim'), B=i), lambda: (put('CAnim', i), do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin4, NewAnimToPlay=sanim(n, 'clown_centipede'), bLooping=loop))))
        def appear():
            put('CS', 2); put('CT', 0.); show(1, 'Roar', 'false'); s3d('centiroar', loc(cen), 1.); s2d('centiroar', .35); do(fn(EN + 'AudioComponent.SetVolumeMultiplier', self=get('Chase'), NewVolumeMultiplier=.55))
            for a_ in [cen] + [get('Seg%d' % i) for i in range(SEGN + 1)]: do(fn(EN + 'Actor.SetActorHiddenInGame', self=a_, bNewHidden='false'))
        def hunt():
            put('CD', res(fn(EN + 'Actor.GetDistanceTo', self=cen, OtherActor=me))); show(2, 'Run')
            do(fn(KS + '.SetDoublePropertyByName', Object=mv4, PropertyName='MaxWalkSpeed', Value=m('MapRangeClamped', Value=get('CD'), InRangeA=400., InRangeB=1800., OutRangeA=D3(325., 355., 405.), OutRangeB=D3(480., 540., 640.)))); do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=skin4, Rate=clamp(mul(speed(cen), .0026), .5, 1.6)))
            when(lt(get('CRep'), 0.), lambda: (put('CRep', .2), do(fn(AI + 'AIBlueprintHelperLibrary.SimpleMoveToLocation', Controller=ctl4, Goal=loc(me)))))
            put('CStp', add(get('CStp'), mul(speed(cen), dt))); when(gt(get('CStp'), 175.), lambda: (put('CStp', 0.), s3d('clatter', loc(cen), 1., m('RandomFloatInRange', Min=.85, Max=1.12))))
            put('CRoar', add(get('CRoar'), dt)); when(gt(get('CRoar'), 5.5), lambda: (put('CRoar', 0.), s3d('centiroar', loc(cen), .8, m('RandomFloatInRange', Min=.95, Max=1.15))))
            when(lt(get('CD'), 150.), lambda: caught(4))
        when(cs(1), lambda: when(gt(get('CT'), D3(3.4, 2.8, 1.7)), appear), lambda: when(cs(2), lambda: when(gt(get('CT'), 1.35), lambda: put('CS', 3)), hunt)); tail()
    def caught(who=1):
        put('Who', who); a_ = {1: clown, 2: spd, 3: pup, 4: cen}[who]; put('Killer', a_); put('KDist', {1: 88., 2: 122., 3: 158., 4: 135.}[who]); put('KZ', {1: -8., 2: 4., 3: -16., 4: -20.}[who]); put('State', 4); put('Over', .001); put('Anim', 9); put('SAnim', 9); put('PAnim', 9); put('CAnim', 9); s2d('caught', 1.); do(fn(EN + 'CharacterMovementComponent.DisableMovement', self=mym))
        for z in (clown, spd, pup, cen): do(fn(EN + 'Controller.StopMovement', self=res(fn(AI + 'AIBlueprintHelperLibrary.GetAIController', ControlledActor=z)))); do(fn(EN + 'CharacterMovementComponent.DisableMovement', self=comp(z, 'CharacterMovementComponent')))
        do(fn(EN + 'Actor.SetActorEnableCollision', self=a_, bNewActorEnableCollision='false')); do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=comp(a_, 'SkeletalMeshComponent'), NewAnimToPlay=anim('Attack') if who == 1 else sanim('Attack', {1: '', 2: 'clown_spider', 3: 'clown_puppeteer', 4: 'clown_centipede'}[who]), bLooping='false')); do(fn(EN + 'SkeletalMeshComponent.SetPlayRate', self=comp(a_, 'SkeletalMeshComponent'), Rate=1.))
        for q in ('Wheeze', 'Music', 'Chase'): do(fn(EN + 'AudioComponent.Stop', self=get(q)))
    def ending():
        put('Over', add(get('Over'), dt))
        kl = get('Killer')
        def grab():
            do(fn(EN + 'LightComponent.SetIntensity', self=comp(me, 'SpotLightComponent'), NewIntensity=3.6))
            f2 = m('GetForwardVector', InRot=m('MakeRotator', Roll=0., Pitch=0., Yaw=res(fn(KM + '.BreakRotator', InRot=res(fn(EN + 'Pawn.GetControlRotation', self=me))), 'Yaw')))
            head = res(fn(EN + 'SceneComponent.GetSocketLocation', self=comp(kl, 'SkeletalMeshComponent'), InSocketName='Head')); eye = res(fn(EN + 'SceneComponent.K2_GetComponentLocation', self=cam))
            do(fn(EN + 'Controller.SetControlRotation', self=pc, NewRotation=m('RInterpTo', Current=res(fn(EN + 'Pawn.GetControlRotation', self=me)), Target=m('FindLookAtRotation', Start=eye, Target=head), DeltaTime=dt, InterpSpeed=11.)))
            dirv = m('Normal', A=m('MakeVector', X=res(fn(KM + '.BreakVector', InVec=vsub(loc(kl), loc(me))), 'X'), Y=res(fn(KM + '.BreakVector', InVec=vsub(loc(kl), loc(me))), 'Y'), Z=0.), Tolerance=.0001)
            do(fn(EN + 'Actor.K2_SetActorLocation', self=kl, NewLocation=m('VInterpTo', Current=loc(kl), Target=vadd(vadd(loc(me), vmul(dirv, get('KDist'))), V3(0, 0, get('KZ'))), DeltaTime=dt, InterpSpeed=7.), bSweep='false', bTeleport='true'))
            do(fn(EN + 'Actor.K2_SetActorRotation', self=kl, NewRotation=m('MakeRotator', Roll=0., Pitch=0., Yaw=res(fn(KM + '.BreakRotator', InRot=m('FindLookAtRotation', Start=loc(kl), Target=loc(me))), 'Yaw')), bTeleportPhysics='false'))
        when(AND(state(4), lt(get('Over'), 2.)), lambda: (grab(), when(gt(m('Conv_IntToDouble', InInt=get('CS')), 1.5), tail)))
        when(state(5), won)
        ready = OR(AND(state(4), gt(get('Over'), 2.2)), gt(get('Over'), 9.6))
        when(AND(ready, OR(hit('Enter'), hit('SpaceBar'), hit('E'), hit('LeftMouseButton'))), again, lambda: when(AND(ready, OR(hit('Escape'), hit('BackSpace'), hit('M'))), to_menu))
    # ---- menus
    exists = lambda n: res(fn(GP + '.DoesSaveGameExist', SlotName=n, UserIndex=0)); wipe = lambda n: do(fn(GP + '.DeleteGameInSlot', SlotName=n, UserIndex=0))
    def mark(n): o = do(fn(GP + '.CreateSaveGameObject', SaveGameClass=ROOT + '/BP_Save.BP_Save_C')); do(fn(GP + '.SaveGameToSlot', SaveGameObject=res(o), SlotName=n, UserIndex=0))
    slot = lambda n: res(fn('/Script/Engine.KismetStringLibrary.BuildString_Int', AppendTo='tent_', Prefix=n + '_', InInt=get(n), Suffix=''))   # a setting is remembered by which small file exists
    pause = lambda x: do(fn(GP + '.SetGamePaused', bPaused=x)); music = lambda v: do(fn(EN + 'AudioComponent.SetVolumeMultiplier', self=get('Music'), NewVolumeMultiplier=v))
    def reload_(): pause('false'); do(fn(GP + '.OpenLevel', LevelName='/Game/TLT/Tent01', bAbsolute='true', Options=''))
    def again(): mark('tent_retry'); reload_()
    def to_menu(): reload_()
    def apply_():
        q, _ = near('Bright', loc(me)); do(fn(KS + '.SetDoublePropertyByName', Object=q, PropertyName='BlendWeight', Value=mul(I2D(get('Bri')), .125)))
        do(fn(GP + '.SetSoundMixClassOverride', InSoundMixModifier=ROOT + '/Snd/Mix.Mix', InSoundClass=ROOT + '/Snd/SC_Game.SC_Game', Volume=mul(I2D(get('Vol')), .125), Pitch=1., FadeInTime=.05, bApplyToChildren='true'))
    def lamp(x): q, _ = near('MenuLight', loc(me)); do(fn(EN + 'SceneComponent.SetVisibility', self=comp(q, 'SpotLightComponent'), bNewVisibility=x, bPropagateToChildren='false'))
    def start_play(): put('Menu', 0); put('FStart', 'false'); put('T', 18.); put('AmbT', 20.); lamp('false'); view(me); fade_(1., 0., 1.6); music(.001); say('Find 4 fuses. Start the generator. Get out through the gate.', 8.)
    def open_menu(): put('Menu', 1); put('Sel', 0); q, _ = near('MenuCam', loc(me)); view(q); lamp('true'); fade_(1., 0., 2.); music(.55); do(fn(EN + 'SkeletalMeshComponent.PlayAnimation', self=skin3, NewAnimToPlay=sanim('Idle', 'clown_puppeteer'), bLooping='true')); put('PAnim', 1)
    def boot():
        put('Boot', 'true'); put('MX', .3); put('MY', .5)
        for n, top, usual in SETS:
            put(n, usual)
            for i in range(top + 1): when(exists('tent_%s_%d' % (n, i)), lambda i=i, n=n: put(n, i))
        for i in range(4): q, _ = near('Flick%d' % i, loc(me)); put('Fl%d' % i, q)
        do(fn(GP + '.PushSoundMixModifier', InSoundMixModifier=ROOT + '/Snd/Mix.Mix')); apply_(); when(exists('tent_retry'), lambda: (wipe('tent_retry'), start_play()), open_menu)
    def change(n, d):
        top = {q[0]: q[1] for q in SETS}[n]; wipe(slot(n)); v = m('Add_IntInt', A=get(n), B=d); put(n, m('Percent_IntInt', A=m('Add_IntInt', A=v, B=top + 1), B=top + 1) if n in ('Diff', 'Bob') else m('Clamp', Value=v, Min=0, Max=top)); mark(slot(n)); apply_(); s2d('click', .5, 1.2)
    K = {1: ('Up', 'W'), 2: ('Down', 'S'), 3: ('Left', 'A'), 4: ('Right', 'D'), 5: ('Enter', 'SpaceBar', 'E')}; kk = lambda i: OR(*[hit(x) for x in K[i]], eqi(get('FKey'), i)); back = OR(hit('Escape'), hit('P'), eqi(get('FKey'), 6))
    goto_ = lambda mn, sl=0: (put('Menu', mn), put('Sel', sl))
    def setrow(n): return (lambda: change(n, 1), lambda: change(n, -1), lambda: change(n, 1), n)
    def once(f): return (f, None, None, None)
    rows = lambda ret, sl: [setrow('Bri'), setrow('Vol'), setrow('Mou'), setrow('Bob'), once(lambda: goto_(ret, sl))]
    PAGES = {1: [once(lambda: (s2d('pick', .7), start_play())), setrow('Diff'), once(lambda: goto_(2)), once(lambda: do(fn(KS + '.QuitGame', SpecificPlayer=pc, QuitPreference='Quit', bIgnorePlatformRestrictions='false')))], 2: rows(1, 2), 3: [once(lambda: (pause('false'), put('Menu', 0))), once(lambda: goto_(4)), once(again), once(to_menu)], 4: rows(3, 1)}
    def page(p):
        L = PAGES[p]; n = len(L); y0 = MENU_Y[p]; md = fn(EN + 'PlayerController.GetInputMouseDelta', self=pc); dx, dy = res(md, 'DeltaX'), res(md, 'DeltaY'); moved = gt(add(m('Abs', A=dx), m('Abs', A=dy)), .01)
        put('MX', clamp(add(get('MX'), mul(dx, .0075)), 0., 1.)); put('MY', clamp(sub(get('MY'), mul(dy, .0133)), 0., 1.))
        when(kk(1), lambda: (put('Sel', m('Percent_IntInt', A=m('Add_IntInt', A=get('Sel'), B=n - 1), B=n)), s2d('click', .4)), lambda: when(kk(2), lambda: (put('Sel', m('Percent_IntInt', A=m('Add_IntInt', A=get('Sel'), B=1), B=n)), s2d('click', .4))))
        over = lambda i: AND(lt(m('Abs', A=sub(get('MY'), y0 + i * MENU_D)), MENU_D * .5), lt(get('MX'), .56)); anyov = OR(*[over(i) for i in range(n)])
        for i in range(n): when(AND(moved, over(i), NOT(eqi(get('Sel'), i))), lambda i=i: (put('Sel', i), s2d('click', .4)))
        click = AND(hit('LeftMouseButton'), anyov)
        def act_(i):
            f, lf, rt, _ = L[i]
            if not lf: when(OR(kk(5), click), f)
            else: when(OR(kk(3), AND(click, lt(get('MX'), .335))), lf, lambda: when(OR(kk(4), kk(5), click), rt))
        def chain(i): act_(i) if i == n - 1 else when(eqi(get('Sel'), i), lambda: act_(i), lambda: chain(i + 1))
        if p in (2, 4): when(back, lambda: goto_(p - 1, 2 if p == 2 else 1), lambda: chain(0))
        elif p == 3: when(back, lambda: (pause('false'), put('Menu', 0)), lambda: chain(0))
        else: when(get('FStart'), start_play, lambda: chain(0))
    def menu():
        def pick(p): page(p) if p == 4 else when(eqi(get('Menu'), p), lambda: page(p), lambda: pick(p + 1))
        pick(1); put('FKey', 0)
    def live(): when(gt(get('Over'), 0.), ending, lambda: when(back, lambda: (goto_(3), pause('true'), put('FKey', 0)), playing))
    when(NOT(get('Boot')), boot, lambda: when(eqi(get('Menu'), 0), live, menu))
    yield 2
    # ---- on screen
    e = ev('ReceiveDrawHUD'); W, Hh = BL.find_output_pin(e, 'SizeX'), BL.find_output_pin(e, 'SizeY'); cur['p'] = [BL.find_then_pin(e)]; W = m('Conv_IntToDouble', InInt=W); Hh = m('Conv_IntToDouble', InInt=Hh); H_ = EN + 'HUD.'; font = '/Engine/EngineFonts/RobotoDistanceField.RobotoDistanceField'; unit = mul(Hh, .000926)
    c4 = lambda r, g_, b, a: m('MakeColor', R=r, G=g_, B=b, A=a)
    def text(s, y, size, c, x=None):
        ts = fn(H_ + 'GetTextSize', Text=s, Font=font, Scale=mul(unit, size)); 
        do(fn(H_ + 'DrawText', Text=s, TextColor=c, ScreenX=x if x is not None else sub(mul(W, .5), mul(res(ts, 'OutWidth'), .5)), ScreenY=mul(Hh, y), Font=font, Scale=mul(unit, size), bScalePosition='false'))
    rect = lambda c, x, y, w, h: do(fn(H_ + 'DrawRect', RectColor=c, ScreenX=x, ScreenY=y, ScreenW=w, ScreenH=h))
    def pic(t_, x, y, w, h, uv=(0., 0., 1., 1.), c=None): do(fn(H_ + 'DrawTexture', Texture=ROOT + '/Tex/T_ui_%s.T_ui_%s' % (t_, t_), ScreenX=x, ScreenY=y, ScreenW=w, ScreenH=h, TextureU=uv[0], TextureV=uv[1], TextureUWidth=uv[2], TextureVHeight=uv[3], TintColor=c or c4(1., 1., 1., 1.), BlendMode='BLEND_Translucent', Scale=1., bScalePosition='false', Rotation=0.))
    def word(n, x, y, h, c, mid=False): u_ = UI[n]; hh = mul(Hh, h); ww = mul(hh, u_[4]); pic('words', sub(mul(W, x), mul(ww, .5)) if mid else mul(W, x), sub(mul(Hh, y), mul(hh, .5)), ww, hh, u_[:4], c)
    cream = lambda a=.62: c4(.86, .78, .62, a); gold = c4(1., .74, .30, 1.)
    def draw_page(p):
        NM = {1: ['PLAY', 'DIFFICULTY', 'SETTINGS', 'QUIT'], 2: ['BRIGHTNESS', 'SOUND', 'MOUSE SPEED', 'HEAD MOVEMENT', 'BACK'], 3: ['RESUME', 'SETTINGS', 'START AGAIN', 'QUIT TO MENU']}; NM[4] = NM[2]; L = PAGES[p]; y0 = MENU_Y[p]
        if p > 2: rect(c4(0., 0., 0., .62), 0., 0., W, Hh)
        pic('shade', 0., 0., W, Hh)
        if p == 1: pic('logo', mul(W, .035), mul(Hh, .045), mul(Hh, .80), mul(Hh, .44))
        elif p == 3: word('PAUSED', .075, .30, .13, c4(.80, .10, .07, 1.))
        else: word('SETTINGS', .075, .24, .12, c4(.80, .10, .07, 1.))
        for i, n in enumerate(NM[p]):
            y = y0 + i * MENU_D; on = eqi(get('Sel'), i); st_ = L[i][3]
            when(on, lambda n=n, y=y: (pic('nose', mul(W, .046), mul(Hh, y - .017), mul(Hh, .034), mul(Hh, .034)), word(n, .075, y, .074, gold)), lambda n=n, y=y: word(n, .078, y, .064, cream()))
            if st_ in ('Diff', 'Bob'):
                opt = ['EASY', 'NORMAL', 'HARD'] if st_ == 'Diff' else ['OFF', 'ON']
                for k, o in enumerate(opt): when(eqi(get(st_), k), lambda o=o, y=y: word(o, .345, y, .064, c4(.92, .16, .10, 1.)))
            elif st_:
                top = {q[0]: q[1] for q in SETS}[st_]; f_ = mul(I2D(get(st_)), 1. / top); rect(c4(.5, .45, .36, .35), mul(W, .345), mul(Hh, y - .004), mul(W, .17), mul(Hh, .008)); rect(c4(.85, .14, .09, 1.), mul(W, .345), mul(Hh, y - .004), mul(mul(W, .17), f_), mul(Hh, .008)); pic('nose', add(mul(W, .345), sub(mul(mul(W, .17), f_), mul(Hh, .013))), mul(Hh, y - .013), mul(Hh, .026), mul(Hh, .026))
        small = lambda t_, y: text(t_, y, .78, c4(.80, .76, .66, .8), mul(W, .078))
        if p == 1:
            for k, t_ in enumerate(('The clowns are slower and notice you later. You can run for longer.', 'The way the show is meant to be.', 'Fast, sharp-eyed clowns. Very little breath to spare.')): when(AND(eqi(get('Sel'), 1), eqi(get('Diff'), k)), lambda t_=t_: small(t_, .865))
            small('WASD  move     MOUSE  look     SHIFT  run     E  use, hide     F  torch     SPACE  hold your breath     ESC  pause', .935)
        elif p in (2, 4): when(eqi(get('Sel'), 0), lambda: small('Turn it up until you can just make out the stripes on the tent wall.', .865)); when(eqi(get('Sel'), 3), lambda: small('The gentle up and down of walking. Turn it off if it makes you dizzy.', .865))
        pic('nose', sub(mul(W, get('MX')), mul(Hh, .009)), sub(mul(Hh, get('MY')), mul(Hh, .009)), mul(Hh, .018), mul(Hh, .018), c=c4(1., .85, .7, .85))
    def draw_menu():
        def pick(p): draw_page(p) if p == 4 else when(eqi(get('Menu'), p), lambda: draw_page(p), lambda: pick(p + 1))
        pick(1)
    def hud():
        left = lambda t_: text(t_, .93, .75, c4(.9, .72, .45, .75), mul(W, .03))
        when(get('GenOn'), lambda: left('GET TO THE GATE'), lambda: when(m('GreaterEqual_IntInt', A=get('Fuses'), B=4), lambda: left('START THE GENERATOR'), lambda: left(res(fn('/Script/Engine.KismetStringLibrary.BuildString_Int', AppendTo='', Prefix='FUSES  ', InInt=get('Fuses'), Suffix=' / 4')))))
        when(NOT(get('Hiding')), lambda: rect(c4(.9, .9, .85, .32), sub(mul(W, .5), mul(unit, 1.5)), sub(mul(Hh, .5), mul(unit, 1.5)), mul(unit, 3.), mul(unit, 3.)))
        when(gt(get('MsgT'), 0.), lambda: text(get('Msg'), .80, .95, c4(.95, .90, .80, clamp(get('MsgT'), 0., 1.))))
        me2 = res(fn(GP + '.GetPlayerCharacter', PlayerIndex=0))
        def prompt():
            o = res(fn(EN + 'Actor.K2_GetActorLocation', self=me2)); fz, fd = near('Fuse', o); bx, bd = near('Hide', o); gn, gd = near('Gen', o)
            when(get('Hiding'), lambda: (text('E  get out      SPACE  hold your breath', .88, .75, c4(.8, .8, .75, .8)), rect(c4(.8, .75, .65, .5), mul(W, .44), mul(Hh, .925), mul(mul(W, .12), get('Breath')), mul(Hh, .005))), lambda: when(AND(val(fz), lt(fd, 190.)), lambda: text('E  take the fuse', .60, .85, c4(1., .8, .45, .95)), lambda: when(AND(lt(gd, 230.), NOT(get('GenOn'))), lambda: text('E  start the generator', .60, .85, c4(1., .8, .45, .95)), lambda: when(AND(lt(bd, 190.), NOT(get('GenOn'))), lambda: text('E  hide', .60, .85, c4(.85, .85, .8, .9))))))
        when(val(me2), prompt)
        when(lt(get('Stam'), .98), lambda: rect(c4(.8, .3, .2, .6), mul(W, .44), mul(Hh, .955), mul(mul(W, .12), get('Stam')), mul(Hh, .004)))
        when(AND(state(3), get('Hiding')), lambda: text('HOLD YOUR BREATH', .70, 1.1, c4(.95, .2, .12, .9)))
    def fin():
        dark = lambda a: rect(c4(0., 0., 0., a), 0., 0., W, Hh); keys = lambda a_, b_: (text('ENTER  ' + a_ + '          ESC  main menu', .80, .85, c4(.8, .75, .65, .85)))
        def dead():
            dark(clamp(mul(sub(get('Over'), 1.25), 2.2), 0., 1.))
            def words():
                word('THE SHOW GOES ON', .5, .40, .13, c4(.78, .08, .05, 1.), True)
                for k, t_ in ((1, 'He hunts by sight. Put out the torch, break away around a corner, then hide.'), (2, 'It hangs above the workshop. Get in, get the fuse, get out. It will not follow you far.'), (3, 'She is blind. Walk slowly through the gap, and touch nothing that glows.'), (4, 'Do not look back. Hold SHIFT all the way: left out of the door, left at the end, and out through the gate.')): when(eqi(get('Who'), k), lambda t_=t_: text(t_, .56, .95, c4(.80, .76, .66, .95)))
                keys('try again', '')
            when(gt(get('Over'), 1.8), words)
        def free():
            dark(clamp(mul(sub(get('Over'), 7.9), 1.1), 0., 1.))
            def words():
                word('YOU GOT OUT', .5, .38, .14, c4(.95, .84, .62, 1.), True); text('The balloon came with you.', .52, 1.05, c4(.80, .30, .24, .95)); mn = m('FTrunc', A=mul(get('PlayT'), 1. / 60.)); B1 = res(fn('/Script/Engine.KismetStringLibrary.BuildString_Int', AppendTo='Your time:  ', Prefix='', InInt=mn, Suffix=' min ')); B2 = res(fn('/Script/Engine.KismetStringLibrary.BuildString_Int', AppendTo=B1, Prefix='', InInt=m('FTrunc', A=sub(get('PlayT'), mul(I2D(mn), 60.))), Suffix=' s')); text(B2, .61, .85, c4(.8, .75, .65, .8)); keys('play again', '')
            when(gt(get('Over'), 9.2), words)
        when(state(4), dead, free)
    when(gt(I2D(get('Menu')), .5), draw_menu, lambda: when(gt(get('Over'), 0.), fin, hud))
    try_(lambda: tick_paused(bp)); ok = BL.compile_blueprint(bp); try_(lambda: tick_paused(bp)); log('brain compiled', ok, 'problems', len(bad), bad[:30]); log('  errors', [(names.get(n.get_name()) or n.get_name()) for n in g.list_nodes_with_errors()][:30]); EAL.save_asset(path, False); yield 30
    d_ = cdo('BP_TentMode')
    if str(d_.get_editor_property('hud_class')).find('BP_TentDirector') < 0: d_.set_editor_property('hud_class', BL.generated_class(EAL.load_asset(path))); BL.compile_blueprint(EAL.load_asset(ROOT + '/BP_TentMode')); EAL.save_asset(ROOT + '/BP_TentMode', False); log('  game mode points at the logic again')
    unreal.SystemLibrary.collect_garbage(); yield 60; log('  after build', mem())
def job_probe():
    log('graph editor', [x for x in dir(unreal.BlueprintGraphEditor) if x[0] != '_']); log('library', [x for x in dir(BL) if x[0] != '_']); log('subobject', [x for x in dir(unreal.SubobjectDataBlueprintFunctionLibrary) if x[0] != '_'][:60]); yield 1

# ---------- pictures and play-tests ----------
SHOTS = {'ring': (-7.8, -.5, 1.65, 0, .4, 2.6), 'corridor': (-11, 9, 1.65, -11, -5, 1.6), 'dressing': (-14.5, 10, 1.65, -21, 6, 1.2), 'gen': (14.2, -4, 1.65, 20, -9, 1), 'cages': (14, 4, 1.65, 20.5, 10, 1.1), 'gate': (0, 9.6, 1.65, 0, 14, 1.5), 'clown': (14.6, 7.2, 1.5, 17, 8, 1.5)}
def job_shots(*names):
    names = names[0] if names else None; I = INFO(); con('r.ScreenPercentage 100'); t = light(P(0, 0, 0), (1, .89, .77), 60, 2600, 'TestTorch', True, unreal.SpotLight, None, 2, .55); l = t.get_component_by_class(unreal.SpotLightComponent); l.set_editor_property('outer_cone_angle', 27.); l.set_editor_property('inner_cone_angle', 9.)
    for n, s in SHOTS.items():
        if names and n not in names: continue
        a, b = P(*s[:3]), P(*s[3:]); r = unreal.MathLibrary.find_look_at_rotation(a, b); UES.set_level_viewport_camera_info(a, r); rt = r.get_right_vector() if hasattr(r, 'get_right_vector') else unreal.MathLibrary.get_right_vector(r); t.set_actor_location_and_rotation(a + rt * 16 + V(0, 0, -18), r, False, False); yield 50
        f = os.path.join(OUT, n + '.png')
        if os.path.exists(f): os.remove(f)
        unreal.AutomationLibrary.take_high_res_screenshot(1280, 720, f)
        for _ in range(400):
            yield 2
            if os.path.exists(f): break
        log('shot', n, os.path.exists(f)); yield 8
    EAS.destroy_actor(t); yield 2
def snap(w, n): con('HighResShot 1280x720 filename="%s"' % os.path.join(OUT, n + '.png').replace('\\', '/'), w)
def begin(start=True):
    LES.editor_request_begin_play(); w = None
    for _ in range(600):
        yield 1; w = UES.get_game_world()
        if w and unreal.GameplayStatics.get_player_pawn(w, 0): break
    yield 40
    if start: unreal.GameplayStatics.get_player_controller(w, 0).get_hud().set_editor_property('FStart', True); yield 20
    begin.w = w; begin.p = unreal.GameplayStatics.get_player_pawn(w, 0); begin.c = unreal.GameplayStatics.get_player_controller(w, 0); begin.d = begin.c.get_hud(); begin.k = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn) if 'BP_Clown' in x.get_name()][0]
def st():
    d = begin.d; g = d.get_editor_property; k = begin.k.get_actor_location(); p = begin.p.get_actor_location(); return ('goal (%.0f,%.0f,%.0f) move %s ' % (g('Goal').x, g('Goal').y, g('Goal').z, str(begin.k.get_controller().get_move_status()).split('.')[-1][:12])) + 'state %s fuses %s hidden %s see %.2f dist %.0f T %.1f lost %.1f over %.2f gate %.2f anim %s clown (%.0f,%.0f,%.0f) v%.0f me (%.0f,%.0f,%.0f)' % (g('State'), g('Fuses'), g('Hiding'), g('SeeT'), g('Dist'), g('T'), g('LostT'), g('Over'), g('GateT'), g('Anim'), k.x, k.y, k.z, begin.k.get_velocity().length(), p.x, p.y, p.z)
def job_menu():
    """walk through every menu page by its own keys and take pictures"""
    for _ in begin(False): yield _
    d, w = begin.d, begin.w; g = d.get_editor_property; q = lambda: 'menu %s row %s | difficulty %s brightness %s sound %s mouse %s head %s | paused %s' % (g('Menu'), g('Sel'), g('Diff'), g('Bri'), g('Vol'), g('Mou'), g('Bob'), unreal.GameplayStatics.is_game_paused(w)); b0 = [g(x[0]) for x in SETS]
    def press(*ks):
        for k in ks: d.set_editor_property('FKey', k); yield 6
    yield 120; log('  title', q()); snap(w, 'm_title'); yield 30
    for _ in press(2, 4): yield _
    log('  difficulty +1', q()); snap(w, 'm_diff'); yield 30
    for _ in press(3, 2, 5, 4): yield _
    log('  settings, brightness +1', q()); snap(w, 'm_settings'); yield 30
    for _ in press(3, 2, 3, 4, 2, 4, 3, 2, 5, 5, 6): yield _
    log('  back at title', q(), 'settings unchanged', b0 == [g(x[0]) for x in SETS])
    for _ in press(1, 1, 5): yield _
    yield 60; log('  playing', q(), 'view', begin.c.get_view_target().get_name()); snap(w, 'm_start'); yield 30; t0 = g('PlayT')
    for _ in press(6): yield _
    yield 20; t1 = g('PlayT'); yield 40; log('  paused', q(), 'time stands still', g('PlayT') == t1, 'was running', t1 > t0); snap(w, 'm_pause'); yield 30
    for _ in press(2, 5, 6): yield _
    log('  pause settings and back', q())
    for _ in press(6): yield _
    yield 40; log('  resumed', q(), g('PlayT') > t1); LES.editor_request_end_play(); yield 60
def job_play(a=None):
    """each test puts the player somewhere and watches what the game does"""
    a = a or ['roam']; I = INFO()
    for _ in begin(): yield _
    d, p, k, w, c = begin.d, begin.p, begin.k, begin.w, begin.c; log('PLAY', d and d.get_class().get_name(), p.get_class().get_name(), k and k.get_name(), k and k.get_controller())
    def goto(x, y, yaw=None):
        p.set_actor_location(P(x, y, 1.0), False, True)
        if yaw is not None: c.set_control_rotation(R(0, yaw))
    def wait(T, every=2., f=None, stop=None):
        t0 = time.time(); nx = every; n = 0
        while time.time() - t0 < T:
            yield 0; n += 1
            if f: f()
            if time.time() - t0 > nx: nx += every; log('  ', st())
            if stop and stop(): break
        wait.fps = n / max(.01, time.time() - t0)
    for tname in a:
        log('TEST', tname)
        if tname in ('stuck', 'stucknear'):
            goto(*((-17, 10) if tname == 'stuck' else (3.5, 1.5))); d.set_editor_property('Hiding', False); k.set_actor_location(V(345.6, -596.8, 100.2), False, True); L_ = V(345.6, -596.8, 100.2); t0 = time.time(); free_ = None; n = 0
            while time.time() - t0 < 12:
                yield 0; d.set_editor_property('SeeT', 0.); d.set_editor_property('State', 0); d.set_editor_property('Goal', V(500, -100, 50)); d.set_editor_property('T', 0.); q = k.get_actor_location()
                if free_ is None and (q - L_).length() > 110: free_ = time.time() - t0
                if int(time.time() - t0) > n: n += 1; log('   clown (%.0f,%.0f) v%.0f' % (q.x, q.y, k.get_velocity().length()))
                if d.get_editor_property('Over') > 0: break
            log('  result', tname, 'free after %.1f s' % free_ if free_ else 'STILL STUCK')
        if tname == 'roam':
            for _ in wait(16): yield _
            snap(w, 'p_roam'); yield 20; log('fps', round(wait.fps))
        if tname in ('pupsneak', 'puptouch', 'pupescape', 'puprun'):
            pu = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn) if 'BP_Pupp' in x.get_name()][0]; k.set_actor_location(P(18, -9, 1.), False, True); ge = d.get_editor_property; loc_ = lambda a: a.get_actor_location(); aim = lambda z=70, c0=1: c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(loc_(p) + V(0, 0, 72), loc_(pu) + V(0, 0, z))); goto(-7.9, .7); yield 10; aim()
            path = {'pupsneak': [(-4.4, .75), (-2.75, .3), (-2.55, -1.0), (-2.5, -1.3)], 'puptouch': [(-4.4, .75), (-2.75, .3), (-1.2, -.1), (-.9, -.9), (-.7, -1.4)], 'pupescape': [(-5.5, .2), (-4.6, -2.0), (-5.5, .2), (-8.6, .3), (-11, .3), (-11, 6)], 'puprun': [(-5.5, .6), (-4.0, .8), (-3.0, .6)]}[tname]; t0 = time.time(); n = 0; sn = 0; mind = 9e9
            while time.time() - t0 < 24:
                yield 0; t = time.time() - t0; ov = ge('Over'); tgt = P(*path[0], .9) if path else None; mind = min(mind, ge('PD'))
                if ov == 0:
                    if tname != 'pupescape' or sn: aim()
                    d.set_editor_property('FShift', tname == 'puprun' or (tname == 'pupescape' and ge('PS') > 0))
                    if tgt: g_ = V(tgt.x - loc_(p).x, tgt.y - loc_(p).y, 0); path.pop(0) if g_.length() < 25 else p.add_movement_input(g_, 1., False)
                if sn == 0 and t > 1.2 and tname == 'pupsneak': snap(w, 'q_ring'); sn = 1
                if sn == 1 and tname == 'pupsneak' and not path: snap(w, 'q_close'); sn = 2; d.set_editor_property('FE', True); path = [(-2.55, -1.0), (-2.75, .3), (-4.4, .75), (-7.9, .5), (-11, .3)]
                if sn == 0 and ge('PS') == 1 and ge('PT') > .5: snap(w, 'q_alarm'); sn = 1
                if sn == 1 and ge('PS') == 2 and ge('PT') > .5 and tname != 'pupsneak': snap(w, 'q_hunt'); sn = 2
                if ov > .75 and sn < 3: snap(w, 'q_caught'); sn = 3
                if int(t) > n: n = int(t); log('   PS %s PT %.1f PD %.0f flat %.0f alarm %.2f touch %s fuses %s over %.1f clown state %s pup (%.0f,%.0f) v%.0f me (%.0f,%.0f) v%.0f' % (ge('PS'), ge('PT'), ge('PD'), ge('PFlat'), ge('Alarm'), ge('PTouch'), ge('Fuses'), ov, ge('State'), loc_(pu).x, loc_(pu).y, pu.get_velocity().length(), loc_(p).x, loc_(p).y, p.get_velocity().length()))
                if ov > 2.4 or (not path and tname == 'pupsneak' and sn == 2 and t > 11): break
            log('  result', tname, 'caught' if ge('Over') > 0 else 'safe', 'fuses', ge('Fuses'), 'closest %.0f' % mind, 'her state', ge('PS')); yield 10
        if tname in ('final', 'finalwalk', 'finalstop', 'finalquiet'):
            ce = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn) if 'BP_Centi' in x.get_name()][0]; ge = d.get_editor_property; loc_ = lambda a: a.get_actor_location(); goto(18.2, -9); d.set_editor_property('Fuses', 4); yield 15; d.set_editor_property('FE', True); yield 5; log('  gen', ge('GenOn')); path = [(14.5, -7.5), (11.2, -7.4), (11, 9.6), (9.6, 11), (.4, 11), (0, 13), (0, 17)] if tname != 'finalstop' else [(14.5, -7.5), (11.2, -7.4), (11, -5.5)]
            t0 = time.time(); n = 0; mind = 9e9; near_ = 0; sh = ['c_far', 'c_mid', 'c_near', 'c_caught'] if tname == 'finalquiet' else []; fr = 0; look = 0
            while time.time() - t0 < 40:
                yield 0; t = time.time() - t0; ov = ge('Over'); fr += 1; D = ge('CD')
                if ge('CS') == 3: mind = min(mind, D)
                if ov == 0:
                    if ge('CS') > 1 and (tname == 'finalstop' or D < 900): c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(loc_(p) + V(0, 0, 72), loc_(ce) + V(0, 0, 60))); look += 1
                    elif path: c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(loc_(p) + V(0, 0, 72), P(*path[0], 1.4))); look = 0
                    d.set_editor_property('FShift', tname != 'finalwalk')
                    if path and t > .8: tgt = P(*path[0], .9); g_ = V(tgt.x - loc_(p).x, tgt.y - loc_(p).y, 0); path.pop(0) if g_.length() < 40 else p.add_movement_input(g_, 1., False)
                for nm, ok in (('c_far', ge('CS') == 3 and look > 8 and D < 850), ('c_mid', ge('CS') == 3 and look > 8 and D < 560), ('c_near', ge('CS') == 3 and look > 8 and D < 330), ('c_caught', ge('State') == 4 and ov > .8)):
                    if ok and nm not in sh: sh.append(nm); snap(w, nm + ('' if tname == 'finalstop' or nm == 'c_caught' else '_run')); break
                if int(t) > n: n = int(t); log('   CS %s CD %.0f stam %.2f gate %.2f over %.1f centi (%.0f,%.0f) v%.0f me (%.0f,%.0f) v%.0f fps %d' % (ge('CS'), D, ge('Stam'), ge('GateT'), ov, loc_(ce).x, loc_(ce).y, ce.get_velocity().length(), loc_(p).x, loc_(p).y, p.get_velocity().length(), fr)); fr = 0
                if ge('State') == 5:
                    for nm, at_ in (('e_shut', 1.2), ('e_slam', 2.2), ('e_balloon', 7.2), ('e_text', 10.2)):
                        if ov > at_ and nm not in sh: sh.append(nm); snap(w, nm); break
                if ov > (11 if ge('State') == 5 else 2.4): break
            log('  result', tname, {4: 'caught', 5: 'WON'}.get(ge('State'), 'still running'), 'after %.1f s' % (time.time() - t0), 'closest %.0f' % mind); yield 10
        if tname in ('finalspeed', 'finalab'):   # what costs the time? centipede standing in view, one thing switched off at a time
            ce = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn) if 'BP_Centi' in x.get_name()][0]; sg = [a for i in range(SEGN + 1) for a in unreal.GameplayStatics.get_all_actors_with_tag(w, 'Seg%d' % i)]; con('r.VSync 0', w); con('t.MaxFPS 0', w); k.set_actor_location(P(-19, 11, 1.2), False, True); goto(11, 3); c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(P(11, 3, 1.6), P(11, -4, 1.2))); yield 60
            def fps(n):
                t0 = time.time(); f_ = 0; worst = 0; l_ = t0
                while time.time() - t0 < 2.5: yield 0; f_ += 1; q = time.time(); worst = max(worst, q - l_); l_ = q
                log('  %-34s %3d fps, longest frame %d ms' % (n, f_ / 2.5, worst * 1000))
            for _ in fps('empty corridor'): yield _
            ce.set_actor_location(P(11, -2, 1.05), False, True); ce.set_actor_rotation(R(0, -90), True); ce.set_actor_hidden_in_game(False)
            for i, a in enumerate(sg): a.set_actor_hidden_in_game(False); a.set_actor_location(P(11, -2.5 - .37 * i, .03), False, True); a.set_actor_rotation(R(0, -90), False)
            yield 60
            if tname == 'finalab':
                for j in range(12):
                    on = j % 2 == 1; ce.set_actor_hidden_in_game(not on); [z.set_actor_hidden_in_game(not on) for z in sg]; yield 10
                    for _ in fps('ON' if on else 'off'): yield _
                continue
            for n, f1, f2 in (('centipede in view', None, None), ('again', None, None), ('tail hidden', lambda: [a.set_actor_hidden_in_game(True) for a in sg], lambda: [a.set_actor_hidden_in_game(False) for a in sg]), ('tail without shadows', lambda: [a.get_component_by_class(unreal.MeshComponent).set_cast_shadow(False) for a in sg], None), ('no shadows at all', lambda: ce.mesh.set_cast_shadow(False), lambda: ce.mesh.set_cast_shadow(True)), ('body hidden', lambda: ce.set_actor_hidden_in_game(True), lambda: ce.set_actor_hidden_in_game(False))):
                f1 and f1(); yield 20
                for _ in fps(n): yield _
                f2 and f2()
        if tname in ('spider', 'spiderrun', 'spiderhide'):
            sp = [x for x in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.Pawn) if 'BP_Spider' in x.get_name()][0]; sx, sy = I['spider']; k.set_actor_location(P(18, 9, 1.), False, True); yield 5; aim = lambda z: c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(p.get_actor_location() + V(0, 0, 72), sp.get_actor_location() + V(0, 0, z)))
            q = lambda: 'SS %s ST %.1f SD %.0f flat %.0f in %s over %.2f spider (%.0f,%.0f,%.0f) v%.0f me (%.0f,%.0f)' % (d.get_editor_property('SS'), d.get_editor_property('ST'), d.get_editor_property('SD'), d.get_editor_property('SFlat'), d.get_editor_property('SIn'), d.get_editor_property('Over'), *[getattr(sp.get_actor_location(), z) for z in 'xyz'], sp.get_velocity().length(), p.get_actor_location().x, p.get_actor_location().y)
            goto(sx + 3.6, sy + 1.9); aim(215); yield 60; snap(w, 's_hang'); yield 40; log('  hanging', q()); goto(sx + 2.6, sy + 1.2); t0 = time.time(); shots = [(.30, 's_fall'), (.62, 's_land'), (1.15, 's_roar'), (1.75, 's_hunt')]; hidden = False; n = 0
            while time.time() - t0 < (9 if tname == 'spider' else 16):
                yield 0; t = time.time() - t0; ov = d.get_editor_property('Over')
                if ov == 0 and tname != 'spiderrun': aim(120 if t < .5 else 60)
                if tname == 'spider' and shots and d.get_editor_property('SS') >= 1 and d.get_editor_property('ST') + (1.3 if d.get_editor_property('SS') == 2 else 0) > shots[0][0]: snap(w, shots.pop(0)[1])
                if tname == 'spider' and t > .9 and ov == 0: p.add_movement_input(V(1, .4, 0), 1., False)
                if tname == 'spiderrun' and t > .7: d.set_editor_property('FShift', True); g_ = P(-10.5, -8, 1) - p.get_actor_location(); p.add_movement_input(g_, 1., False) if g_.length() > 60 else None
                if tname == 'spiderhide' and t < .1 and not hidden: hidden = True; goto(-20.6, -6); yield 6; d.set_editor_property('FE', True)
                if ov > .75 and not hidden and tname == 'spider': hidden = True; snap(w, 's_caught')
                if int(t * 1.5) > n: n = int(t * 1.5); log('  ', q())
                if ov > 2.4: break
            log('  result', tname, 'caught' if d.get_editor_property('Over') > 0 else 'safe', 'back on ceiling' if d.get_editor_property('SS') == 0 else ''); snap(w, 's_end'); yield 20
        if tname == 'speed':
            con('r.VSync 0', w); con('t.MaxFPS 0', w)
            for n, x, y, l in (('ring', -7.5, -.5, (0, .4)), ('corridor', -11, 9, (-11, -5)), ('cages with clown', 14.5, 4, (18, 9))):
                goto(x, y); a_ = P(x, y, 1.6); b_ = P(l[0], l[1], 1.4); c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(a_, b_)); d.set_editor_property('SeeT', 0.); d.set_editor_property('State', 0); yield 40
                for _ in wait(3, 99): yield _
                log('  speed', n, round(wait.fps), 'fps'); snap(w, 'p_' + n.split()[0]); yield 20
        if tname == 'fuses':
            for x, y, z in I['fuses']: goto(x + (1. if x < 0 else -1.), y); yield 20; d.set_editor_property('FE', True); yield 20; log('  ', st())
            goto(18.2, -9); yield 20; d.set_editor_property('FE', True); yield 20; log('  gen', d.get_editor_property('GenOn'))
            for _ in wait(5): yield _
            goto(0, 11.2, -90); yield 10; snap(w, 'p_gate'); yield 30
            d.set_editor_property('FShift', True)
            for _ in wait(12, 1, lambda: p.add_movement_input(V(0, -1, 0), 1., False), lambda: d.get_editor_property('Over') > 0): yield _
            log('  won?', d.get_editor_property('State') == 5); yield 60; snap(w, 'p_won'); yield 30
        if tname == 'chase':
            goto(17, 3, -90); k.set_actor_location_and_rotation(P(17, 10.5, 1.0), R(0, 90), False, True); c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(p.get_actor_location(), k.get_actor_location())); sn = [0]
            def f():
                c.set_control_rotation(unreal.MathLibrary.find_look_at_rotation(p.get_actor_location(), k.get_actor_location())) if d.get_editor_property('Over') == 0 else None
                if d.get_editor_property('State') == 1 and d.get_editor_property('Dist') < 420 and not sn[0]: sn[0] = 1; snap(w, 'p_chase')
                if d.get_editor_property('Over') > .55 and sn[0] < 2: sn[0] = 2; snap(w, 'p_caught')
            for _ in wait(20, 1, f, lambda: d.get_editor_property('Over') > 2.5): yield _
            snap(w, 'p_over'); yield 30
        if tname in ('hide', 'hidebreath'):
            hx, hy, hyaw = I['hides'][5]; r = math.radians(hyaw); goto(hx + math.cos(r), hy + math.sin(r)); k.set_actor_location(P(15, 8, 1.2), False, True); yield 10; d.set_editor_property('FE', True); yield 15; log('  ', st()); d.set_editor_property('State', 2); d.set_editor_property('Goal', P(hx + 2.5 * math.cos(r), hy + 2.5 * math.sin(r), 1)); d.set_editor_property('T', 0.); sn = [0]
            def f():
                pk = d.get_editor_property('State') == 3; d.set_editor_property('FSpace', pk and tname == 'hidebreath')
                if pk and d.get_editor_property('LostT') > 1. and not sn[0]: sn[0] = 1; snap(w, 'p_' + tname)
            for _ in wait(30, 2, f, lambda: d.get_editor_property('Over') > 1 or (sn[0] and d.get_editor_property('State') == 0)): yield _
            log('  survived', d.get_editor_property('Over') == 0)
            if d.get_editor_property('Over') == 0: d.set_editor_property('FE', True); yield 25; log('  got out', st()); snap(w, 'p_out'); yield 25
    LES.editor_request_end_play(); yield 60
def job_who():
    log('in editor', [(a.get_actor_label(), a.get_class().get_path_name(), str(a.get_actor_location())) for a in EAS.get_all_level_actors() if isinstance(a, unreal.Pawn)])
    for _ in begin(): yield _
    log('in play', [(a.get_name(), a.get_class().get_path_name(), str(a.get_actor_location())) for a in unreal.GameplayStatics.get_all_actors_of_class(begin.w, unreal.Pawn)], begin.w.get_path_name()); LES.editor_request_end_play(); yield 60
def nav_report(w, tag):
    N = unreal.NavigationSystemV1; ns = N.get_navigation_system(w); log(tag, 'nav', ns, [(a.get_name(), a.get_class().get_name()) for a in unreal.GameplayStatics.get_all_actors_of_class(w, unreal.NavigationData)])
    a, b = P(17, 8, 1), P(-17, 10, 1); q = N.find_path_to_location_synchronously(w, a, b); log(tag, 'path', q and q.is_valid(), q and q.is_partial(), q and [(round(x.x), round(x.y), round(x.z)) for x in q.path_points][:20])
def navbox():
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.NavMeshBoundsVolume): EAS.destroy_actor(a)
    v = spawn(unreal.NavMeshBoundsVolume, V(0, -350, 130), None, 'WalkableArea', 'AI'); o, e = v.get_actor_bounds(False); log('  nav box made', e)
    k = max(e.x, 1.); v.set_actor_scale3d(V(2300 / k, 1800 / k, 200 / k)); o, e = v.get_actor_bounds(False); log('  nav box now', o, e)
def job_nav():
    navbox(); yield 30
    nav_report(world(), 'editor'); con('RebuildNavigation'); yield 400; nav_report(world(), 'rebuilt'); LES.save_current_level()
    for _ in begin(): yield _
    yield 100; nav_report(begin.w, 'play'); LES.editor_request_end_play(); yield 60
def job_diag():
    for _ in begin(): yield _
    N = unreal.NavigationSystemV1; w = begin.w; yield 60
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, 'Hide'):
        L = a.get_actor_location(); f = a.get_actor_forward_vector()
        for d in (95, 120):
            g = L + f * d; q = N.find_path_to_location_synchronously(w, P(17, 7, .1), g); log('  hide', a.get_actor_label() if hasattr(a, 'get_actor_label') else a.get_name(), d, (round(g.x), round(g.y)), q.is_valid(), q.is_partial(), [(round(x.x), round(x.y)) for x in q.path_points][-1:])
    for a in unreal.GameplayStatics.get_all_actors_with_tag(w, 'Node'):
        g = a.get_actor_location(); q = N.find_path_to_location_synchronously(w, P(17, 7, .1), g); log('  node', (round(g.x), round(g.y)), q.is_valid(), q.is_partial())
    k = begin.k; k.set_actor_location(V(1809, -487, 115), False, True); c = k.get_controller(); yield 30
    log('  move result', c.move_to_location(V(2050, -400, 0), 20.)); yield 90; log('  now', k.get_actor_location()); LES.editor_request_end_play(); yield 60
def job_step():
    # the ring's edge is too high to step over: tell the walking map
    b = find('kerb').get_bounds(); log('ring edge height', round(b.origin.z + b.box_extent.z), 'cm')
    for a in EAS.get_all_level_actors():
        if isinstance(a, unreal.RecastNavMesh):
            r = list(a.get_editor_property('nav_mesh_resolution_params')); log('  step heights before', [x.get_editor_property('agent_max_step_height') for x in r])
            for x in r: x.set_editor_property('agent_max_step_height', 15.)
            a.set_editor_property('nav_mesh_resolution_params', r); log('  after', [x.get_editor_property('agent_max_step_height') for x in a.get_editor_property('nav_mesh_resolution_params')])
    con('RebuildNavigation'); yield 200; N = unreal.NavigationSystemV1; w = world()
    for n, a_, b_ in (('N door to ring', (0, 11), (5, 1)), ('across', (-11, 0), (11, 0)), ('gen room to gate', (18, -9), (0, 16)), ('workshop to cages', (-17.6, -6), (17, 5)), ('dressing to ring fuse', (-17, 8), (-3.3, -1.6))):
        q = N.find_path_to_location_synchronously(w, P(*a_, .5), P(*b_, .5)); log('  path', n, q.is_valid(), 'partial' if q.is_partial() else 'complete', [(round(z.x), round(z.y)) for z in q.path_points])
    log('saved', LES.save_current_level())
UI = {"PLAY": [0.00391, 0.00781, 0.11523, 0.09766, 2.36], "DIFFICULTY": [0.12305, 0.00781, 0.25635, 0.09766, 5.25], "EASY": [0.3833, 0.00781, 0.11377, 0.09766, 2.33], "NORMAL": [0.50098, 0.00781, 0.18994, 0.09766, 3.89], "HARD": [0.69482, 0.00781, 0.12744, 0.09766, 2.61], "SETTINGS": [0.00391, 0.11328, 0.21436, 0.09766, 4.39], "QUIT": [0.22217, 0.11328, 0.11279, 0.09766, 2.31], "BRIGHTNESS": [0.33887, 0.11328, 0.27539, 0.09766, 5.64], "SOUND": [0.61816, 0.11328, 0.15186, 0.09766, 3.11], "MOUSE SPEED": [0.00391, 0.21875, 0.29932, 0.09766, 6.13], "HEAD MOVEMENT": [0.30713, 0.21875, 0.38037, 0.09766, 7.79], "ON": [0.69141, 0.21875, 0.06982, 0.09766, 1.43], "OFF": [0.76514, 0.21875, 0.08936, 0.09766, 1.83], "BACK": [0.8584, 0.21875, 0.11963, 0.09766, 2.45], "RESUME": [0.00391, 0.32422, 0.18311, 0.09766, 3.75], "START AGAIN": [0.19092, 0.32422, 0.28369, 0.09766, 5.81], "QUIT TO MENU": [0.47852, 0.32422, 0.31396, 0.09766, 6.43], "PAUSED": [0.79639, 0.32422, 0.17188, 0.09766, 3.52], "YOU GOT OUT": [0.00391, 0.42969, 0.28271, 0.09766, 5.79], "THE SHOW GOES ON": [0.29053, 0.42969, 0.4165, 0.09766, 8.53], "TRY AGAIN": [0.71094, 0.42969, 0.23047, 0.09766, 4.72], "MAIN MENU": [0.00391, 0.53516, 0.25781, 0.09766, 5.28], "PLAY AGAIN": [0.26562, 0.53516, 0.25195, 0.09766, 5.16]}
def job_mix():
    """one volume group for every sound (the SOUND setting turns it up and down), and an empty save file type"""
    p = ROOT + '/Snd/'
    if not EAL.does_asset_exist(p + 'SC_Game'): AT.create_asset('SC_Game', ROOT + '/Snd', unreal.SoundClass, unreal.SoundClassFactory())
    if not EAL.does_asset_exist(p + 'Mix'): AT.create_asset('Mix', ROOT + '/Snd', unreal.SoundMix, unreal.SoundMixFactory())
    c = EAL.load_asset(p + 'SC_Game'); n = 0
    for q in EAL.list_assets(ROOT + '/Snd'):
        a = EAL.load_asset(q.split('.')[0])
        if isinstance(a, unreal.SoundWave): a.set_editor_property('sound_class_object', c); EAL.save_loaded_asset(a); n += 1
    EAL.save_loaded_asset(c); EAL.save_loaded_asset(EAL.load_asset(p + 'Mix')); b = fresh('BP_Save', unreal.SaveGame); BL.compile_blueprint(b); EAL.save_asset(ROOT + '/BP_Save', False); log('volume group on', n, 'sounds'); yield 5
def put_extras(I):
    """cameras and lights for the menu and the ending, brightness, flickering lamps"""
    for a in EAS.get_all_level_actors():
        if a.get_actor_label() in ('MenuCam', 'EndCam', 'MenuLight', 'EndLight', 'EndBalloon', 'Bright'): EAS.destroy_actor(a)
    def cam_(n, a, b, fov):
        c = spawn(unreal.CameraActor, P(*a), unreal.MathLibrary.find_look_at_rotation(P(*a), P(*b)), n, 'Extras'); c.set_editor_property('tags', [n]); k = c.camera_component; k.set_editor_property('field_of_view', fov); k.set_editor_property('constrain_aspect_ratio', False)
    cam_('MenuCam', (-6.9, .75, 1.35), (.55, -.35, 1.75), 60.); cam_('EndCam', (.35, 19.0, 1.35), (0, 13, 1.35), 58.)
    a = light(P(-3.2, 1.2, 3.3), (.75, .88, 1), 70, 1100, 'MenuLight', True, unreal.SpotLight, unreal.MathLibrary.find_look_at_rotation(P(-3.2, 1.2, 3.3), P(.55, -2.6, 1.2)), 6, .5, 'MenuLight'); l = a.get_component_by_class(unreal.SpotLightComponent); l.set_editor_property('outer_cone_angle', 24.); l.set_editor_property('inner_cone_angle', 10.)
    a = light(P(1.2, 19.4, 2.5), (.72, .84, 1), 34, 1200, 'EndLight', True, unreal.SpotLight, unreal.MathLibrary.find_look_at_rotation(P(1.2, 19.4, 2.5), P(0, 13, 1.1)), 8, .6, 'EndLight'); l = a.get_component_by_class(unreal.SpotLightComponent); l.set_editor_property('outer_cone_angle', 27.); l.set_editor_property('inner_cone_angle', 12.)
    a = mesh('balloon', P(-.62, 17.4, -3), 0, .8, 'EndBalloon', 'Extras', 'EndBalloon', True)
    for a in EAS.get_all_level_actors():
        n = a.get_actor_label()
        if n == 'Look': q = a.get_editor_property('settings'); q.set_editor_property('override_auto_exposure_bias', True); q.set_editor_property('auto_exposure_bias', 1.9); a.set_editor_property('settings', q); a.set_editor_property('priority', 0.)
        if n in ('LampLight_1', 'LampLight_2', 'LampLight_4', 'LampLight_6'): a.set_editor_property('tags', ['Flick%d' % (1, 2, 4, 6).index(int(n[-1]))])
    p = spawn(unreal.PostProcessVolume, V(0, 0, 0), None, 'Bright', 'Extras'); p.set_editor_property('unbound', True); p.set_editor_property('priority', 1.); p.set_editor_property('blend_weight', .5); p.set_editor_property('tags', ['Bright']); q = p.get_editor_property('settings'); q.set_editor_property('override_auto_exposure_bias', True); q.set_editor_property('auto_exposure_bias', 3.9); p.set_editor_property('settings', q); log('  extras placed')
def job_place():
    put_extras(INFO())
    for a in EAS.get_all_level_actors():
        if a.get_actor_label().startswith('Node_') and a.get_actor_location().length() < 800: EAS.destroy_actor(a)
    put_clown(INFO()); put_spider(INFO()); put_pup(INFO()); put_centi(INFO()); yield 10; log('placed, saved', LES.save_current_level()); unreal.SystemLibrary.collect_garbage(); yield 10
def job_stop(): LES.editor_request_end_play(); yield 60

# ---------- runner ----------
_run = {}
def start(jobs):
    os.makedirs(OUT, exist_ok=True)
    if _run.get('h'): return
    todo = list(jobs); log('START', todo)
    if not EAL.does_asset_exist(LEVEL): LES.new_level(LEVEL)
    elif world().get_name() != 'Tent01': LES.load_level(LEVEL)
    con('t.IdleWhenNotForeground 0'); st_ = {'busy': False, 'fr': -1, 'g': None, 'wait': 30, 'name': ''}
    try_(lambda: unreal.get_default_object(unreal.load_class(None, '/Script/UnrealEd.EditorPerformanceSettings')).set_editor_property('bThrottleCPUWhenNotForeground', False))
    def tick(dt):
        if st_['busy']: return
        fr = unreal.SystemLibrary.get_frame_count()
        if fr == st_['fr']: return
        st_['fr'] = fr; st_['busy'] = True
        try: turn()
        finally: st_['busy'] = False
    def turn():
        try:
            if st_['wait'] > 0: st_['wait'] -= 1; return
            if st_['g'] is None:
                if not todo: log('ALL DONE'); unreal.unregister_slate_post_tick_callback(_run.pop('h')); return
                st_['name'] = todo.pop(0); nm, _, arg = st_['name'].partition(':'); log('job', st_['name']); fn = globals()['job_' + nm]; st_['g'] = iter((fn(arg.split(',')) if arg else fn()) or ())
            st_['wait'] = next(st_['g'])
        except StopIteration: st_['g'] = None; st_['wait'] = 5
        except Exception: log('ERROR in', st_['name'], traceback.format_exc()); st_['g'] = None; st_['wait'] = 5
    _run['h'] = unreal.register_slate_post_tick_callback(tick)
def job_save():
    log('saved', unreal.EditorLoadingAndSavingUtils.save_dirty_packages(True, True), 'unsaved left', [p.get_name() for p in list(unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages()) + list(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())]); yield 5
