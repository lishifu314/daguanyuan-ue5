"""把 assets/blockout 的 FBX 装配成 UE 关卡。可重复运行：只重建 /Game/DGY 下由本脚本生成的内容。
  UnrealEditor-Cmd.exe DaGuanYuan.uproject -run=pythonscript -script=".../ue/import_blockout.py" -unattended -AllowCommandletRendering
或在编辑器 Python 控制台 / MCP 里：  exec(open(r'...\\ue\\import_blockout.py', encoding='utf-8').read())"""
import unreal, os, json, math
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')) if '__file__' in globals() else unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
SRC = os.path.join(ROOT, 'assets', 'blockout'); MAN = json.load(open(os.path.join(SRC, 'manifest.json'))); CFG = json.load(open(os.path.join(ROOT, 'data', 'garden.json'), encoding='utf-8'))
G = '/Game/DGY'; MESH = G+'/Meshes'; MAT = G+'/Materials'; MAP = G+'/Maps/DGY_Blockout'; SEQ = G+'/Cinematics'
EAL = unreal.EditorAssetLibrary; AT = unreal.AssetToolsHelpers.get_asset_tools(); MEL = unreal.MaterialEditingLibrary; log = lambda *a: unreal.log('DGY '+' '.join(map(str, a)))
def make(name, path, cls, fac):
    p = f'{path}/{name}'
    if EAL.does_asset_exist(p): EAL.delete_asset(p)
    return AT.create_asset(name, path, cls, fac)
def materials():
    """已存在的材质不覆盖，方便之后在 UE 里改。"""
    mp = MAT+'/M_WB'
    if EAL.does_asset_exist(mp): m = EAL.load_asset(mp)
    else:
        m = make('M_WB', MAT, unreal.Material, unreal.MaterialFactoryNew()); c = MEL.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -400, 0); c.set_editor_property('parameter_name', 'Color'); r = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 250); r.set_editor_property('parameter_name', 'Roughness'); r.set_editor_property('default_value', .85)
        MEL.connect_material_property(c, '', unreal.MaterialProperty.MP_BASE_COLOR); MEL.connect_material_property(r, '', unreal.MaterialProperty.MP_ROUGHNESS); k = MEL.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -400, 400); k.set_editor_property('parameter_name', 'Specular'); k.set_editor_property('default_value', .5); MEL.connect_material_property(k, '', unreal.MaterialProperty.MP_SPECULAR); m.set_editor_property('used_with_instanced_static_meshes', True); MEL.recompile_material(m); EAL.save_asset(mp)
    if not m.get_editor_property('used_with_nanite'):    # 不开则 -game 渲染时 Nanite 网格会换成默认材质
        m.set_editor_property('used_with_nanite', True); MEL.recompile_material(m); EAL.save_asset(mp)
    if not m.get_editor_property('two_sided'):           # 薄片（窗纸、叶片、帘幕）两面都要看得见
        m.set_editor_property('two_sided', True); MEL.recompile_material(m); EAL.save_asset(mp)
    out = {}
    for n, c in MAN['materials'].items():
        p = f'{MAT}/MI_{n}'
        if EAL.does_asset_exist(p): out[n] = EAL.load_asset(p); continue
        i = make('MI_'+n, MAT, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); MEL.set_material_instance_parent(i, m); c = (.07,.13,.15) if n == 'Water' else c; MEL.set_material_instance_vector_parameter_value(i, 'Color', unreal.LinearColor(*c)); MEL.set_material_instance_scalar_parameter_value(i, 'Specular', .25 if n == 'Water' else .5);   # 水：深底色、反射率约 2%，否则发白
        MEL.set_material_instance_scalar_parameter_value(i, 'Roughness', .06 if n in ('Water','Mirror') else .85); EAL.save_asset(p); out[n] = i
    return out
def nanite(m, on=True):
    """开 Nanite，避免非 Nanite 网格挤爆虚拟阴影贴图；回退网格保留全部三角面，供碰撞使用。"""
    s = m.get_editor_property('nanite_settings'); s.set_editor_property('enabled', on)   # 园外远景的地面三角形长达 40 km，开 Nanite 会出现横向黑纹
    for k, v in (('fallback_target', getattr(getattr(unreal, 'NaniteFallbackTarget', None), 'PERCENT_TRIANGLES', None)), ('fallback_percent_triangles', 1.)):
        try: s.set_editor_property(k, v)
        except Exception as e: unreal.log_warning(f'DGY Nanite {k}: {e}')
    m.set_editor_property('nanite_settings', s)          # 直接写属性会触发重建；命令行导入时 StaticMeshEditorSubsystem 取不到（返回 None）
def import_meshes(mats):
    unreal.SystemLibrary.execute_console_command(None, 'Interchange.FeatureFlags.Import.FBX 0'); tasks = []
    for f in sorted(os.listdir(SRC)):
        if not f.endswith('.fbx'): continue
        o = unreal.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = False; o.import_materials = False; o.import_textures = False; o.mesh_type_to_import = unreal.FBXImportType.FBXIT_STATIC_MESH; d = o.static_mesh_import_data; d.combine_meshes = True; d.auto_generate_collision = False; d.generate_lightmap_u_vs = False; d.normal_import_method = unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS
        t = unreal.AssetImportTask(); t.filename = os.path.join(SRC, f); t.destination_path = MESH; t.automated = True; t.replace_existing = True; t.save = False; t.options = o; tasks.append(t)
    AT.import_asset_tasks(tasks); res = {}
    for t in tasks:
        n = os.path.splitext(os.path.basename(t.filename))[0]; m = EAL.load_asset(f'{MESH}/{n}')
        if not isinstance(m, unreal.StaticMesh): unreal.log_error('DGY 导入失败 '+n); continue
        for i, s in enumerate(m.get_editor_property('static_materials')):
            k = str(s.get_editor_property('imported_material_slot_name')).split('.')[0]
            if k in mats: m.set_material(i, mats[k])
            else: unreal.log_warning(f'DGY 材质槽未识别 {n}:{k}')
        m.get_editor_property('body_setup').set_editor_property('collision_trace_flag', unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE); nanite(m, n != 'SM_Env_Context'); EAL.save_loaded_asset(m); res[n] = m
    log('网格', len(res), '/', len(tasks), 'Nanite', sum(m.get_editor_property('nanite_settings').get_editor_property('enabled') for m in res.values())); return res
V = lambda p: unreal.Vector(p[0]*100, p[1]*100, p[2]*100)
def scene(meshes):
    LS = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem); EA = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); LS.new_level(G+'/Maps/_tmp') if False else None
    if EAL.does_asset_exist(MAP): LS.load_level(MAP); [EA.destroy_actor(a) for a in EA.get_all_level_actors() if 'DGY' in [str(t) for t in a.tags]]
    else: LS.new_level(MAP)
    def put(cls, label, loc=(0,0,0), rot=(0,0,0), folder='DGY'):
        a = EA.spawn_actor_from_class(cls, unreal.Vector(*loc), unreal.Rotator(roll=rot[0], pitch=rot[1], yaw=rot[2])); a.set_actor_label(label); a.set_folder_path(folder); a.tags = ['DGY']; return a
    names = {s['li']: s['name'] for s in CFG['sites']}
    for m in MAN['meshes']:
        k = m['mesh'][3:]; a = put(unreal.StaticMeshActor, k, m['loc'], (0,0,m['yaw']), 'DGY/院落' if k in names else 'DGY/环境'); c = a.static_mesh_component; c.set_static_mesh(meshes[m['mesh']]); c.set_mobility(unreal.ComponentMobility.STATIC)
    SUB = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); BF = unreal.SubobjectDataBlueprintFunctionLibrary; tot = 0
    for k, I in MAN['foliage'].items():                  # 每种植物一个实例化组件
        if not I: continue
        a = put(unreal.Actor, 'Flora_'+k, folder='DGY/植物'); h = SUB.k2_gather_subobject_data_for_instance(a)[0]; s, why = SUB.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=h, new_class=unreal.HierarchicalInstancedStaticMeshComponent, blueprint_context=None)); c = BF.get_object(SUB.k2_find_subobject_data_from_handle(s))
        c.set_static_mesh(meshes['SM_Flora_'+k]); c.set_collision_enabled(unreal.CollisionEnabled.NO_COLLISION); c.add_instances([unreal.Transform(unreal.Vector(*i[:3]), unreal.Rotator(roll=0, pitch=0, yaw=i[3]), unreal.Vector(i[4],i[4],i[4])) for i in I], False, True); tot += c.get_instance_count()
    log('植物实例', tot, '/', sum(map(len, MAN['foliage'].values())))
    # 脚本 A 春日晴昼：东南偏南，高度角 38°
    sun = put(unreal.DirectionalLight, 'Sun_春昼', (0,0,12000), (0,-38,-118), 'DGY/灯光'); l = sun.light_component; l.set_mobility(unreal.ComponentMobility.MOVABLE); l.set_editor_property('intensity', 7.); l.set_editor_property('use_temperature', True); l.set_editor_property('temperature', 6400.); l.set_editor_property('light_source_angle', 1.)
    try: l.set_editor_property('atmosphere_sun_light', True)
    except Exception as e: unreal.log_warning('DGY '+str(e))
    put(unreal.SkyAtmosphere, 'SkyAtmosphere', folder='DGY/灯光'); sky = put(unreal.SkyLight, 'SkyLight', (0,0,5000), folder='DGY/灯光'); s = sky.get_component_by_class(unreal.SkyLightComponent); s.set_mobility(unreal.ComponentMobility.MOVABLE); s.set_editor_property('real_time_capture', True); s.set_editor_property('intensity', 2.2); s.set_editor_property('light_color', unreal.Color(r=255, g=234, b=212, a=255))
    fog = put(unreal.ExponentialHeightFog, 'Fog', (0,0,-100), folder='DGY/灯光').get_component_by_class(unreal.ExponentialHeightFogComponent); fog.set_editor_property('fog_density', .003); fog.set_editor_property('start_distance', 6000.); fog.set_editor_property('fog_cutoff_distance', 2000000.)   # 雾只到 20 km，不染天空，否则地平线有一条深蓝色带
    pp = put(unreal.PostProcessVolume, 'PP_全局', folder='DGY/灯光'); pp.unbound = True; q = pp.settings
    for k, v in (('auto_exposure_method', unreal.AutoExposureMethod.AEM_HISTOGRAM),('auto_exposure_min_brightness', .2),('auto_exposure_max_brightness', 12.),('auto_exposure_bias', .35),('color_saturation', unreal.Vector4(1.1, 1.1, 1.1, 1.)),('bloom_intensity', .15),('vignette_intensity', .15)): q.set_editor_property('override_'+k, True); q.set_editor_property(k, v)
    pp.set_editor_property('settings', q); put(unreal.PlayerStart, 'PlayerStart_正门外', (0,23000,120), (0,0,-90))
    cams = []
    for n, p, t, f in CFG['cameras']:
        a = put(unreal.CineCameraActor, n, (p[0]*100,p[1]*100,p[2]*100), folder='DGY/机位'); a.set_actor_rotation(unreal.MathLibrary.find_look_at_rotation(V(p), V(t)), False); lens(a, f); cams.append(a)
    w = put(unreal.CineCameraActor, 'CamWalk_入园', (0,22600,175), (0,0,-90), 'DGY/机位'); lens(w, 24.); LS.save_current_level(); return cams, w
def lens(a, f):
    c = a.get_cine_camera_component(); b = c.get_editor_property('filmback'); b.set_editor_property('sensor_width', 36.); b.set_editor_property('sensor_height', 20.25); c.set_editor_property('filmback', b); c.set_editor_property('current_focal_length', float(f)); s = c.get_editor_property('focus_settings'); s.set_editor_property('focus_method', unreal.CameraFocusMethod.DISABLE); c.set_editor_property('focus_settings', s)
FR = unreal.FrameNumber
def new_seq(name, fps, n):
    s = make(name, SEQ, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()); s.set_display_rate(unreal.FrameRate(fps, 1)); s.set_playback_start(0); s.set_playback_end(n); return s
def cuts(s, L):
    """每个镜头切换段在 MRQ 里是独立 shot，各自预热。"""
    tr = s.add_track(unreal.MovieSceneCameraCutTrack)
    for b, i, j in L: c = tr.add_section(); c.set_range(i, j); c.set_camera_binding_id(s.get_binding_id(b))
def sequences(cams, walk):
    s = new_seq('LS_Stills', 24, len(cams)); cuts(s, [(s.add_possessable(c), i, i+1) for i, c in enumerate(cams)]); EAL.save_loaded_asset(s)
    # 入园漫游：正门 → 翠嶂石洞 → 沁芳桥（从亭中石桌西侧绕过） → 北岸望牌坊
    v0 = 21.6; P = [(0,228,1.75),(0,221,2.3),(0,211,1.9)]+[(2.6*math.sin(2*math.pi*i/14), 220-v0-i, 1.8) for i in range(0,15)]+[(0,180,1.75),(0,160,1.75),(0,158,1.85),(-.3,156,2.36),(-.8,154,3.09),(-1.3,152,3.56),(-1.4,150,3.63),(-1.4,146,3.63),(-1.3,144,3.56),(-.8,142,3.09),(-.3,140,2.36),(0,138,1.85),(0,136,1.75),(0,112,1.75),(0,84,1.9)]
    D = [0.]; [D.append(D[-1]+math.dist(a, b)) for a, b in zip(P, P[1:])]; n = int(D[-1]/2.6*24)
    def at(d):
        d = min(max(d, 0), D[-1]); i = max(k for k in range(len(P)-1) if D[k] <= d); t = (d-D[i])/(D[i+1]-D[i]); return [P[i][j]+(P[i+1][j]-P[i][j])*t for j in range(3)]
    s = new_seq('LS_Walk_RuYuan', 24, n); b = s.add_possessable(walk); tr = b.add_track(unreal.MovieScene3DTransformTrack); sec = tr.add_section(); sec.set_range(0, n); ch = sec.get_all_channels()
    for f in range(0, n+1, 12):
        d = D[-1]*f/n; p = at(d); q = at(d+5) if d+5 < D[-1] else [0, p[1]-5, p[2]+.25]; r = unreal.MathLibrary.find_look_at_rotation(V(p), V(q)); yaw = r.yaw if r.yaw <= 90 else r.yaw-360
        for c, v in zip(ch[:6], (p[0]*100, p[1]*100, p[2]*100, 0., r.pitch, yaw)): c.add_key(FR(f), v)
    cuts(s, [(b, 0, n)]); EAL.save_loaded_asset(s); log('漫游帧数', n)
def presets():
    """MRQ 预设：预览 1080p / 成片 4K；PNG 静帧，EXR 供后期。"""
    for name, w, h, sp, tp, exr in (('MRQ_Preview_1080p',1920,1080,1,4,False),('MRQ_Final_4K',3840,2160,1,16,False),('MRQ_Final_4K_EXR',3840,2160,1,16,True)):
        c = make(name, SEQ, unreal.MoviePipelinePrimaryConfig, unreal.MoviePipelinePrimaryConfigFactory()); add = c.find_or_add_setting_by_class; add(unreal.MoviePipelineDeferredPassBase); add(unreal.MoviePipelineImageSequenceOutput_EXR if exr else unreal.MoviePipelineImageSequenceOutput_PNG)
        o = add(unreal.MoviePipelineOutputSetting); o.output_directory = unreal.DirectoryPath('{project_dir}/Saved/MovieRenders/{sequence_name}'); o.file_name_format = '{camera_name}.{frame_number}'; o.output_resolution = unreal.IntPoint(w, h); o.override_existing_output = True; o.zero_pad_frame_numbers = 4
        a = add(unreal.MoviePipelineAntiAliasingSetting); a.spatial_sample_count = sp; a.temporal_sample_count = tp; a.engine_warm_up_count = 64; a.render_warm_up_count = 32; a.render_warm_up_frames = True
        g = add(unreal.MoviePipelineGameOverrideSetting); g.cinematic_quality_settings = True; EAL.save_loaded_asset(c)
def main():
    with unreal.ScopedSlowTask(6, '装配大观园白模') as t:
        m = import_meshes(materials()); cams, walk = scene(m); sequences(cams, walk); presets(); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level(); EAL.save_directory(G, False, True); log('完成', MAP)
main()
