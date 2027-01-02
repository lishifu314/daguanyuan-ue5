"""清式建筑白模构件：举架屋面、殿堂、游廊、院墙、桥、楼梯。"""
from geom import *

ROOF_TH = .22
def ju(o, half, h, ov):
    """举架曲线：o 为自檐口向内的水平距离；檐柱线处高 0，脊处高 h，坡度自 0.8h/half 渐增到 1.2h/half。"""
    t = (o-ov)/half; return h*(.8*t + .2*t*t) if t > 0 else h*.8*t

def ridge(B, a, b, mat, h=.3, w=.3): B.bar(a, b, w, h, mat)

def roof_gable(B, hw, hd, z, h, ov, mat, end=.18, kind='ying', fill='Wall', wall_hw=None):
    """硬山/悬山/卷棚。hw、hd 为柱网半宽、半深，z 为檐柱顶，h 为屋顶净高（含脊）。"""
    top = h-.3 if kind != 'juan' else h
    n = 9; prof = []
    for i in range(n+1):
        o = (hd+ov)*i/n; prof.append((-(hd+ov)+o, ju(o, hd, top, ov)))
    if kind == 'juan':                                   # 罗锅椽：近脊处改为圆弧
        r = min(.9, hd*.3); k = [p for p in prof if p[0] < -r]; zr = ju(hd+ov-r, hd, top, ov); sl = (ju(hd+ov-r+.01, hd, top, ov)-zr)/.01
        pk = zr+sl*r/2; f = top/pk
        prof = [(y, q*f if q > 0 else q) for y, q in k] + [(-r+r*i/4, (pk-sl*r/2*((1-i/4)**2))*f) for i in range(5)]
    full = prof + [(-y, q) for y, q in reversed(prof[:-1])]
    e = hw+end
    B.sheet([[(-e, y, z+q) for y, q in reversed(full)], [(e, y, z+q) for y, q in reversed(full)]], ROOF_TH, mat)
    if kind != 'juan': ridge(B, (-e,0,z+top-.02), (e,0,z+top-.02), mat, .32)
    if fill:                                             # 山花封护
        for sg in (-1, 1):
            u = sg*(wall_hw or hw); a = [(y, q-ROOF_TH*.5) for y, q in full if abs(y) <= hd+1e-6 or q > 0]
            a = [(-hd, -.42), (-hd, -.02)] + [p for p in a if abs(p[0]) < hd and p[1] > 0] + [(hd, -.02), (hd, -.42)]; m = len(a)
            vs = [(u-.12, y, z+q) for y, q in a] + [(u+.12, y, z+q) for y, q in a]
            B.add(vs, [tuple(reversed(range(m))), tuple(range(m, 2*m))] + [(i, i+1, m+i+1, m+i) for i in range(m-1)], fill)

def _ring(hw, hd, z, lift, n=10):
    """矩形圈，角部起翘。从东南角起逆时针。"""
    P = []; c = [(-hw,-hd),(hw,-hd),(hw,hd),(-hw,hd)]
    for k in range(4):
        a, b = c[k], c[(k+1)%4]; l = hypot(b[0]-a[0], b[1]-a[1])
        for i in range(n):
            t = i/n; d = min(t, 1-t)*l; P.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, z + lift*max(0, 1-d/2.2)**2))
    return P

def roof_hipgable(B, hw, hd, z, h, ov, mat, fill='Wall'):
    """歇山：下部四坡，上部两坡加山花。"""
    top = h-.35; ins = ov + min(hd*.45, 2.4); rows = []
    for i in range(6):
        o = ins*i/5; rows.append(_ring(hw+ov-o, hd+ov-o, z+ju(o, hd, top, ov), .32*(1-i/5)))
    B.sheet(rows, ROOF_TH, mat, closed=True)
    X = hw+ov-ins; Y = hd+ov-ins; prof = []
    for i in range(7):
        y = -Y + Y*i/6; prof.append((y, ju(hd+ov+y, hd, top, ov)))
    full = prof + [(-y, q) for y, q in reversed(prof[:-1])]; e = X+.35
    B.sheet([[(-e,y,z+q+.01) for y, q in reversed(full)], [(e,y,z+q+.01) for y, q in reversed(full)]], ROOF_TH, mat)
    ridge(B, (-e,0,z+top-.02), (e,0,z+top-.02), mat, .37, .36)
    m = len(full)
    for sg in (-1, 1):
        u = sg*X; vs = [(u-.1,y,z+q-.1) for y, q in full] + [(u+.1,y,z+q-.1) for y, q in full]
        B.add(vs, [tuple(reversed(range(m))), tuple(range(m,2*m))]+[(i,i+1,m+i+1,m+i) for i in range(m-1)]+[(m-1,0,m,2*m-1)], fill)

def roof_skirt(B, hw, hd, hw2, hd2, z, rise, ov, mat):
    """腰檐：自外檐收到内圈 (hw2, hd2)。"""
    rows = []
    for i in range(5):
        t = i/4; q = rise*(.75*t+.25*t*t)
        rows.append(_ring(hw+ov+(hw2-hw-ov)*t, hd+ov+(hd2-hd-ov)*t, z-.45+q+.45*t, .3*(1-t)))
    B.sheet(rows, ROOF_TH, mat, closed=True)

def roof_pyramid(B, r, z, h, ov, mat, n=4, fin=.65, r2=0., lift=.34):
    """攒尖。r 为柱网内切半径；r2>0 时收成腰檐。"""
    k = 1/cos(pi/n); top = h-fin if not r2 else h; seg = 8; rows = []; R = 8
    for i in range(R+1):
        t = i/R; rr = (r+ov)*(1-t) + r2*t; rr = max(rr, .05); q = top*(.55*t+.45*t*t) if not r2 else top*(.7*t+.3*t*t); base = -.4*(1-t); P = []
        for s_ in range(n):
            a = -pi/2 - pi/n + 2*pi*s_/n; b = a+2*pi/n; pa = (rr*k*cos(a), rr*k*sin(a)); pb = (rr*k*cos(b), rr*k*sin(b)); l = hypot(pb[0]-pa[0], pb[1]-pa[1])
            for j in range(seg):
                f = j/seg; d = min(f,1-f)*l; P.append((pa[0]+(pb[0]-pa[0])*f, pa[1]+(pb[1]-pa[1])*f, z+base+q+lift*(1-t)*max(0,1-d/1.8)**2))
        rows.append(P)
    B.sheet(rows, ROOF_TH*.8, mat, closed=True)
    if not r2: B.cyl(0, 0, z+top-.15, z+top+fin*.55, .2, mat, 12, .26); B.cyl(0, 0, z+top+fin*.55, z+h, .26, mat, 12, .04)

ROOFS = dict(ying=lambda B,*a,**k: roof_gable(B,*a,**k), juan=lambda B,*a,**k: roof_gable(B,*a,kind='juan',**k),
             thatch=lambda B,*a,**k: roof_gable(B,*a,end=.7,**k), xie=lambda B,*a,**k: roof_hipgable(B,*a,**k))

def lattice(B, a, b, z0, z1, mat='Wood', pane='Paper', nx=3, nz=4, skirt=.3):
    """隔扇/窗：边框 + 裙板 + 棂条 + 窗纸，沿 a→b。"""
    L = hypot(b[0]-a[0], b[1]-a[1]); h = z1-z0
    if L < .15 or h < .2: return
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
    with B.push(a[0], a[1], z0, ang):
        for u in (0, L-.07): B.box(u, u+.07, -.035, .035, 0, h, mat)
        zs = h*skirt; B.box(.07, L-.07, -.035, .035, 0, .07, mat); B.box(.07, L-.07, -.035, .035, h-.07, h, mat)
        if skirt: B.box(.07, L-.07, -.02, .02, .07, zs, mat)
        B.box(.07, L-.07, -.006, .006, max(zs,.07), h-.07, pane)
        for i in range(1, nx): u = L*i/nx; B.box(u-.014, u+.014, -.025, .025, max(zs,.07), h-.07, mat)
        for i in range(1, nz): z = zs+(h-zs)*i/nz; B.box(.07, L-.07, -.022, .022, z-.014, z+.014, mat)

def front(B, a, b, z, H, kind, mat='Wood', wall='Wall', doorw=None, D=0.):
    """一开间的立面：d 隔扇门（中间留净空）、w 槛墙支摘窗、s 实墙、o 敞开、D 门洞（实墙开门）。"""
    L = hypot(b[0]-a[0], b[1]-a[1]); ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0]))
    with B.push(a[0], a[1], z, ang):
        if kind == 'o': return
        if kind == 's': B.box(0, L, -.12, .12, 0, H, wall); return
        if kind == 'D':
            w = doorw or 1.2; B.box(0, (L-w)/2, -.12, .12, 0, H, wall); B.box((L+w)/2, L, -.12, .12, 0, H, wall); B.box((L-w)/2, (L+w)/2, -.12, .12, 2.3, H, wall); return
        g = max(.18, .8*D+.03); hd = min(2.6 if H < 4.2 else 3.8, H-.45)
        if kind == 'd':
            w = doorw or max(1.5, (L-2*g)*.5); s = (L-2*g-w)/2
            if g > .18: [B.box(p, q, -.05, .05, .2, H-.02, mat) for p, q in ((D*.45,g),(L-g,L-D*.45))]   # 抱框补足柱与门扇之间
            lattice(B, (g,0), (g+s,0), 0, hd, mat); lattice(B, (L-g-s,0), (L-g,0), 0, hd, mat)
            B.box(g, L-g, -.05, .05, hd, hd+.1, mat); lattice(B, (g,0), (L-g,0), hd+.1, H-.02, mat, nx=6, nz=2, skirt=0)
        else:
            s = .85; B.box(0, L, -.14, .14, 0, s, wall); B.box(0, L, -.17, .17, s, s+.06, mat)
            lattice(B, (g,0), (L-g,0), s+.06, min(hd, s+1.85), mat, nx=6, nz=5, skirt=0); t = min(hd, s+1.85)
            lattice(B, (g,0), (L-g,0), t, H-.02, mat, nx=6, nz=2, skirt=0)

def steps(B, u, v, z, w, mat='Stone', run=.35, toward=-1, rl=0.):
    """自地面上到 z 的踏步，台口在 v，向 toward 方向展开；rl>0 时两侧垂带上立栏杆。"""
    n = max(1, round(z/.15)); 
    for i in range(n-1):
        h = z*(i+1)/n; d = (n-1-i)*run; a, b = sorted((v, v+toward*d)); B.box(u-w/2, u+w/2, a, b, 0 if i == 0 else z*i/n, h, mat)
    for sg in (-1, 1):
        B.bar((u+sg*(w/2+.14), v, z-.06), (u+sg*(w/2+.14), v+toward*(n-1)*run, 0), .26, .08, mat)
        if rl: rail(B, [(u+sg*(w/2+.14), v, z), (u+sg*(w/2+.14), v+toward*(n-1)*run, .02)], h=rl, mat=mat)

def rail(B, pts, z=0, h=.9, mat='Stone', gap=1.8, solid=True):
    """望柱栏杆，pts 可带第三维标高。"""
    for k, (a, b) in enumerate(zip(pts, pts[1:])):
        L = hypot(b[0]-a[0], b[1]-a[1]); n = max(1, round(L/gap)); za = a[2] if len(a) > 2 else z; zb = b[2] if len(b) > 2 else z
        for i in range(1 if k else 0, n+1):
            t = i/n; u, v, w = a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t, za+(zb-za)*t; x, y, q, c, s = B.stack[-1]
            key = ('add' in B.__dict__, round(x+c*u-s*v, 1), round(y+s*u+c*v, 1), round(q+w, 1)); B.posts = getattr(B, 'posts', set())
            if key not in B.posts: B.posts.add(key); B.cbox(u, v, w, .16, .16, h+.2, mat)      # 两段栏杆共用转角望柱，不重复建
        B.bar((a[0],a[1],za+h-.12), (b[0],b[1],zb+h-.12), .12, .12, mat)
        if solid: B.bar((a[0],a[1],za+.06), (b[0],b[1],zb+.06), .08, h*.62, mat)

def hall(B, u, v, bays, fp, rd, bp, base, H, Rh, D=.3, roof='ying', ov=1., fr=None, bk=None, sides='s', parts=(), sidep=0., z0=0., step=True, stepw=None,
         mat='Roof', wood='Wood', wall='Wall', stone='Stone', bstep=False, plat=.6, sidew=1.2, Hf=None, bstepw=1.6):
    """通用殿堂。v 为前檐柱线；parts=[(柱缝序号, 开口宽, 开口中心比例)]；返回尺寸信息。
    sides：s 实墙、w 窗、o 敞开、D 开门，可给 (左, 右)；Hf 为前檐柱高；楼上（z0>0）柱脚不设石础。"""
    W = sum(bays); dep = fp+rd+bp; n = len(bays); xs = [-W/2]
    for b in bays: xs.append(xs[-1]+b)
    fr = fr or 'w'*(n//2)+'d'+'w'*(n-n//2-1); bk = bk or 's'*n
    with B.push(u, v, z0):
        hw = W/2+sidep
        B.box(-hw-plat, hw+plat, -plat, dep+plat, 0 if z0 == 0 else -.0, base, stone) if base > 0 else None
        if step and base > .1: steps(B, 0, -plat, base, stepw or bays[n//2])
        if bstep and base > .1: steps(B, 0, dep+plat, base, bstepw, toward=1)
        with B.push(0, 0, base):
            rows = [0.]+([fp] if fp > 0 else [])+[fp+rd]+([dep] if bp > 0 else [])
            us = ([-hw] if sidep else [])+xs+([hw] if sidep else [])
            for r in rows:
                h_ = Hf if Hf and r == 0 and fp > 0 else H
                for x in us:
                    B.cyl(x, r, 0, h_-.16-D*.3, D/2, wood, 12)
                    if z0 == 0: B.cyl(x, r, 0, .2, D*.8, stone, 12, D*.62)
                B.bar((us[0], r, h_-.64), (us[-1], r, h_-.64), .2, .5 if roof == 'xie' else .44, wood)
            for x in us:
                if Hf and fp > 0: B.bar((x, 0, Hf-.62), (x, fp, Hf-.62), .2, .3, wood); B.bar((x, fp, H-.62), (x, dep, H-.62), .2, .3, wood)
                else: B.bar((x, 0, H-.62), (x, dep, H-.62), .2, .42, wood)
            h = H-.36
            for i in range(n):
                front(B, (xs[i], fp), (xs[i+1], fp), 0, h, fr[i], wood, wall, D=D if z0 == 0 else 0.); front(B, (xs[i], fp+rd), (xs[i+1], fp+rd), 0, h, bk[i], wood, wall, D=D if z0 == 0 else 0.)
            for x, sd in zip((xs[0], xs[-1]), sides if len(sides) == 2 else sides*2):
                if sd == 'w':
                    k = max(1, round(rd/3.))
                    for j in range(k): front(B, (x, fp+rd*j/k), (x, fp+rd*(j+1)/k), 0, h, 'w', wood, wall)
                elif sd != 'o': front(B, (x, fp), (x, fp+rd), 0, h, sd, wood, wall, sidew)
            for i, w, c in parts:
                x = xs[i]; m = fp+rd*c; B.box(x-.07, x+.07, fp, m-w/2, 0, h, wood); B.box(x-.07, x+.07, m+w/2, fp+rd, 0, h, wood); B.box(x-.07, x+.07, m-w/2, m+w/2, 2.4, h, wood)
            if roof:
                with B.push(0, dep/2):
                    kw = {} if roof == 'xie' else dict(wall_hw=W/2, fill=wall if sides != 'o' else wood)
                    ROOFS[roof](B, hw, dep/2, H, Rh, ov, mat, **kw)
    return dict(hw=W/2+sidep, dep=dep, top=z0+base+H+Rh, xs=[u+x for x in xs])

def gallery(B, pts, w=1.8, base=.3, H=2.75, h=1.15, bay=2.4, mat='Roof', wood='Wood', z=None, bench=True, legs=0., roofed=True, floor='Stone', ov=.55, foot=None, step=(0,0), trim=(0.,0.), guard=0., opens=()):
    """抄手游廊/曲廊：沿折线展开，pts 可带标高。legs>0 时架空落柱；foot 为各折点柱脚标高，柱子一直落到该处（None 为不设柱）。
    step 在端头补一级踏步；trim 为屋面两端让开房屋出檐的长度；guard>0 时两侧加实心栏板护栏；
    opens=[(段序号, 柱间序号)] 处坐凳断开并设踏步，供穿行。"""
    P = [(p[0], p[1], p[2] if len(p) > 2 else 0.) for p in pts]; n = len(P); N = []
    for i in range(n):
        d = []
        for a, b in ((i-1,i),(i,i+1)):
            if a >= 0 and b < n: l = hypot(P[b][0]-P[a][0], P[b][1]-P[a][1]); d.append((-(P[b][1]-P[a][1])/l, (P[b][0]-P[a][0])/l))
        if len(d) == 1: N.append((*d[0], 1.))
        else: x, y = d[0][0]+d[1][0], d[0][1]+d[1][1]; l = hypot(x, y); x /= l; y /= l; N.append((x, y, 1/max(.35, x*d[0][0]+y*d[0][1])))
    off = lambda i, k, dz=0.: (P[i][0]+N[i][0]*N[i][2]*k, P[i][1]+N[i][1]*N[i][2]*k, P[i][2]+dz)
    lerp = lambda a, b, t: tuple(a[j]+(b[j]-a[j])*t for j in range(3)); hw = w/2
    for i in range(n-1):
        a0, a1, b0, b1 = off(i,-hw-.2), off(i,hw+.2), off(i+1,-hw-.2), off(i+1,hw+.2); fly = legs or foot
        vs = [(*p[:2], p[2]+base-.25 if fly else -.05) for p in (a0,b0,b1,a1)] + [(*p[:2], p[2]+base) for p in (a0,b0,b1,a1)]
        B.add(vs, [(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)], floor)
        L = hypot(P[i+1][0]-P[i][0], P[i+1][1]-P[i][1]); k = max(1, round(L/bay))
        for sg in (-1, 1):
            p, q = off(i, sg*hw), off(i+1, sg*hw)
            for j in range(k+1):
                c = lerp(p, q, j/k)
                if foot and foot[i] is not None and foot[i+1] is not None and (j < k or i == n-2 or foot[i+2] is None): B.cyl(c[0], c[1], foot[i]+(foot[i+1]-foot[i])*j/k-.03, c[2]+base-.2, .13, wood, 10)
                if j == k and i < n-2: continue
                if legs: B.cyl(c[0], c[1], c[2]+base-legs, c[2]+base-.2, .16, 'Stone', 8)
                B.cyl(c[0], c[1], c[2]+base, c[2]+base+(H-.16 if roofed else .95), .1 if roofed else .06, wood, 8)
            if roofed: B.bar((*p[:2], p[2]+base+H-.45), (*q[:2], q[2]+base+H-.45), .12, .25, wood); B.bar((*p[:2], p[2]+base+H-.72), (*q[:2], q[2]+base+H-.72), .05, .28, wood)
            if guard: B.bar((*p[:2], p[2]+base+.04), (*q[:2], q[2]+base+.04), .06, guard*.7, wood); B.bar((*p[:2], p[2]+base+guard-.08), (*q[:2], q[2]+base+guard-.08), .1, .08, wood)
            elif bench:
                o = sorted(j for i_, j in opens if i_ == i); cut = [0]+[c for j in o for c in (j/k, (j+1)/k)]+[1]
                for s_, t_ in zip(cut[::2], cut[1::2]):
                    if t_-s_ > 1e-6: a_, b_ = lerp(p, q, s_), lerp(p, q, t_); B.bar((*a_[:2], a_[2]+base+.4), (*b_[:2], b_[2]+base+.4), .32, .06, wood); B.bar((*a_[:2], a_[2]+base+.8), (*b_[:2], b_[2]+base+.8), .07, .07, wood)
                for j in o: a_, b_ = (lerp(off(i, sg*(hw+.37)), off(i+1, sg*(hw+.37)), (j+d)/k) for d in (.08,.92)); B.bar((*a_[:2], -.05), (*b_[:2], -.05), .35, .05+base/2, floor)
        if roofed:
            R = []
            for t, o in ((i, i+1), (i+1, i)):
                c_ = trim[0] if t == 0 else trim[1] if t == n-1 else 0.; c_ /= hypot(P[t][0]-P[o][0], P[t][1]-P[o][1])
                R.append([lerp(off(t, kk, base+H+zz), off(o, kk, base+H+zz), c_) for kk, zz in ((hw+ov,-.3),(hw,0),(hw*.55,h*.62),(hw*.22,h*.95),(0,h),(-hw*.22,h*.95),(-hw*.55,h*.62),(-hw,0),(-hw-ov,-.3))])
            B.sheet(R, .14, mat)
    for s_, a, b in ((step[0], 0, 1), (step[1], -1, -2)):  # 端头踏步
        if s_: l = hypot(P[a][0]-P[b][0], P[a][1]-P[b][1]); B.bar((P[a][0],P[a][1],-.05), (P[a][0]+(P[a][0]-P[b][0])/l*.35, P[a][1]+(P[a][1]-P[b][1])/l*.35, -.05), w+.4, .05+base/2, floor)

def wallrun(B, pts, h=3., t=.45, gaps=(), mat='Wall', base=1.0, cap='Roof', closed=False, capw=.5, stone='Stone'):
    """院墙：石裙 + 粉墙 + 瓦顶。gaps=[(段序号, 距起点中心, 宽)]；点可带标高。"""
    Q = list(pts)+([pts[0]] if closed else [])
    for i, (a, b) in enumerate(zip(Q, Q[1:])):
        L = hypot(b[0]-a[0], b[1]-a[1]); za = a[2] if len(a) > 2 else 0.; zb = b[2] if len(b) > 2 else 0.; c = 0.; seg = []
        for _, m, w in sorted(g for g in gaps if g[0] == i): seg.append((c, m-w/2)); c = m+w/2
        seg.append((c, L)); P = lambda s_, z: (a[0]+(b[0]-a[0])*s_/L, a[1]+(b[1]-a[1])*s_/L, za+(zb-za)*s_/L+z)
        for s0, s1 in seg:
            if s1-s0 < .02: continue
            if base: B.bar(P(s0,-.4), P(s1,-.4), t+.1, base+.4, stone)
            B.bar(P(s0,base), P(s1,base), t, h-base, mat)
            if cap: B.bar(P(s0,h), P(s1,h), t+capw, .12, cap); B.bar(P(s0,h+.12), P(s1,h+.12), t+.1, .18, cap); B.bar(P(s0,h+.3), P(s1,h+.3), .2, .12, cap)

def rect(w, d, v=0): return [(-w/2,v),(w/2,v),(w/2,v+d),(-w/2,v+d)]

def yard(B, w, d, h=3., gate=2., back=None, mat='Wall', t=.45, cap='Roof', base=1., gateroof=True, side=(), v=0.):
    """带门的院落围墙；前门在 (0,v)，back=(u, 宽) 为后门，side=[(1 或 3, 距起点, 宽)]。"""
    g = [(0, w/2, gate)]+([(2, w/2-back[0], back[1])] if back else [])+list(side)
    wallrun(B, rect(w, d, v), h, t, g, mat, base, cap, closed=True)
    if gateroof:                                         # 随墙门楼
        with B.push(0, v):
            for sg in (-1, 1): B.cbox(sg*(gate/2+.25), 0, 0, .5, 1.1, h+.2, mat)
            B.box(-gate/2, gate/2, -.3, .3, 2.5, h+.2, 'Wood'); 
            with B.push(0, 0): roof_gable(B, gate/2+.5, .55, h+.2, 1.0, .45, cap or 'Roof', kind='ying', fill=mat)

def slab(B, u0, u1, v0, v1, z, th, mat, hole=None):
    if not hole: B.box(u0,u1,v0,v1,z-th,z,mat); return
    a,b,c,d = hole; B.box(u0,a,v0,v1,z-th,z,mat); B.box(b,u1,v0,v1,z-th,z,mat); B.box(a,b,v0,c,z-th,z,mat); B.box(a,b,d,v1,z-th,z,mat)

def stair2(B, u0, v0, w, L, z0, z1, mat='Wood', rmat=None, wallside=True):
    """双跑楼梯：第一跑沿 +v，平台，第二跑沿 -v 回到 v0。占地 2w × (L+w)。梯段、平台与上层洞口都带立柱栏杆。
    wallside=True 表示第一跑外侧贴墙，不另设栏杆。"""
    zm = (z0+z1)/2; n = max(2, round((zm-z0)/.18)); rm = rmat or mat; e = .05
    for k, (u, a, sgn, zs) in enumerate(((u0, v0, 1, z0), (u0+w, v0+L, -1, zm))):
        for i in range(n):
            p, q = sorted((a+sgn*L*i/n, a+sgn*L*(i+1)/n)); z = zs+(zm-z0)*(i+1)/n; B.box(u, u+w-.04, p, q, max(z0, z-.34), z, mat)
    B.box(u0, u0+2*w, v0+L, v0+L+w, zm-.15, zm, mat); r = lambda P, **k: rail(B, P, mat=rm, gap=1.2, **k)
    r([(u0+w-e,v0+.1,z0+.15),(u0+w-e,v0+L,zm)]); r([(u0+w+e-.02,v0+L,zm+.1),(u0+w+e-.02,v0+.1,z1)]); r([(u0+2*w-e,v0+L+w-.1,zm),(u0+2*w-e,v0+L,zm),(u0+2*w-e,v0+.1,z1)])
    if not wallside: r([(u0+e,v0+.1,z0+.15),(u0+e,v0+L,zm),(u0+e,v0+L+w-.1,zm),(u0+2*w-e,v0+L+w-.1,zm)])
    # 上层洞口：第一跑一侧与两条长边
    t = .07; r([(u0+2*w+t,v0,z1),(u0+2*w+t,v0+L+w+t,z1)]+([(u0-t,v0+L+w+t,z1)] if not wallside else [])); r([(u0+w,v0-t,z1),(u0+(0 if wallside else -t),v0-t,z1)]+([(u0-t,v0+L+w+t,z1)] if not wallside else []))

def arch_bridge(B, L, W, spans, rise, mat='Stone', z0=0., end=None, rh=.9, flat=0., railm=None, th=.3, waist=None, wood=False):
    """沿 v 方向的拱桥，中心在原点。spans=[(中心, 净跨, 拱顶净高)]；rise 为桥面中点标高，end 为桥头标高，z0 为水面。"""
    end = rise*.35 if end is None else end; N = 64
    def deck(t):
        d = abs(t); return rise if d <= flat/2 else end+(rise-end)*(cos(pi*(d-flat/2)/(L/2-flat/2))+1)/2
    def under(t):
        for c, s, h in spans:
            x = (t-c)/(s/2)
            if abs(x) < 1: return z0+max(-1.6, h*(1-abs(x)**2.4)**.5)
        return z0-1.6
    wd = lambda t: W if waist is None else waist+(W-waist)*min(1, abs(t)/(L/2))**1.5
    ts = sorted({-L/2+L*i/N for i in range(N+1)} | {c+sg*(s/2)*k for c, s, h in spans for sg in (-1,1) for k in (1., .999, .97, .9)}); ts = [t for t in ts if abs(t) <= L/2]
    vs = []; 
    for t in ts:
        u_ = min(under(t), deck(t)-th) if spans else deck(t)-th; w = wd(t)/2; vs += [(-w,t,u_),(w,t,u_),(w,t,deck(t)),(-w,t,deck(t))]
    fs = [(3,2,1,0)] + [tuple(4*i+k for k in q) for i in range(len(ts)-1) for q in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]; k = 4*(len(ts)-1); fs.append((k,k+1,k+2,k+3)); B.add(vs, fs, mat)
    m = max(4, round(L/1.8))
    if rh:
        for sg in (-1, 1): rail(B, [(sg*(wd(t)/2-.12), t, deck(t)) for t in [-L/2+L*i/m for i in range(m+1)]], h=rh, mat=railm or mat, gap=9)
    return deck

def zigzag(B, pts, w, z, mat, legs=1.8, railm=None, rh=.8, th=.18):
    """平贴水面的折桥/栈桥：桥面顶 z，水面下落柱 legs。"""
    gallery(B, [(p[0],p[1],z-.25) for p in pts], w, .25, roofed=False, bench=True, legs=legs, wood=railm or mat, floor=mat, bay=2.)

def person(B, u, v, z=0.):
    """1.75 m 人尺参照。"""
    B.cyl(u, v, z, z+1.45, .2, 'Human', 10, .16); B.rock((u, v, z+1.61), (.12,.12,.15), 1, 'Human', sub=1, rough=0)
