"""白模自检：坐标、屋脊、重叠、净空、视线、水系、道路、机位。结果写入 docs/白模自检报告.md。
  python tools/blockout/check.py"""
import sys, os, math, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import walk; walk.install()
import land, build, sites
C = land.CFG; R = []
def rec(name, ok, msg): R.append((name, ok, msg)); print('OK  ' if ok else 'FAIL', name, '|', msg, flush=True)
def main():
    walk.reset(); parts, inst = build.generate(); G = walk.Scene(parts, inst, C['sites']); V = []; F = []; own = []; M = []; top = {}
    for n, (B, p, a) in parts.items():
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); k = len(V); V += [(p[0]+x*ca-y*sa, p[1]+x*sa+y*ca, p[2]+z) for x, y, z in B.v]; F += [tuple(i+k for i in f) for f in B.f]; own += [n]*len(B.f); M += B.m
        zs = [B.v[i][2] for f, m in zip(B.f, B.m) if m in ('Roof','Glaze','Thatch') for i in f]; top[n] = max(zs) if zs else None
    T = BVHTree.FromPolygons([Vector(v) for v in V], F)
    def ray(a, b):
        """UE 米制两点间首个遮挡物。"""
        p, q = Vector((a[0],-a[1],a[2])), Vector((b[0],-b[1],b[2])); d = (q-p).length; h = T.ray_cast(p, (q-p)/d, d-.05); return None if h[0] is None else (own[h[2]], M[h[2]], h[3])
    def run(o, d, far=60):
        h = T.ray_cast(Vector((o[0],-o[1],o[2])), Vector((d[0],-d[1],d[2])), far); return h[3] if h[0] is not None else far
    S = {s['id']: s for s in C['sites']}
    # 1 屋脊
    for s in C['sites']:
        if s['ridge'] is None: continue
        z = top[s['li']]
        if s['id'] in ('12','13'): continue                                    # 桥闸 / 石洞，另查
        rec(f"屋脊 {s['id']} {s['name']}", abs(z-s['ridge']) < .12, f"总表 {s['ridge']:.2f} m，白模 {z:.2f} m")
    # 2 用地重叠（分离轴）
    def quad(s):
        a = math.radians(s['yaw']); w, d = s['size']; x, n = s['anchor'][0], -s['anchor'][1]; n += (d/2-13 if s['pivot'] == 'gate' else 0); return [(x+u*w/2*math.cos(a)-v*d/2*math.sin(a), n+u*w/2*math.sin(a)+v*d/2*math.cos(a)) for u, v in ((-1,-1),(1,-1),(1,1),(-1,1))]
    bad = []; L = C['sites']
    for i, p in enumerate(L):
        for q in L[i+1:]:
            A, B = quad(p), quad(q); sep = False
            for P in (A, B):
                for j in range(4):
                    ax = (P[(j+1)%4][1]-P[j][1], P[j][0]-P[(j+1)%4][0]); pa = [x*ax[0]+y*ax[1] for x, y in A]; pb = [x*ax[0]+y*ax[1] for x, y in B]; sep |= max(pa) <= min(pb)+1e-6 or max(pb) <= min(pa)+1e-6
            if not sep: bad.append(p['name']+'×'+q['name'])
    rec('21 处用地互不重叠', not bad, '、'.join(bad) or '全部分离')
    # 3 院内无水
    wet = []
    for s in L:
        if s['wet'] or s['pivot'] == 'gate': continue
        w, d = s['size']; a = math.radians(s['yaw']); u, v = np.meshgrid(np.linspace(-w/2,w/2,40), np.linspace(-d/2,d/2,40)); X = s['anchor'][0]+u*np.cos(a)-v*np.sin(a); N = -s['anchor'][1]+u*np.sin(a)+v*np.cos(a); f = float((land.water_sdf(X, N) < 0).mean())
        if f > .002: wet.append(f"{s['name']} {f*100:.1f}%")
    rec('院落用地内无水面', not wet, '；'.join(wet) or '18 处陆地院落中水面均为 0')
    # 4 水系连通
    g = 1.; xs = np.arange(-276,276.1,g); ns = np.arange(-226,226.1,g); X, N = np.meshgrid(xs, ns); W = land.water_sdf(X, N) < -.3; seen = np.zeros_like(W); j, i = np.argwhere(W & (X > 268))[0]; st = [(j,i)]; seen[j,i] = 1
    while st:
        j, i = st.pop()
        for a, b in ((1,0),(-1,0),(0,1),(0,-1)):
            p, q = j+a, i+b
            if 0 <= p < W.shape[0] and 0 <= q < W.shape[1] and W[p,q] and not seen[p,q]: seen[p,q] = 1; st.append((p,q))
    rec('水系自东北入水口连到西南出水口', bool((seen & (X < -268)).any()), f'连通水面占全部水面 {100*seen.sum()/W.sum():.1f}%')
    # 5 净空
    for nm, y in (('花溆石洞', -108.),):
        hw = [min(run((-72, y+t, z), (1,0,0)), run((-72, y+t, z), (-1,0,0))) for t in np.arange(-7,7.1,.5) for z in (-.5,0.,.8)]; hh = min(run((-72+u, y+t, -.9), (0,0,1)) for t in np.arange(-7,7.1,.5) for u in (-.6,0,.6)); rec('花溆洞净宽 ≥6.0 m', 2*min(hw) >= 5.95, f'实测最窄 {2*min(hw):.2f} m'); rec('花溆洞净高 ≥4.6 m', hh+.1 >= 4.55, f'距常水位 {hh+.1:.2f} m')
    o = run((0,148,-.95), (0,0,1)); rec('沁芳桥中孔净高 2.6 m', abs(o+.05-2.6) < .12, f'{o+.05:.2f} m')
    from geom import Mesh
    bt = Mesh('boat'); sites.boat(bt, 0, 0, 0, 0); gap = min(run((t, 148+x, -.95), (0,0,1))+.05-z for x, _, z in bt.v if z > .6 for t in (-2,-1,0,1,2)); rec('画舫可穿过沁芳桥中孔', gap > .15, f'船高 {max(v[2] for v in bt.v):.2f} m，船篷与拱底最小间隙 {gap:.2f} m')
    g0 = 220-(-0); v0 = 21.6; cen = lambda v: 2.6*math.sin(2*math.pi*(v-v0)/14) if v0 < v < v0+14 else 0.; w = []; h = []
    for v in np.arange(v0-1, v0+15.1, .35): x = cen(v); y = g0-v; w.append((run((x,y,1.5),(1,0,0),9)+run((x,y,1.5),(-1,0,0),9), v)); h.append((run((x,y,.3),(0,0,1),9)+.3, v))
    rec('翠嶂石洞人行净宽 ≥2.2 m', min(w)[0] >= 2.2, f'最窄 {min(w)[0]:.2f} m（v={min(w)[1]:.1f}）'); rec('翠嶂石洞净高 ≥3.2 m', min(h)[0] >= 3.2, f'最低 {min(h)[0]:.2f} m（v={min(h)[1]:.1f}）')
    # 画舫航线：按船身截面（吃水 0.45，篷高 2.35，宽 3.2）求可行水面并检查连通
    g = .5; xs = np.arange(-120,215,g); ns = np.arange(-165,160,g); X, N = np.meshgrid(xs, ns); W = land.water_sdf(X, N) < -.8; H = np.where(W, 99., 0.)
    for j, i in np.argwhere(W): h = T.ray_cast(Vector((xs[i], ns[j], -1.45)), Vector((0,0,1)), 3.5); H[j,i] = 99. if h[0] is None or own[h[2]] == 'Env_Water' and (h := T.ray_cast(Vector((xs[i], ns[j], -.95)), Vector((0,0,1)), 3.))[0] is None else h[0].z+1
    def er(A, r):
        o = A.copy(); k = int(r/g)
        for a in range(-k,k+1):
            for b in range(-k,k+1):
                if (a*a+b*b)*g*g <= r*r: o &= np.roll(np.roll(A, a, 0), b, 1)
        return o
    ok = er(H > 1.72, 1.7) & er(H > 2.2, 1.) & er(H > 2.42, .5); cell = lambda p: (int(round((-p[1]-ns[0])/g)), int(round((p[0]-xs[0])/g))); P0 = [(n, cell(p)) for n, p in C['boat_route']]; seen = np.zeros_like(ok); st = []
    def near(c): q = np.argwhere(ok[c[0]-6:c[0]+7, c[1]-6:c[1]+7]); return None if not len(q) else tuple(q[np.abs(q-6).sum(1).argmin()]+np.array(c)-6)
    S0 = near(P0[0][1]); st = [S0] if S0 else []
    while st:
        j, i = st.pop()
        if 0 <= j < ok.shape[0] and 0 <= i < ok.shape[1] and ok[j,i] and not seen[j,i]: seen[j,i] = 1; st += [(j+1,i),(j-1,i),(j,i+1),(j,i-1)]
    miss = [n for n, c in P0 if near(c) is None or not seen[near(c)]]; rec('画舫全程可行：'+' → '.join(n for n, _ in P0), not miss, '全线连通，宽、高、吃水均够' if not miss else '到不了 '+'、'.join(miss))
    # 6 视线硬约束
    eye = (0, 222, 1.65); n_ = hit = 0
    for x in np.linspace(-15.9,15.9,9):
        for z in (4., 8., 14., 20.): n_ += 1; hit += ray(eye, (x, -33, z+1.5)) is not None
    rec('S1 正门不可直见大观楼', hit == n_, f'{n_} 条视线中 {hit} 条被遮挡')
    eye = (-140, 25.6, 1.65); q = []
    for x in np.linspace(-145,-135,9):
        for z in (1.2, 2.4, 3.4): q.append(ray(eye, (x, -3.3, z)) is not None)
    rec('S3 入蘅芜苑先见奇石不见正房', all(q), f'{len(q)} 条视线中 {sum(q)} 条被遮挡')
    q = [ray(eye0, (x, 148, z)) is not None for eye0 in ((0,222,1.65),) for x in (-3,0,3) for z in (2.,5.,8.)]; rec('S1 正门不可直见沁芳桥亭', all(q), f'{len(q)} 条视线中 {sum(q)} 条被遮挡')
    t = ray((-.3,183.6,1.7), (0,151.5,4.)); rec('S2 出洞口正对沁芳亭', t is None or t[0].endswith('QinFangBridge'), '无阻挡' if t is None else str(t))
    t = ray((122,119.5,1.6), (122,88.6,2.6)); rec('S4 月洞门轴线直望抱厦', t is None, '无阻挡' if t is None else str(t))
    # 7 道路
    cross = []; steep = []
    for nm, w_, pts in C['roads']:
        P = land.densify(land.soften(pts), .5); Z = []
        for x, y in P:
            if land.water_sdf(x, -y) < .5 and not land.near_bridge(x, -y, 1.5): cross.append((nm, round(x), round(y)))
            if not land.near_bridge(x, -y, 1.5) and land.water_sdf(x, -y) > 1.: Z.append((x, y, float(land.height(x, -y))))
        for a, b in zip(Z, Z[6:]):
            l = math.dist(a[:2], b[:2])
            if 2.5 < l < 3.2: steep.append((abs(a[2]-b[2])/l, nm, round(a[0]), round(a[1])))
    rec('道路只在桥或堤上过水', not cross, str(sorted({c[0] for c in cross})) if cross else '无涉水路段'); m = max(steep); rec('道路最大纵坡 ≤35%（山道设磴步）', m[0] <= .35, f'最陡 {m[0]*100:.0f}%：{m[1]} ({m[2]}, {m[3]})')
    # 8 可达：沿主轴人行（1.0 m 高射线）
    for a, b, nm in (((0,219.5,1.9),(0,212.8,1.9),'正门中门'),((0,20,2.6),(0,-5,2.6),'牌坊至月台前'),((-118,115,1.4),(-118,112.5,1.4),'潇湘馆院门'),((122,121.,1.2),(122,104.,1.4),'怡红院月洞门与院门')): t = ray(a, b); rec('通行 '+nm, t is None, '无阻挡' if t is None else str(t))
    # 9 走查：可达、护栏、连接、悬空、穿插、用色
    edge = []; miss = []; num = 0
    for s in C['sites']: e, m_, k = G.walk(s['li']); edge += e; miss += m_; num += k
    cut = lambda L: '；'.join(map(str, L[:6]))+(f' 等 {len(L)} 处' if len(L) > 6 else '')
    rec('房间、楼上、廊与复道都走得到', not miss, cut(miss) or f'{num} 处房间与廊，单步高差 ≤0.45 m 全部可达'); rec('落差 ≥0.8 m 处都有护栏', not edge, cut(edge) or '没有长 2 m 以上的无护栏临空边')
    b = G.stairs(sites.STAIRS); rec('楼梯上下口与梯段净空', not b, cut(b) or f'{len(sites.STAIRS)} 部楼梯，净高 ≥1.75 m，上下口平台 ≥0.95 m')
    k, b = G.ends(); rec('游廊与复道端头接屋或有踏步', not b, cut(b) or f'{k} 个端头全部接上')
    fl, pk, ft = G.pieces(); rec('柱子不悬空', not fl, cut(fl) or '殿堂与廊柱全部落地'); rec('梁柱不露出屋面', not pk, cut(pk) or '无'); rec('楼上柱脚不设石础', not ft, cut(ft) or '无')
    k, b = G.doors(); rec('门扇让开柱础', not b, f'{k} 个门开间，{b} 个重叠'); b = G.plants(); rec('植物不穿建筑', not b, cut(b) or f'{len(inst)} 株中无穿插')
    k, b = G.gaps(); rec('檐下没有透空的缝', not b, cut(b) or f'{k} 座房屋，梁与屋面之间全部封住')
    c_, f_ = G.style(); rec('省亲别墅用色统一', not c_, cut(c_) or '正楼、配楼均为红漆木作与宫墙红'); rec('厢房正面朝院心', not f_, cut(f_) or '全部朝内')
    # 10 机位
    for nm, p, t, f in C['cameras']:
        d = [run(p, (math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e)), 50) for a in np.arange(0,6.28,.52) for e in (-.4,0,.4)]; h = ray(p, t); L_ = math.dist(p, t); rec('机位 '+nm, min(d) > .18 and (h is None or h[2] > min(3.5, L_*.3)), f'最近物体 {min(d):.2f} m；视轴首个物体 ' + ('目标点前无遮挡' if h is None else f'{h[0]} / {h[1]}，{h[2]:.1f} m'))
    bad = sum(r[1] is False for r in R); p = os.path.join(land.ROOT, 'docs', '白模自检报告.md')
    open(p, 'w', encoding='utf-8').write('# 白模自检报告\n\n由 `tools/blockout/check.py` 生成，直接对白模网格做射线与几何测量。植物代理体不参与遮挡计算。可达与护栏由 `tools/blockout/walk.py` 在 0.25 m 网格上模拟行走得出。\n\n' + f'共 {len(R)} 项，通过 {len(R)-bad} 项，未通过 {bad} 项。\n\n| 检查项 | 结果 | 数值 |\n| :--- | :---: | :--- |\n' + ''.join(f"| {a} | {'通过' if b else '**未通过**'} | {c} |\n" for a, b, c in R)); print(f'{len(R)-bad}/{len(R)}')
main()
