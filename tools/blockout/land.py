"""地形高程、水系、道路、外围墙与园外体块。内部用 (x, n)，n = -y_ue = 北。"""
import json, os, random
import numpy as np
from geom import *
import arch as A
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
CFG = json.load(open(os.path.join(ROOT, 'data', 'garden.json'), encoding='utf-8'))
W = CFG['water']; LV = W['level']

def site_frame(s):
    """返回院门（Pivot）所在 (x, n, z) 与旋转角。总表锚点按占地中心解释，01 为正门线。"""
    x, y, z = s['anchor']; n = -y; d = s['size'][1]; a = math.radians(s['yaw'])
    if s['pivot'] == 'gate' or s['wet']: return x, n, z, s['yaw']
    return x + sin(a)*d/2, n - cos(a)*d/2, z, s['yaw']
def local(s, X, N):
    """世界 → 院落局部，返回相对占地中心的 (u, v)。"""
    x, y, _ = s['anchor']; a = math.radians(-s['yaw']); dx, dn = X-x, N+y; return dx*cos(a)-dn*sin(a), dx*sin(a)+dn*cos(a)
def smooth(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def segdist(X, N, a, b):
    ax, an = a[0], -a[1]; bx, bn = b[0], -b[1]; dx, dn = bx-ax, bn-an; L = dx*dx+dn*dn or 1e-9
    t = np.clip(((X-ax)*dx+(N-an)*dn)/L, 0, 1); return np.hypot(X-ax-t*dx, N-an-t*dn), t
def water_sdf(X, N):
    """<0 为水面。"""
    X = np.asarray(X, float); N = np.asarray(N, float); D = np.full(np.broadcast(X, N).shape, 1e3)
    for cx, cy, rx, ry in W['lakes']:
        q = np.hypot((X-cx)/rx, (N+cy)/ry); D = np.minimum(D, (q-1)*min(rx, ry))
    for st in W['streams']:
        for a, b in zip(st, st[1:]):
            d, t = segdist(X, N, a, b); D = np.minimum(D, d-(a[2]+(b[2]-a[2])*t))
    for a, b, h in W['causeways']: d, _ = segdist(X, N, a, b); D = np.maximum(D, h-d)
    return D
def dry_pads(): return [s for s in CFG['sites'] if not s['wet']]
def hills(X, N):
    g = lambda cx, cy, sx, sy, h: h*np.exp(-((X-cx)/sx)**2-((N+cy)/sy)**2)
    H = g(-203,-190,34,26,13.5)+g(-165,-206,42,13,7)+g(-95,-206,46,11,5.5)+g(-25,-208,46,9,3.2)+g(60,-206,40,11,4.2)+g(218,-166,26,26,5)+g(245,-190,22,20,4)
    H = H+g(-246,20,13,70,3.2)+g(250,20,11,60,2.4)+g(-60,196,34,9,2.6)+g(62,194,34,9,2.8)+g(-32,190,9,8,2.6)+g(32,190,9,8,2.6)+g(36,90,11,15,1.1)+g(-36,92,16,14,1.3)+g(-80,10,15,20,1.6)
    return H*smooth((275-np.abs(X))/16)*smooth((225-np.abs(N))/14)
ROADH = None
PADS = [(191.2, 126.7, 4.5, 3.1, 1.1, 1.4)]                  # 院落外单栋房屋的平整地坪：(x, n, 半宽, 半深, 标高, 放坡长)，沁芳闸守闸房
def height(X, N, carve=True, road=True):
    X = np.asarray(X, float); N = np.asarray(N, float); H = hills(X, N)+.12*np.sin(X*.11)*np.cos(N*.09)*((np.abs(X)<270)&(np.abs(N)<220))
    for s in dry_pads():
        u, v = local(s, X, N); w, d = s['size']; z = s['anchor'][2]; c = v if s['pivot'] == 'center' else v-d/2+13
        q = np.hypot(np.maximum(np.abs(u)-w/2-.6, 0), np.maximum(np.abs(c)-d/2-.6, 0)); b = max(4., 5.*abs(z)) if z < 10 else 26.; k = 1-smooth(q/b); H = H*(1-k)+z*k
    if road:                                             # 道路把横坡压平
        for name, w, pts in CFG['roads']:
            if name.startswith('山道'):
                for (a, b), (ha, hb) in zip(zip(pts, pts[1:]), climb(pts)):
                    d, t = segdist(X, N, a, b); T = ha+(hb-ha)*t; k = 1-smooth((d-w/2-.3)/(4+1.9*np.abs(H-T))); H = H*(1-k)+T*k
        for s in dry_pads():                             # 山道不侵入院坪
            u, v = local(s, X, N); w, d = s['size']
            if s['anchor'][2] > 3: H = np.where((np.abs(u) < w/2+.4)&(np.abs(v) < d/2+.4), s['anchor'][2], H)
    if road:
        for cx, cn, hw, hd, z, b in PADS: q = np.hypot(np.maximum(np.abs(X-cx)-hw, 0), np.maximum(np.abs(N-cn)-hd, 0)); k = 1-smooth(q/b); H = H*(1-k)+z*k
    if carve:
        D = water_sdf(X, N); bank = smooth((D+.2)/2.2); H = np.where(D > 2, H, np.minimum(H, LV-.05)*(1-bank)+H*bank) ; H = np.where(D < 0, np.maximum(-2.5, LV-.05-.55*(-D)), H)
    return H
def climb(pts):
    """山道按长度均匀爬升。"""
    L = [0]; 
    for a, b in zip(pts, pts[1:]): L.append(L[-1]+hypot(b[0]-a[0], b[1]-a[1]))
    f = lambda p: float(height(p[0], -p[1], False, False)); z0, z1 = f(pts[0]), f(pts[-1]); return [(z0+(z1-z0)*a/L[-1], z0+(z1-z0)*b/L[-1]) for a, b in zip(L, L[1:])]

def grid_mesh(B, xs, ns, Z, mat, keep=None):
    I = {}; V = []; F = []
    def vid(i, j):
        if (i,j) not in I: I[i,j] = len(V); V.append((xs[i], ns[j], float(Z[j,i])))
        return I[i,j]
    for j in range(len(ns)-1):
        for i in range(len(xs)-1):
            if keep is None or keep[j:j+2, i:i+2].any(): F.append((vid(i,j), vid(i+1,j), vid(i+1,j+1), vid(i,j+1)))
    B.add(V, F, mat)
def terrain(step=1.25):
    xs = np.arange(-335, 335.1, step); ns = np.arange(-300, 300.1, step); X, N = np.meshgrid(xs, ns); return xs, ns, height(X, N)
def build_terrain(B, step=1.25): xs, ns, Z = terrain(step); grid_mesh(B, xs, ns, Z-.03, 'Ground')
def build_water(B, step=1.25):
    xs = np.arange(-277, 277.1, step); ns = np.arange(-226, 226.1, step); X, N = np.meshgrid(xs, ns); D = water_sdf(X, N)
    Z = np.where((X > 186)&(N > 60), W['upstream'], LV); grid_mesh(B, xs, ns, Z, 'Water', (D < 1.3))

def densify(pts, st=1.5):
    O = []
    for a, b in zip(pts, pts[1:]):
        k = max(1, int(hypot(b[0]-a[0], b[1]-a[1])/st)); O += [(a[0]+(b[0]-a[0])*i/k, a[1]+(b[1]-a[1])*i/k) for i in range(k)]
    return O+[tuple(pts[-1])]
def soften(pts, r=5.):
    """折线转角倒圆。"""
    O = [tuple(pts[0])]
    for p, c, n in zip(pts, pts[1:], pts[2:]):
        la, lb = hypot(p[0]-c[0], p[1]-c[1]), hypot(n[0]-c[0], n[1]-c[1]); k = min(r, la*.45, lb*.45); a = [c[i]+(p[i]-c[i])*k/la for i in (0,1)]; b = [c[i]+(n[i]-c[i])*k/lb for i in (0,1)]
        O += [tuple((1-t)**2*a[i]+2*t*(1-t)*c[i]+t*t*b[i] for i in (0,1)) for t in (0,.25,.5,.75,1)]
    return O+[tuple(pts[-1])]
def near_bridge(x, n, m=.5):
    for b in CFG['bridges']:
        cx, cy = b[1]; a = math.radians(b[2]); dx, dn = x-cx, n+cy; l = -dx*sin(a)*-1 if False else dx*sin(a)+dn*cos(a); w = dx*cos(a)-dn*sin(a)
        if abs(l) < b[4]/2+m and abs(w) < b[5]/2+1.5: return b[0]
    for s in CFG['sites']:
        if s['wet'] and s['id'] in ('02','12','18','14'):
            if s['id'] == '12':
                u, v = local(s, x, n)
                if abs(u) < 4 and abs(v) < 8+m: return s['name']
                continue
            u, v = local(s, x, n)
            if abs(u) < s['size'][0]/2+.5 and abs(v) < s['size'][1]/2+.5: return s['name']
def build_roads(B):
    for name, w, pts in CFG['roads']:
        P = densify(soften(pts)); run = []
        def flush():
            if len(run) > 1:
                R = []
                for i, p in enumerate(run):
                    a, b = run[max(0,i-1)], run[min(len(run)-1,i+1)]; l = hypot(b[0]-a[0], b[1]-a[1]); nx, nn = (b[1]-a[1])/l, (b[0]-a[0])/l
                    R.append([(p[0]+nx*k*w/2, -p[1]+nn*k*w/2) for k in (1,.5,0,-.5,-1)])
                R = [[(x, n, max(float(height(x, n)), float(height(r[2][0], r[2][1])))+.07) for x, n in r] for r in R]; B.sheet([r[::-1] for r in R][::-1], .35, 'Path')
            run.clear()
        for p in P:
            if water_sdf(p[0], -p[1]) < .9 or near_bridge(p[0], -p[1], -.8): flush()
            else: run.append(p)
        flush()
def build_bridges(B):
    for name, (cx, cy), ang, kind, L, w, _ in CFG['bridges']:
        with B.push(cx, -cy, 0, -ang):
            g = .05
            if kind == 'waist': A.arch_bridge(B, L, w, [], 1.85, 'Wood', LV, g, .85, 0, th=.22, waist=1.55); [B.cbox(0, s*L*.46, -2.4, 2.4, .9, 2.35, 'Stone') for s in (-1,1)]; [B.cyl(u, s*2.9, -2.5, .9, .12, 'Wood', 8) for s in (-1,1) for u in (-.6,.6)]
            elif kind == 'arch': A.arch_bridge(B, L, w, [(0, 5.6, 1.8)], 1.25, 'Stone', LV, g, .7)
            elif kind == 'high': A.arch_bridge(B, L, w, [(0, 6.4, 2.6)], 1.95, 'Stone', LV, g, .8)
            elif kind == 'plain': A.arch_bridge(B, L, w, [(-3,3.4,1.05),(3,3.4,1.05)] if L < 14 else [(0,6.2,1.45)], .75, 'Stone', LV, g, .8)
            elif kind == 'slab':
                for k in (-1,0,1): B.box(k*w/3-w/6+.02, k*w/3+w/6-.02, -L/2, L/2, LV+.55+.3, LV+.55+.62, 'Stone')
                for s in (-2.2, 2.2): B.cbox(0, s, -2.4, w*.9, .5, 2.25, 'Stone')
            elif kind == 'zig': A.zigzag(B, [(0,-L/2),(0,-2.4),(1.9,-2.4+.01),(1.9,2.4),(0,2.41),(0,L/2)], w, .02, 'Wood', 1.9, 'Wood', .78)
            elif kind == 'bamboo': A.zigzag(B, [(0,-L/2),(.9,-2.6),(-.9,2.6),(0,L/2)], w, .0, 'Bamboo', 1.9)
def build_wall(B):
    w = CFG['wall']; X, Y, h = w['x'], w['y'], w['h']; gs = w['gates']
    def run(a, b, gaps=()):                              # 顺地势分段跌落
        L = hypot(b[0]-a[0], b[1]-a[1]); k = max(1, round(L/12.5)); cuts = sorted({i/k for i in range(k+1)})
        for s, t in zip(cuts, cuts[1:]):
            p, q = [(a[i]+(b[i]-a[i])*s) for i in (0,1)], [(a[i]+(b[i]-a[i])*t) for i in (0,1)]; z = max(float(height(*p)), float(height(*q)), 0.); l = hypot(q[0]-p[0], q[1]-p[1]); g = []
            for m, wd in gaps:
                if s*L-1e-6 <= m < t*L-1e-6: g = [(0, m-s*L, wd)]
            A.wallrun(B, [(*p, z), (*q, z)], h-.45, .5, g, 'Wall', 1.2, 'Roof')
    S = [(g[2], g[3]) for g in gs if g[1] == 'S']; Nn = [(g[2], g[3]) for g in gs if g[1] == 'N']
    run((-X,-Y), (-28,-Y), [(X+x, d) for x, d in S if x < 0]); run((28,-Y), (X,-Y), [(x-28, d) for x, d in S if x > 0]); run((-28,-Y), (-28,-220)); run((28,-220), (28,-Y))
    run((X,-Y), (X,Y)); run((X,Y), (-X,Y), [(X-x, d) for x, d in Nn]); run((-X,Y), (-X,-Y))
    for name, side, x, wd in gs:                         # 角门门房
        n = -Y if side == 'S' else Y; i = 1 if side == 'S' else -1
        with B.push(x, n, max(0., float(height(x, n))), 0 if i == 1 else 180):
            for sg in (-1,1): B.cbox(sg*(wd/2+.3), 0, 0, .6, 1.3, 3.4, 'Wall')
            B.box(-wd/2, wd/2, -.4, .4, 2.5, 3.4, 'Wood'); A.roof_gable(B, wd/2+.6, .8, 3.4, 1.3, .5, 'Roof'); A.hall(B, 5.6, 1.2, [2.6,2.6], 0, 4., 0, .3, 2.7, 2.0, .2, fr='dw')
def build_context(B):
    """园外借景：荣宁二府屋群、北街、远山。"""
    R = random.Random(7)
    def house(x, n, w, d, h, ang=0):
        with B.push(x, n, 0, ang): B.box(-w/2, w/2, -d/2, d/2, 0, h, 'Context'); A.roof_gable(B, w/2, d/2, h, d*.34, .7, 'Context', fill='Context')
    for x0, x1 in ((-262,-34),(34,262)):
        x = x0
        while x < x1-20:
            w = R.uniform(24,32)
            for r in range(2 if w else 1):
                n = -252-r*26; house(x+w/2, n, w-8, 9, 4.2); house(x+2, n-13, 13, 5.5, 3.2, 90); house(x+w-2, n-13, 13, 5.5, 3.2, 90)
            x += w
    x = -265
    while x < 265: w = R.uniform(10,17); house(x+w/2, 247+R.uniform(-1,1), w-1.5, 6.5, 2.9); house(x+w/2, 268+R.uniform(-2,2), w-3, 6, 2.8); x += w
    B.box(-335,335,229,237,-.1,.06,'Path'); B.box(-16,16,-262,-236,-.1,.06,'Path')
    for a, b, c, d in ((-40000,40000,300,40000),(-40000,40000,-40000,-300),(-40000,-335,-300,300),(335,40000,-300,300)): B.box(a,b,c,d,-.6,-.06,'GroundFar')
    for k, (r, h, sd) in enumerate(((2200,70,1),(3000,130,2),(3900,210,3))):     # 北面与西面远山剪影，两端渐低入地
        pts = []
        for i in range(121): a = math.radians(40+i*1.5); z = h*min(1, i/16, (120-i)/16)**1.3*(.45+.55*abs(noise.noise(Vector((i*.13,sd*9.1,0)))*1.6)); pts.append((r*cos(a), r*sin(a), z))
        B.sheet([[(p[0],p[1],-5) for p in pts],[(p[0]*1.06,p[1]*1.06,p[2]) for p in pts]], 2, 'Context')
