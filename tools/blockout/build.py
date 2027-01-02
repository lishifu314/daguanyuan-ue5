"""生成全园白模。
  python build.py [--export] [--blend out.blend]
依赖：pip install bpy（或用 blender --background --python build.py -- 参数）。"""
import sys, os, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
from geom import Mesh
import land, sites, flora
ROOT = land.ROOT; OUT = os.path.join(ROOT, 'assets', 'blockout')
COL = dict(GroundFar=(.50,.50,.47),Ground=(.50,.50,.47),Path=(.66,.65,.62),Water=(.30,.40,.43),Wall=(.80,.79,.76),Stone=(.62,.62,.60),Marble=(.86,.85,.82),Roof=(.34,.35,.37),Glaze=(.26,.38,.35),Thatch=(.58,.52,.40),Wood=(.42,.37,.33),GreenWood=(.38,.47,.43),Lacquer=(.50,.32,.29),Palace=(.58,.42,.38),
 Earth=(.66,.60,.50),Hedge=(.42,.48,.37),Paper=(.88,.87,.82),Green=(.55,.68,.60),Floor=(.52,.49,.45),Rock=(.56,.57,.56),Soil=(.44,.40,.35),Cloth=(.60,.40,.38),Mirror=(.75,.78,.80),Bamboo=(.56,.57,.42),Leaf=(.46,.53,.40),LeafDark=(.33,.41,.34),Blossom=(.78,.62,.62),Plum=(.66,.34,.36),Reed=(.64,.60,.48),Human=(.85,.45,.20),Context=(.58,.59,.60))
def mat(n):
    m = bpy.data.materials.get(n)
    if not m:
        m = bpy.data.materials.new(n); c = (*COL[n],1); m.diffuse_color = c; m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = c; b.inputs['Roughness'].default_value = .06 if n in ('Water','Mirror') else .8
    return m
def to_obj(B, smooth=False, link=True):
    me = bpy.data.meshes.new(B.name); me.from_pydata(B.v, [], B.f); names = list(dict.fromkeys(B.m)); [me.materials.append(mat(n)) for n in names]; ix = {n:i for i, n in enumerate(names)}
    me.polygons.foreach_set('material_index', np.array([ix[m] for m in B.m], dtype=np.int32)); uv = me.uv_layers.new(name='UVMap'); co = np.array(B.v); li = np.empty(len(me.loops), dtype=np.int32); me.loops.foreach_get('vertex_index', li)
    nr = np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal', nr); nr = np.abs(nr.reshape(-1,3)); tot = np.empty(len(me.polygons), dtype=np.int32); me.polygons.foreach_get('loop_total', tot); ax = np.repeat(nr.argmax(1), tot); p = co[li]
    u = np.where(ax == 0, p[:,1], p[:,0]); v = np.where(ax == 2, p[:,1], p[:,2]); uv.data.foreach_set('uv', np.stack([u,v],1).ravel().astype(np.float32))
    sm = {ix[n] for n in names if n in ('Rock','Ground','Leaf','LeafDark','Blossom','Plum')}; me.polygons.foreach_set('use_smooth', [ix[m] in sm for m in B.m]); me.update(); o = bpy.data.objects.new(B.name, me)
    if link: bpy.context.scene.collection.objects.link(o)
    return o
def generate():
    """返回 parts: {名称: (Mesh, 世界位置(x,n,z), 旋转)} 与植物实例。"""
    parts = {}; inst = []; sites.STAIRS.clear()
    for n, f in (('Env_Terrain',land.build_terrain),('Env_Water',land.build_water),('Env_Roads',land.build_roads),('Env_Bridges',land.build_bridges),('Env_OuterWall',land.build_wall),('Env_Context',land.build_context)):
        B = Mesh(n); f(B); parts[n] = (B, (0,0,0), 0)
    for s in land.CFG['sites']:
        B = Mesh(s['li']); sites.PL.clear(); sites.ALL[s['id']](B); x, n, z, ang = land.site_frame(s); parts[s['li']] = (B, (x,n,z), ang); a = math.radians(ang)
        for k, u, v, zz, sc in sites.PL:
            X, N = x+u*math.cos(a)-v*math.sin(a), n+u*math.sin(a)+v*math.cos(a)
            if k in ('lotus','reed'):
                if land.water_sdf(X, N) > (.3 if k == 'lotus' else 1.2): continue
                Z = land.LV if land.water_sdf(X, N) < .2 else float(land.height(X, N))
            elif s['wet'] or s['anchor'][2] > 3 or abs(v) > s['size'][1]: 
                if land.water_sdf(X, N) < .6: continue
                Z = float(land.height(X, N)) + (zz if zz > 1 else 0) + (0 if zz <= 1 else -.0)
            else: Z = z+zz
            inst.append((k, X, N, Z, sc))
    inst += flora.world_scatter(land); inst = clear_views(inst); return parts, inst
def clear_views(inst):
    """机位前方留出视野：去掉镜头视锥内过近的树冠（竹径取景的 Cam04 与鸟瞰除外）。"""
    out = []; D = {'Cam03':20,'Cam09':15,'Cam11':13,'Cam12':9,'Cam02':9}
    for i in inst:
        bad = False
        for n, p, t, f in land.CFG['cameras']:
            r = D.get(n[:5]); 
            if not r or i[0] in ('reed','lotus','vine','peony','crop'): continue
            dx, dn = i[1]-p[0], i[2]+p[1]; d = math.hypot(dx, dn); a = math.atan2(dn, dx)-math.atan2(-t[1]+p[1], t[0]-p[0]); a = abs((a+math.pi)%(2*math.pi)-math.pi)
            if d < 2.5 or (d < r and a < math.atan(18/f)+math.asin(min(1, 2.2/d))): bad = True
        if not bad: out.append(i)
    return out
def populate(parts, inst):
    objs = {}
    for n, (B, p, a) in parts.items(): o = to_obj(B); o.location = p; o.rotation_euler[2] = math.radians(a); objs[n] = o
    protos = {k: to_obj(mk(k), link=False) for k in flora.PROTO}; c = bpy.data.collections.new('Foliage'); bpy.context.scene.collection.children.link(c)
    for i, (k, x, n, z, s) in enumerate(inst): o = bpy.data.objects.new(f'{k}_{i}', protos[k].data); o.location = (x,n,z); o.scale = (s,)*3; o.rotation_euler[2] = (i*2.399)%6.283; c.objects.link(o)
    return objs, protos
def mk(k): B = Mesh('Flora_'+k); flora.PROTO[k](B); return B
def export(objs, protos, parts, inst):
    os.makedirs(OUT, exist_ok=True)
    for n, o in {**objs, **{'Flora_'+k: o for k, o in protos.items()}}.items():
        L, Rz = o.location.copy(), o.rotation_euler[2]; o.location = (0,0,0); o.rotation_euler[2] = 0
        if n.startswith('Flora_'): bpy.context.scene.collection.objects.link(o)
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, f'SM_{n}.fbx'), use_selection=True, object_types={'MESH'}, bake_anim=False, mesh_smooth_type='FACE', axis_forward='-Y', axis_up='Z', use_triangles=True); o.location = L; o.rotation_euler[2] = Rz
        if n.startswith('Flora_'): bpy.context.scene.collection.objects.unlink(o)
    man = dict(unit='cm', note='UE 世界坐标；yaw 为 UE 顺时针角度', meshes=[dict(mesh='SM_'+n, loc=[round(p[0]*100,2),round(-p[1]*100,2),round(p[2]*100,2)], yaw=-a, tris=sum(len(f)-2 for f in B.f)) for n, (B, p, a) in parts.items()],
        foliage={k: [[round(x*100,1),round(-n*100,1),round(z*100,1),round(-math.degrees((i*2.399)%6.283),1),round(s,3)] for i, (q,x,n,z,s) in enumerate(inst) if q == k] for k in flora.PROTO},
        materials={n: list(c) for n, c in COL.items()})
    json.dump(man, open(os.path.join(OUT,'manifest.json'),'w'), ensure_ascii=False, separators=(',',':')); print('导出', len(objs)+len(protos), '个 FBX')
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
if __name__ == '__main__':
    t = time.time(); reset(); parts, inst = generate(); objs, protos = populate(parts, inst); print('部件', len(parts), '植物', len(inst), '三角面', sum(len(f)-2 for B,_,_ in parts.values() for f in B.f), f'{time.time()-t:.0f}s')
    if '--export' in sys.argv: export(objs, protos, parts, inst)
    if '--blend' in sys.argv: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--blend')+1]), compress=True)
