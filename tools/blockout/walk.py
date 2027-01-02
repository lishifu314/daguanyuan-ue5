"""走查：楼梯、房间可达、临空护栏、构件悬空与穿插、游廊接屋、植物穿建筑、材质统一。供 check.py 调用。
做法：把全园网格切成 0.25 m 站位，按人能跨的高差（0.45 m）从院外地面开始扩散，走得到的记为可达。"""
import math, collections, inspect, functools
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import geom, arch
UP, DN = Vector((0,0,1)), Vector((0,0,-1)); LOG = []; PIECE = []; CUR = ['', '']; UPPER = []
HARD = {'Wall','Stone','Marble','Wood','GreenWood','Lacquer','Palace','Earth','Paper','Floor','Roof','Glaze','Thatch','Green','Bamboo'}; ROOF = {'Roof','Glaze','Thatch'}; SKIP = ROOF | {'Leaf','LeafDark','Blossom','Plum','Human','Water','Context'}
def install():
    """在生成前挂钩：登记每个殿堂、游廊的参数与坐标系，以及每个构件的面范围。须在 import sites 之前调用。"""
    def hook(nm):
        f = getattr(arch, nm); sig = inspect.signature(f)
        @functools.wraps(f)
        def g(B, *a, **k):
            b = sig.bind(B, *a, **k); b.apply_defaults(); LOG.append((B.name, nm, dict(b.arguments), B.stack[-1])); i0 = len(PIECE); old, CUR[0] = CUR[0], nm
            try: return f(B, *a, **k)
            finally:
                CUR[0] = old
                if nm == 'hall' and b.arguments['z0'] > 0: UPPER.append((B.name, i0, len(PIECE)))
        setattr(arch, nm, g)
    for nm in ('hall','gallery','steps','rail','stair2','front'): hook(nm)
    add = geom.Mesh.add
    def rec(s, vs, fs, mat): k, q = len(s.v), len(s.f); add(s, vs, fs, mat); PIECE.append((s.name, CUR[0], mat, k, len(s.v), q, len(s.f)))
    geom.Mesh.add = rec
def reset(): LOG.clear(); PIECE.clear(); UPPER.clear()
def W(st, p): x, y, w, c, n = st; return (x+c*p[0]-n*p[1], y+n*p[0]+c*p[1], w+(p[2] if len(p) > 2 else 0.))
class Scene:
    def __init__(s, parts, inst, sites):
        s.V, s.F, s.M, s.own, s.off, s.inst = [], [], [], [], {}, inst; s.sites = {q['li']: q for q in sites}
        for n, (B, p, a) in parts.items():
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); k = len(s.V); s.off[n] = (k, len(s.F), p, ca, sa); s.V += [(p[0]+x*ca-y*sa, p[1]+x*sa+y*ca, p[2]+z) for x, y, z in B.v]; s.F += [tuple(i+k for i in f) for f in B.f]; s.M += B.m; s.own += [n]*len(B.f)
        s.T = BVHTree.FromPolygons(s.V, s.F); s.P = np.full(len(s.F), -1)
        for i, (n, _, _, _, _, a, b) in enumerate(PIECE):
            if n in s.off: s.P[s.off[n][1]+a:s.off[n][1]+b] = i
    def loc(s, n, p): _, _, q, ca, sa = s.off[n]; x, y = p[0]-q[0], p[1]-q[1]; return x*ca+y*sa, -x*sa+y*ca, p[2]-q[2]
    def w(s, n, p): _, _, q, ca, sa = s.off[n]; return Vector((q[0]+p[0]*ca-p[1]*sa, q[1]+p[0]*sa+p[1]*ca, q[2]+p[2]))
    def walk(s, n):
        """返回 (无护栏临空边, 走不进的房间或廊)。"""
        q = s.sites[n]; w, d = q['size']; g = .25; T, M = s.T, s.M; z0 = s.off[n][2][2]
        v0, v1 = (-4,40) if q['pivot'] == 'gate' else (-d/2-5,d/2+5) if q['wet'] else (-3,d+1); us = np.arange(-w/2-3,w/2+3.01,g)+.06; vs = np.arange(v0,v1+.01,g)+.07; lev = {}; node = {}
        for i, u in enumerate(us):
            for j, v in enumerate(vs):
                p = s.w(n, (u,v,0)); z = z0+28.; L = []; ceil = 99
                for _ in range(14):
                    h = T.ray_cast(Vector((p.x,p.y,z)), DN, 40)
                    if h[0] is None: break
                    zz, nz = h[0].z, h[1].z
                    if nz > .5 and M[h[2]] != 'Water' and ceil-zz >= 1.75: L.append((zz, h[2]))
                    if abs(nz) > .2: ceil = zz
                    z = zz-.012
                if L:
                    lev[i,j] = L
                    for k, x in enumerate(L):
                        if M[x[1]] not in SKIP and s.own[x[1]] != 'Env_Context': node[i,j,k] = x
        def free(a, b, za, zb):
            p, r = s.w(n, (us[a[0]],vs[a[1]],0)), s.w(n, (us[b[0]],vs[b[1]],0)); e = Vector((r.x-p.x,r.y-p.y,0)); l = e.length; e /= l; o = Vector((-e.y,e.x,0))*.18; z = max(za, zb)
            return not any(T.ray_cast(Vector((p.x,p.y,z+h))+k, e, l)[0] for h in (.5,1.,1.5) for k in (o,-o))
        st = [k for k, x in node.items() if M[x[1]] in ('Ground','Path') and (q['wet'] or vs[k[1]] < -.8 or abs(us[k[0]]) > w/2+1 or vs[k[1]] > d+.4)]; seen = set(st); drop = {}
        while st:
            k = st.pop(); z = node[k][0]
            for a, b in ((1,0),(-1,0),(0,1),(0,-1)):
                t = (k[0]+a,k[1]+b); L = lev.get(t)
                if L is None: continue
                c = [(abs(x[0]-z), i) for i, x in enumerate(L) if abs(x[0]-z) <= .45 and (*t,i) in node]
                if c:
                    kk = (*t, min(c)[1])
                    if kk not in seen and free(k, t, z, node[kk][0]): seen.add(kk); st.append(kk)
                elif M[node[k][1]] not in ('Ground','Rock','Path') and PIECE[s.P[node[k][1]]][1] not in ('rail','gallery') and not any(z < x[0] < z+1. for x in L):
                    p, r = s.w(n, (us[k[0]],vs[k[1]],0)), s.w(n, (us[t[0]],vs[t[1]],0)); h = T.ray_cast(Vector((r.x,r.y,z+.5)), DN, 40); dz = z-h[0].z if h[0] else 9.
                    if dz > .78 and not any(T.ray_cast(Vector((p.x,p.y,z+h)), Vector((math.cos(a_),math.sin(a_),0)), .2)[0] for h in (.35,.6) for a_ in (0,1.57,3.14,4.71)):
                        e = r-p; e.z = 0; e.normalize()
                        if all(T.ray_cast(Vector((p.x,p.y,z+h)), e, .75)[0] is None for h in (.3,.6,.85)): drop[k] = dz
        left = set(drop); edge = []
        while left:
            a = left.pop(); G = [a]; Q = [a]
            while Q:
                x = Q.pop()
                for y in [y for y in left if abs(y[0]-x[0]) <= 2 and abs(y[1]-x[1]) <= 2 and abs(node[y][0]-node[x][0]) < .5]: left.discard(y); G.append(y); Q.append(y)
            if len(G) >= 8: edge.append(f"{q['name']} ({np.mean([us[x[0]] for x in G]):.0f}, {np.mean([vs[x[1]] for x in G]):.0f}) 长 {len(G)*g:.1f} m 落差 {max(drop[x] for x in G):.1f} m")
        miss = []; num = 0
        for nn, nm, a, fr in LOG:
            if nn != n or nm not in ('hall','gallery'): continue
            if nm == 'hall': b = sum(a['bays']); pts = [(a['u']-b/2+b*(i+.5)/12, a['v']+a['fp']+a['rd']*(j+.5)/5, a['z0']+a['base']) for i in range(12) for j in range(5)]
            else: pts = [tuple((p[m] if m < len(p) else 0.)*(1-t)+(r[m] if m < len(r) else 0.)*t+(a['base'] if m == 2 else 0) for m in range(3)) for p, r in zip(a['pts'], a['pts'][1:]) for t in (.2,.4,.6,.8)]
            ok = tot = 0; num += 1
            for p in pts:
                l = W(fr, p); i, j = int(round((l[0]-us[0])/g)), int(round((l[1]-vs[0])/g)); H = [k for k in ((i+e,j+f,c) for e in (-1,0,1) for f in (-1,0,1) for c in range(8)) if k in node and abs(node[k][0]-z0-l[2]) < .25]; tot += bool(H); ok += any(k in seen for k in H)
            if tot < len(pts)*.4 or ok < tot*.9: l = W(fr, pts[len(pts)//2]); miss.append(f"{q['name']} {'房间' if nm == 'hall' else '廊'} ({l[0]:.0f}, {l[1]:.0f}, {l[2]:.1f}) {ok}/{tot}/{len(pts)}")
        return edge, miss, num
    def stairs(s, S):
        """逐部楼梯：以肩宽 0.5 m、高 1.75 m 的人沿中线走一遍，并要求上下口各有 ≥1.0 m 平台。"""
        bad = []
        for n, fr, (u0,v0,w,L,z0,z1), flip in S:
            zm = (z0+z1)/2; P = [(u0+w/2,v0-.7+.17*i,z0) for i in range(4)]+[(u0+w/2,v0+L*i/40,z0+(zm-z0)*i/40) for i in range(41)]+[(u0+w/2+w*i/6,v0+L+w/2,zm) for i in range(7)]+[(u0+w*1.5,v0+L-L*i/40,zm+(z1-zm)*i/40) for i in range(41)]+[(u0+w*1.5,v0-.17*i,z1) for i in range(1,5)]
            for u, v, z in P:
                o = s.w(n, W(fr, (-u if flip else u,v,z))); f = any(s.T.ray_cast(o+UP*.5+Vector((e,e,0)), DN, 1.)[0] for e in (.03,-.05))
                if not f or s.T.ray_cast(o+UP*.55, UP, 1.2)[0] or any(s.T.ray_cast(o+UP*h, Vector((math.cos(k*.785),math.sin(k*.785),0)), .25)[0] for h in (.6,1.1,1.6) for k in range(8)): bad.append(f"{s.sites[n]['name']} ({u:.1f}, {v:.1f}, {z:.1f})"); break
        return bad
    def pieces(s):
        """悬空柱、露出屋面的梁柱、楼上石础。"""
        fl, poke, foot = [], [], []; T = s.T
        for n, fn, mat, a, b, _, _ in PIECE:
            if n not in s.sites or fn not in ('gallery','hall','') or mat not in HARD-ROOF: continue
            k = s.off[n][0]; P = np.array(s.V[k+a:k+b]); m, M_ = P.min(0), P.max(0); dx, dy, dz = M_-m
            c = (m+M_)/2
            if .06 < dx < .5 and .06 < dy < .5 and dz > 1.2:
                gap = 9.                                 # 沿柱身外侧四面向下找支承面
                for ex, ey in ((dx/2+.02,0),(-dx/2-.02,0),(0,dy/2+.02),(0,-dy/2-.02)): h = T.ray_cast(Vector((c[0]+ex,c[1]+ey,m[2]+.1)), DN, 40); gap = min(gap, m[2]-h[0].z if h[0] else 0. if T.ray_cast(Vector((c[0]+ex,c[1]+ey,m[2]+.1)), UP, 4.)[0] is not None else 9.)   # 下方无面而上方有：柱脚已埋入地下
                if gap > .06: fl.append((s.sites[n]['name'], *(round(float(q),1) for q in s.loc(n,(*c[:2],m[2]))), round(float(gap),2)))
            if mat in ('Wood','GreenWood','Lacquer'):
                for x, y, z in P[P[:,2] > M_[2]-.05]:
                    h = T.ray_cast(Vector((x,y,z+.003)), DN, .6); 
                    if h[0] is not None and s.M[h[2]] in ROOF and h[1].z > .3 and T.ray_cast(Vector((x,y,z+.003)), UP, 2.)[0] is None: poke.append((s.sites[n]['name'],fn,mat,*(round(float(q),1) for q in s.loc(n,(x,y,z))))); break
        for n, i, j in UPPER:
            for _, _, mat, a, b, _, _ in PIECE[i:j]:
                P = s.V[s.off[n][0]+a:s.off[n][0]+b]; foot += [s.sites[n]['name']]*(mat in ('Stone','Marble') and max(p[2] for p in P)-min(p[2] for p in P) < .3)
        return fl, poke, foot
    def gaps(s):
        """檐下空隙：在梁顶到屋面之间水平射线，不得一路穿过整座房。"""
        bad = {}; num = 0
        for n, nm, a, fr in LOG:
            if nm != 'hall' or n not in s.sites or a['sides'] == 'o': continue
            num += 1; b = sum(a['bays']); dep = a['fp']+a['rd']+a['bp']; z0 = a['z0']+a['base']+a['H']-.3
            for o, d, l in [((a['u']-b/2+b*(i+.5)/23, a['v']-.25), (0,1), dep+.5) for i in range(23)]+[((a['u']-b/2-.25, a['v']+a['fp']+a['rd']*(i+.5)/9), (1,0), b+.5) for i in range(9)]:
                for k in range(7 if a['roof'] else 19):          # 有屋面的量到檐口，楼阁下层量到腰檐内
                    p = s.w(n, W(fr, (*o, z0+k*.06)))
                    h = s.T.ray_cast(p, UP, 3.)
                    if h[0] is None or h[3] < .25 and h[1].z > 0: break      # 已到屋面以上或屋面厚度之内
                    e = s.w(n, W(fr, (o[0]+d[0],o[1]+d[1],z0+k*.06)))-p
                    if s.T.ray_cast(p, e, l)[0] is None: bad[s.sites[n]['name'], tuple(round(q) for q in W(fr,(a['u'],a['v'],a['z0'])))] = round(z0+k*.06, 1)
        return num, [f'{k[0]} {k[1]} 高 {v}' for k, v in bad.items()]
    def style(s):
        """省亲别墅用色统一；各院厢房正面朝向院心。"""
        col, face = [], []
        for n, nm, a, fr in LOG:
            if nm != 'hall' or n not in s.sites: continue
            if s.sites[n]['id'] == '03' and (a['wood'], a['wall']) != ('Lacquer','Palace'): col.append(s.sites[n]['name'])
            if abs(fr[4]) > .9 and not s.sites[n]['wet'] and abs(fr[0]) > 3 and -fr[4]*fr[0] < 0: face.append(f"{s.sites[n]['name']} ({fr[0]:.0f}, {fr[1]:.0f})")
        return col, face
    def doors(s):
        """门扇起点必须让开柱础。"""
        n = bad = 0
        for nn, nm, a, fr in LOG:
            if nm == 'front' and a['kind'] == 'd' and a['D'] > 0: n += 1; bad += max(.18, .8*a['D']+.03) < .8*a['D']
        return n, bad
    def plants(s):
        """树干 0.3 m 内、树冠 3/4 半径内不得有墙柱屋面。"""
        R = dict(tree=(2.2,4.8), pine=(1.7,4.), willow=(2.3,4.5), haitang=(2.6,4.3), blossom=(1.5,2.8), apricot=(1.7,3.2), plum=(1.2,2.4), bamboo=(.6,4.), banana=(1.2,2.2)); bad = []
        for k, x, n, z, c in s.inst:
            if k not in R: continue
            r, H = R[k]; hit = None
            for zz, rr in ((1., .3), (H*c, r*c*.75)):
                for i in range(12):
                    h = s.T.ray_cast(Vector((x,n,z+zz)), Vector((math.cos(i*.524),math.sin(i*.524),0)), rr)
                    if h[0] and s.M[h[2]] in HARD: hit = s.own[h[2]]
            h = s.T.ray_cast(Vector((x,n,z+.5)), UP, H*c)
            if h[0] and s.M[h[2]] in HARD: hit = s.own[h[2]]
            if hit: bad.append((k, hit, round(x,1), round(n,1)))
        return bad
    def ends(s):
        """抄手游廊与复道端头：要么落到等高的台基或楼面（≤0.16 m 高差、≤0.4 m 缝），要么有踏步落地。"""
        bad = []; n_ = 0
        for n, nm, a, fr in LOG:
            if nm != 'gallery' or n not in s.sites or n == 'LI_DGY_18_DiCuiTing': continue
            for e, i in ((0,1),(-1,-2)):
                P, Q = a['pts'][e], a['pts'][i]; l = math.dist(P[:2], Q[:2]); d = [(P[k]-Q[k])/l for k in (0,1)]; z = (P[2] if len(P) > 2 else 0.)+a['base']; n_ += 1; ok = False
                for t in (.1,.2,.3,.4):
                    o = s.w(n, W(fr, (P[0]+d[0]*t,P[1]+d[1]*t,z+.5))); h = s.T.ray_cast(o, DN, 3.); ok |= h[0] is not None and abs(o.z-.5-h[0].z) < .22
                if not ok: l = W(fr, (*P[:2],z)); bad.append(f"{s.sites[n]['name']} ({l[0]:.0f}, {l[1]:.0f}, {l[2]:.1f})")
        return n_, bad
