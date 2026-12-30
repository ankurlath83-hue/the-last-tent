import json
s=open('base.py').read();UI=json.load(open('../ui/ui.json'))
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
# ---------- import: menu pictures, sound volume group
r("        elif f.endswith('_n.png'): x.set","        elif f.startswith('t_ui'): x.set_editor_property('compression_settings', TC.TC_EDITOR_ICON); x.set_editor_property('lod_group', unreal.TextureGroup.TEXTUREGROUP_UI); x.set_editor_property('mip_gen_settings', unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS); x.set_editor_property('never_stream', True)\n        elif f.endswith('_n.png'): x.set")
r("def job_place():\n","UI = "+json.dumps({k:[round(x,5) for x in v] for k,v in UI.items()})+'''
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
''')
r("LES.save_current_level(); log('game mode ready')","put_extras(INFO()); LES.save_current_level(); log('game mode ready')")
# ---------- variables
SETS="[('Diff', 2, 1), ('Bri', 8, 4), ('Vol', 10, 8), ('Mou', 10, 5), ('Bob', 1, 1)]"
r("def job_brain():\n","SETS = "+SETS+"   # setting, highest value, normal value\ndef job_brain():\n")
r("VARS = dict(State=it,","VARS = dict(Boot=bl, Menu=it, Sel=it, FKey=it, FStart=bl, MX=real, MY=real, PlayT=real, Who=it, WinS=it, AmbT=real, Hint=bl, **{q[0]: it for q in SETS}, **{'Fl%d' % i: act for i in range(4)}, State=it,")
r("'PCool', 'CS', 'CT', 'CD'):","'PCool', 'CS', 'CT', 'CD', 'Menu', 'Sel', 'FKey', 'FStart', 'WinS', 'PlayT', 'Diff', 'Bri', 'Vol', 'Mou', 'Bob'):")
r("    say = lambda s, t=4.:","""    I2D = lambda x: m('Conv_IntToDouble', InInt=x); D3 = lambda e, n, h: sel(eqi(get('Diff'), 0), e, sel(eqi(get('Diff'), 1), n, h))   # easy, normal, hard
    say = lambda s, t=4.:""")
r("    say('Find 4 fuses. Start the generator. Get out through the gate.', 9.)\n    # ---- every","    # ---- every")
# ---------- difficulty
r("OutRangeA=355., OutRangeB=540.","OutRangeA=D3(325., 355., 405.), OutRangeB=D3(480., 540., 640.)")
r("gt(get('CT'), 2.8), appear","gt(get('CT'), D3(3.4, 2.8, 1.7)), appear")
r("sel(get('GenOn'), -.06, -.14), .13)","sel(get('GenOn'), D3(-.05, -.06, -.085), D3(-.11, -.14, -.17)), D3(.16, .13, .10))")
r("sel(state(1), 415.,","sel(state(1), D3(375., 415., 455.),")
r("sel(get('TorchOn'), 1450., 850.)","sel(get('TorchOn'), D3(1200., 1450., 1700.), D3(700., 850., 1000.))")
r("gt(get('SeeT'), .65)","gt(get('SeeT'), D3(.9, .65, .4))")
r("gt(get('LostT'), 2.)","gt(get('LostT'), D3(1.6, 2., 2.6))")
r("lt(get('Dist'), 1050.), OR(","lt(get('Dist'), D3(850., 1050., 1300.)), OR(")
r("sel(hold, -.13, .15)","sel(hold, D3(-.10, -.13, -.16), D3(.18, .15, .12))")
r("walk2(loc(me), 315.)","walk2(loc(me), D3(285., 315., 345.))");r("move(get('PGoal'), 270.)","move(get('PGoal'), D3(240., 270., 300.))")
# ---------- mouse speed and head movement
r("Val=mul(res(md, 'DeltaX'), .95)","Val=mul(res(md, 'DeltaX'), mul(add(.3, mul(I2D(get('Mou')), .14)), .95))");r("Val=mul(res(md, 'DeltaY'), -.95)","Val=mul(res(md, 'DeltaY'), mul(add(.3, mul(I2D(get('Mou')), .14)), -.95))")
r("mul(speed(me), .0085))","mul(mul(speed(me), .0085), I2D(get('Bob'))))")
# ---------- playing: time, sounds far away, flicker
r("    def playing():\n","""    def unease():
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
""")
# ---------- winning
r("put('State', 5), put('Over', .001), do(fn(EN + 'AudioComponent.FadeOut', self=get('Chase'), FadeOutDuration=1.2, FadeVolumeLevel=0.)), s2d('musicbox', .4)","put('State', 5), put('Over', .001), do(fn(EN + 'AudioComponent.FadeOut', self=get('Chase'), FadeOutDuration=1.6, FadeVolumeLevel=0.)), out_of_tent()")
i=s.index("    def open_gate():\n");j=s.index("        q, _ = near('GateRed', loc(me))",i)
s=s[:i]+"""    def swing(k):   # both halves of the gate, k degrees open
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
"""+s[j:]
r("        a_ = {1: clown,","        put('Who', who); a_ = {1: clown,")
# ---------- ending keys, menus
i=s.index("        when(AND(gt(get('Over'), 2.2), OR(hit('Enter')");j=s.index("    yield 2\n    # ---- on screen",i)
s=s[:i]+"""        when(state(5), won)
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
"""+s[j:]
# ---------- drawing
i=s.index("    def hud():\n");j=s.index("        me2 = res(fn(GP + '.GetPlayerCharacter'",i)
s=s[:i]+"""    def pic(t_, x, y, w, h, uv=(0., 0., 1., 1.), c=None): do(fn(H_ + 'DrawTexture', Texture=ROOT + '/Tex/T_ui_%s.T_ui_%s' % (t_, t_), ScreenX=x, ScreenY=y, ScreenW=w, ScreenH=h, TextureU=uv[0], TextureV=uv[1], TextureUWidth=uv[2], TextureVHeight=uv[3], TintColor=c or c4(1., 1., 1., 1.), BlendMode='BLEND_Translucent', Scale=1., bScalePosition='false', Rotation=0.))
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
"""+s[j:]
i=s.index("    def fin():\n");j=s.index("    ok = BL.compile_blueprint(bp); log('brain compiled'",i)
s=s[:i]+"""    def fin():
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
"""+s[j:]
r("SETS = [(","MENU_D = .082; MENU_Y = {1: .545, 2: .40, 3: .46, 4: .40}\nSETS = [(")
r("    ok = BL.compile_blueprint(bp); log('brain compiled'","    try_(lambda: tick_paused(bp)); ok = BL.compile_blueprint(bp); try_(lambda: tick_paused(bp)); log('brain compiled'")
r("def mem():\n","""def tick_paused(bp):
    d = unreal.get_default_object(BL.generated_class(bp)); t = d.get_editor_property('primary_actor_tick'); t.set_editor_property('tick_even_when_paused', True); d.set_editor_property('primary_actor_tick', t); log('  keeps running while paused:', d.get_editor_property('primary_actor_tick').get_editor_property('tick_even_when_paused'))
def mem():
""")
# ---------- tests
r("    yield 40; begin.w = w;","    yield 40\n    if start: unreal.GameplayStatics.get_player_controller(w, 0).get_hud().set_editor_property('FStart', True); yield 20\n    begin.w = w;")
r("def begin():","def begin(start=True):")
r("def job_play(a=None):","""def job_menu():
    \"\"\"walk through every menu page by its own keys and take pictures\"\"\"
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
def job_play(a=None):""")
r("                if ov > 2.4: break\n            log('  result', tname, {4:","""                if ge('State') == 5:
                    for nm, at_ in (('e_shut', 1.2), ('e_slam', 2.2), ('e_balloon', 7.2), ('e_text', 10.2)):
                        if ov > at_ and nm not in sh: sh.append(nm); snap(w, nm); break
                if ov > (11 if ge('State') == 5 else 2.4): break
            log('  result', tname, {4:""")
open('Content/Python/tl_build.py','w').write(s)
