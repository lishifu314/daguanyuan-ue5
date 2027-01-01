"""白模几何基础库。单位米；局部坐标 u=东, v=北, z=上（Blender 轴向）。UE 世界坐标 = (u, -v, z) * 100。"""
import math
from math import sin, cos, pi, hypot
from mathutils import Vector, noise

def volume(vs, fs):
    """有向体积的 6 倍；为负说明面朝内。"""
    o = [sum(p[i] for p in vs)/len(vs) for i in range(3)]; t = 0.
    for f in fs:
        ax, ay, az = (vs[f[0]][i]-o[i] for i in range(3))
        for p, q in zip(f[1:], f[2:]):
            bx, by, bz = (vs[p][i]-o[i] for i in range(3)); dx, dy, dz = (vs[q][i]-o[i] for i in range(3)); t += ax*(by*dz-bz*dy)+ay*(bz*dx-bx*dz)+az*(bx*dy-by*dx)
    return t

class Mesh:
    """收集面片；push/pop 管理局部坐标系（平移 + 绕 Z 旋转）。"""
    def __init__(s, name):
        s.name = name; s.k = 0; s.v = []; s.f = []; s.m = []; s.stack = [(0., 0., 0., 1., 0.)]
    def push(s, u=0, v=0, z=0, ang=0):
        x, y, w, c, n = s.stack[-1]; a = math.radians(ang); ca, sa = cos(a), sin(a)
        s.stack.append((x + c*u - n*v, y + n*u + c*v, w + z, c*ca - n*sa, n*ca + c*sa)); return s
    def __enter__(s): return s
    def __exit__(s, *a): s.stack.pop()
    def add(s, vs, fs, mat):
        x, y, w, c, n = s.stack[-1]; k = len(s.v)
        if len(vs) < 3000 and volume(vs, fs) < 0: fs = [tuple(reversed(f)) for f in fs]   # 保证法线朝外
        e = (0.,0.,0.)
        if len(vs) < 400: s.k += 1; e = ((s.k*5%7-3)*.0006, (s.k*3%7-3)*.0006, (s.k*4%11)*.0006)   # 毫米级错位，避免共面闪烁
        s.v.extend((x + c*p[0] - n*p[1] + e[0], y + n*p[0] + c*p[1] + e[1], w + p[2] + e[2]) for p in vs)
        s.f.extend(tuple(i + k for i in f) for f in fs); s.m.extend([mat]*len(fs))
    # ---- 基本体
    def box(s, u0, u1, v0, v1, z0, z1, mat):
        if u1 - u0 < 1e-5 or v1 - v0 < 1e-5 or z1 - z0 < 1e-5: return
        p = [(u0,v0,z0),(u1,v0,z0),(u1,v1,z0),(u0,v1,z0),(u0,v0,z1),(u1,v0,z1),(u1,v1,z1),(u0,v1,z1)]
        s.add(p, [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], mat)
    def cbox(s, u, v, z0, w, d, h, mat): s.box(u-w/2, u+w/2, v-d/2, v+d/2, z0, z0+h, mat)
    def cyl(s, u, v, z0, z1, r, mat, n=12, r1=None):
        r1 = r if r1 is None else r1
        a = [(u+r*cos(2*pi*i/n), v+r*sin(2*pi*i/n), z0) for i in range(n)] + [(u+r1*cos(2*pi*i/n), v+r1*sin(2*pi*i/n), z1) for i in range(n)]
        s.add(a, [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)] + [tuple(reversed(range(n))), tuple(range(n,2*n))], mat)
    def bar(s, a, b, w, h, mat):
        """a→b 的方截面杆件，a、b 为截面底边中心，可倾斜。"""
        dx, dy = b[0]-a[0], b[1]-a[1]; l = hypot(dx, dy)
        if l < 1e-6: return
        nx, ny = -dy/l*w/2, dx/l*w/2; p = []
        for q in (a, b):
            for sg, dz in ((-1,0),(1,0),(1,h),(-1,h)): p.append((q[0]+sg*nx, q[1]+sg*ny, q[2]+dz))
        s.add(p, [(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)], mat)
    def prism(s, pts, z0, z1, mat):
        """逆时针多边形竖向拉伸（凸多边形）。"""
        n = len(pts); s.add([(*p,z0) for p in pts]+[(*p,z1) for p in pts],
            [(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(reversed(range(n))),tuple(range(n,2*n))], mat)
    def sheet(s, rows, th, mat, closed=False):
        """点阵曲面加厚：rows[i][j] 自檐向脊；closed 表示每行首尾相接。"""
        R, C = len(rows), len(rows[0]); vs = [p for r in rows for p in r] + [(p[0],p[1],p[2]-th) for r in rows for p in r]; o = R*C; fs = []
        cc = C if closed else C-1
        for i in range(R-1):
            for j in range(cc):
                a, b, c, d = i*C+j, i*C+(j+1)%C, (i+1)*C+(j+1)%C, (i+1)*C+j
                fs += [(a,b,c,d), (o+d,o+c,o+b,o+a)]
        for j in range(cc):
            a, b = j, (j+1)%C; fs.append((b,a,o+a,o+b)); a += (R-1)*C; b += (R-1)*C; fs.append((a,b,o+b,o+a))
        if not closed:
            for i in range(R-1):
                a, b = i*C, (i+1)*C; fs.append((a,b,o+b,o+a)); a += C-1; b += C-1; fs.append((b,a,o+a,o+b))
        s.add(vs, fs, mat)
    def rock(s, c, r, seed=0, mat='Rock', keep=None, sub=3, rough=.38, cut=None):
        """噪声位移的山石。keep(u,v,z)->(u,v,z) 可把顶点推出洞口净空。"""
        V, F = ico(sub); out = []
        for p in V:
            q = Vector(p); d = 1 + rough*noise.noise(q*1.7+Vector((seed*7.1,seed*3.3,0))) + rough*.5*noise.noise(q*4.1+Vector((0,seed*5.7,seed)))
            w = (c[0]+p[0]*r[0]*d, c[1]+p[1]*r[1]*d, c[2]+p[2]*r[2]*d); out.append(keep(*w) if keep else w)
        if cut: F = [f for f in F if not cut([out[i] for i in f])]   # 去掉横跨洞口的面
        s.add(out, F, mat)

_ico = {}
def ico(n):
    if n in _ico: return _ico[n]
    t = (1+5**.5)/2
    V = [Vector(p).normalized() for p in [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]]
    F = [(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        c = {}; G = []
        def mid(a, b):
            k = (min(a,b), max(a,b))
            if k not in c: c[k] = len(V); V.append(((V[a]+V[b])/2).normalized())
            return c[k]
        for a, b, d in F:
            x, y, z = mid(a,b), mid(b,d), mid(d,a); G += [(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        F = G
    _ico[n] = ([tuple(v) for v in V], F); return _ico[n]
