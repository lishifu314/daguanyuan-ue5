"""21 处院落白模。局部坐标：原点为院门中点（水景节点为锚点中心），v 向北入院。数值取自第二册各节。"""
from arch import *
import random
STAIRS = []                                              # 楼梯登记，供自检走查：(部件, 坐标系, 参数, 是否镜像)
class Mirror:
    """u 轴镜像：给构件的顶点取反。"""
    def __init__(s, B): s.B = B
    def __enter__(s): s.add = s.B.add; s.B.add = lambda vs, fs, mat: s.add([(-p[0],*p[1:]) for p in vs], fs, mat)
    def __exit__(s, *a): del s.B.add
PL = []                                                  # 植物实例：(种类, u, v, z, 尺度) 局部坐标
def plant(B, k, u, v, s=1., z=0.):
    x, y, w, c, n = B.stack[-1]; PL.append((k, x+c*u-n*v, y+n*u+c*v, w+z, s))
def scatter(B, k, n, u0, u1, v0, v1, seed, s=(.85,1.2), avoid=()):
    R = random.Random(seed); i = t = 0
    while i < n and t < n*30:
        t += 1; u, v = R.uniform(u0,u1), R.uniform(v0,v1)
        if any(a-.3 < u < b+.3 and c-.3 < v < d+.3 for a,b,c,d in avoid): continue
        plant(B, k, u, v, R.uniform(*s)); i += 1

def s01(B):                                              # 正门 + 翠嶂；v=0 为前檐柱线
    hall(B, 0, 0, [3.4,3.8,4.6,3.8,3.4], 1.6, 4.4, 1.6, .6, 3.6, 3.25, .34, 'ying', 1.1, fr='wdddw', bk='sdddw', parts=[(1,1.1,.5),(4,1.1,.5)], bstep=True, stepw=11., bstepw=9.)
    wallrun(B, [(-28,0),(-10.4,0)], 3.6, .45, base=1.2); wallrun(B, [(10.4,0),(28,0)], 3.6, .45, base=1.2)
    for sg in (-1,1): B.cbox(sg*1.5, 1.02, .6, .42, .8, 1.1, 'Stone')
    v0 = 7.6+14.; c = lambda v: 2.6*sin(2*pi*(v-v0)/14.) if v0 < v < v0+14 else 0.
    def keep(u, v, z):                                   # 洞宽 2.4、净高 3.4 的曲折石洞
        if v0-4 < v < v0+18 and z < 3.75:
            k = c(v); lim = 1.34 if z < 2.5 else max(.5, 1.34*(1-((z-2.5)/1.3)**2)**.5 if z < 3.75 else .5)
            if abs(u-k) < lim: u = k+(lim if u >= k else -lim)
        return u, v, z
    def cut(t):
        a, v, z = (sum(p[i] for p in t)/3 for i in range(3)); k = c(v)
        return v0-4 < v < v0+18 and min(p[2] for p in t) < 3.6 and (abs(a-k) < 1.15 or min(p[0]-c(p[1]) for p in t) < -.3 and max(p[0]-c(p[1]) for p in t) > .3)
    R = random.Random(3)
    for i in range(46):
        u = -19.2+38.4*(i%23)/22+R.uniform(-.5,.5); row = i//23; v = v0+(3.6 if row == 0 else 10.2)+R.uniform(-1,1); e = 1-abs(u)/21; h = 4.6+4.0*e**.5+R.uniform(-.6,.6)
        if abs(u-c(v)) < 3.3: u = c(v)+(3.6 if u > c(v) else -3.6)
        B.rock((u, v, h*.36), (2.5, 3.3, h*.66), i, 'Rock', keep, cut=cut)
    for i, (u, v) in enumerate([(-1.5,2.5),(1.5,2.3),(0,5.5),(2,7),(-2,7.5),(0,9),(-1.8,11.4),(1.6,11.6)]): B.rock((u, v0+v, 5.95), (3.2,2.6,2.15), 60+i, 'Rock', keep, cut=cut)
    B.rock((.6, v0+7, 7.3), (4.2,3.2,2.35), 77, 'Rock', keep, rough=.25, cut=cut)
    for sg in (-1,1):                                    # 洞壁补石
        for i in range(8): vv = v0+.6+i*1.85; B.rock((c(vv)+sg*2.5, vv, 1.6), (1.3,1.4,2.6), 90+i+10*sg, 'Rock', keep, rough=.22, cut=cut)
    for i in range(14): B.rock((R.uniform(-22,22), v0+R.choice((-1.6,15.4))+R.uniform(-.8,.8), .3), (1.1,.9,.9), 120+i, 'Rock', keep, cut=cut) if i not in () and abs((R.random()-.5)) >= 0 and i%7 != 3 else None
    B.box(2.1, 3.7, v0-1.15, v0-.55, 2.2, 4.6, 'Stone')                         # 镜面白石
    B.sheet([[(c(v0-1+i*.8)-1.1, v0-1+i*.8, .06) for i in range(21)][::-1], [(c(v0-1+i*.8)+1.1, v0-1+i*.8, .06) for i in range(21)][::-1]], .2, 'Path')
    person(B, 1.2, -4); scatter(B, 'pine', 6, -25,-12,9,19,4); scatter(B, 'pine', 6, 12,25,9,19,5)

def s02(B):                                              # z=0 为常水位
    spans = [(0,6.4,2.6),(-7.1,3.8,1.9),(7.1,3.8,1.9)]
    arch_bridge(B, 22., 4.6, spans, 2.9, 'Stone', 0., 1.05, .9, 6.6)
    B.box(-3.2,3.2,-3.2,3.2,2.62,2.92,'Stone')
    for v in (-3.9,3.9):
        for u in (-2.3,2.3): B.cbox(u, v, .4, .6, .65, .85, 'Stone')
    with B.push(0,0,2.9):
        for u in (-2.3,2.3):
            for v in (-2.3,2.3): B.cyl(u,v,0,3.3,.14,'Wood'); 
            for v in (-.8,.8): B.cyl(u,v,0,3.3,.07,'Wood',8)
            rail(B, [(u,-2.3),(u,2.3)], h=.8, mat='Wood'); B.cbox(u*.9, 0, .4, .4, 3.6, .06, 'Wood'); B.bar((u,-2.3,2.95),(u,2.3,2.95),.16,.34,'Wood')
        for v in (-2.3,2.3): B.bar((-2.3,v,2.95),(2.3,v,2.95),.16,.34,'Wood')
        roof_pyramid(B, 2.3, 3.3, 3.0, 1.2, 'Roof', 4); B.cyl(0,0,0,.78,.3,'Stone',12,.55); person(B, 1.2, -1.2)
    for sg in (-1,1):
        for w in (-1,1): rail(B, [(w*2.9, sg*11.2, .95),(w*8, sg*11.6, .95),(w*13.5, sg*10.6, .95)], h=.9)
    for sg in (-1,1): B.box(-2.2,2.2,*sorted((sg*10.85,sg*13.2)),.6,1.06,'Path')      # 桥头接路
    for u in (-12,-8,8,12): plant(B,'willow',u,13.,1.,.9); plant(B,'willow',u,-13.,1.,.9)

def infill(B, hw, v0, v1, z0, z1, mat):
    """檐下垫板：沿柱网一圈封住梁与屋面之间的空隙。"""
    for v in (v0, v1): B.box(-hw, hw, v-.05, v+.05, z0, z1, mat)
    for u in (-hw, hw): B.box(u-.05, u+.05, v0, v1, z0, z1, mat)

def _storey2(B, bays, f, r, b, base, H1, tie, H2, Rh, D, ov, mat, fr=None, bk=None, wood='Wood', wall='Wall', flip=False, door=None):
    """两层楼阁：下层 + 腰檐 + 平坐 + 上层歇山。v=0 为前檐柱线。返回上层楼面标高。
    楼梯在左梢间（flip 时在右），上下口前各留 1.1 m 歇脚平台；door=-1/1 表示该侧山墙上下层开门接复道。"""
    W_ = sum(bays); dep = f+r+b; n = len(bays); sd = lambda k: ''.join('D' if door == q else k for q in (-1,1)); m = -1 if flip else 1
    parts = [(1,1.4,(.8 if not flip else 1.98)/r),(n-1,1.4,(.8 if flip else 1.98)/r)]
    hall(B, 0, 0, bays, f, r, b, base, H1, 1., D, None, ov, fr=fr or 'd'*n, bk=bk or 'w'*(n//2)+'d'+'w'*(n//2), parts=parts, bstep=True, wood=wood, wall=wall, sides=sd('s'), sidew=1.8)
    z = base+H1+tie; hw = W_/2; w = min(1.35, (bays[0]-.5)/2); v0 = f+1.1; L = r-1.1-w-.17; u0 = -hw+.14
    with B.push(0, dep/2): roof_skirt(B, hw, dep/2, hw-.1, dep/2-.1, base+H1, tie*.8, ov, mat)
    infill(B, hw, 0, dep, base+H1-.5, base+H1+tie*.8-.3, wood)
    hole = (u0, u0+2*w, v0, v0+L+w); slab(B, -hw-.5, hw+.5, -.5, dep+.5, z, .3, 'Floor', hole if not flip else (-hole[1], -hole[0], v0, v0+L+w)); STAIRS.append((B.name, B.stack[-1], (u0,v0,w,L,base,z), flip))
    if flip:
        with Mirror(B): stair2(B, u0, v0, w, L, base, z, rmat=wood)
    else: stair2(B, u0, v0, w, L, base, z, rmat=wood)
    a, c = -hw-.4, dep+.4; y = f+r/2; ring = [(hw+.4,y),(hw+.4,c),(a,c),(a,y),(a,-.4),(hw+.4,-.4),(hw+.4,y)]   # 平坐四面栏杆，接复道处留口
    if door is None: rail(B, [(hw+.4,c),(a,c),(a,-.4),(hw+.4,-.4),(hw+.4,c)], z, mat=wood)
    else: q = [(door*(hw+.4),y+1.3),(door*(hw+.4),c),(-door*(hw+.4),c),(-door*(hw+.4),-.4),(door*(hw+.4),-.4),(door*(hw+.4),y-1.3)]; rail(B, q, z, mat=wood)
    hall(B, 0, 0, bays, f, r, b, 0, H2, Rh, D*.85, 'xie', ov, fr='d'*n, bk='w'*n, sides=sd('w'), sidew=1.8, z0=z, mat=mat, step=False, parts=parts, wood=wood, wall=wall)
    return z

def s03(B):                                              # 院坪 z=0（世界 +1.5）；南北进深 98
    with B.push(0, 5):                                   # 玉石牌坊
        for u, h in ((-5.8,7.2),(-2.6,8.6),(2.6,8.6),(5.8,7.2)):
            B.cbox(u,0,0,.62,.62,h,'Marble'); B.cbox(u,0,0,1.0,2.2,1.0,'Marble')
            for s in (-1,1): B.cyl(u,s*.85,.9,1.0,.42,'Marble',14); B.cbox(u,s*.75,1.,.3,.55,.95,'Marble')
        for a, b, z, t in ((-2.6,2.6,5.2,8.6),(-5.8,-2.6,4.3,7.2),(2.6,5.8,4.3,7.2)):
            B.box(a,b,-.26,.26,z,z+.7,'Marble'); B.box(a,b,-.14,.14,z+.7,z+1.3,'Marble'); B.box(a,b,-.26,.26,z+1.3,z+1.9,'Marble')
            with B.push((a+b)/2,0): roof_hipgable(B,(b-a)/2+.1,.45,t,1.35 if t < 8 else 2.2,.75,'Marble','Marble')
        B.box(-.68,.68,-.34,.34,7.2,8.5,'Marble')
        for u in (-4.2,4.2):
            pass
    B.box(-27,27,8,34,-.3,.05,'Path')                    # 前广场 54×26
    wallrun(B, [(-7.6,5),(-46,5),(-46,98),(46,98),(46,5),(7.6,5)], 4.2, .6, [(2,46,3.2),(1,30,2.2),(3,63,2.2)], 'Palace', 1.0)
    B.box(-1.6,1.6,97.6,98.4,3.,4.2,'Palace')
    mv = 60.; B.box(-18,18,mv-22,mv,0,1.35,'Marble'); B.box(-17.88,17.88,mv-21.88,mv,1.35,1.8,'Marble'); B.box(-17.6,17.6,mv-1,mv+19.2,0,2.4,'Marble')
    steps(B, 0, mv-21.88, 1.8, 5.2, 'Marble', rl=.95); [steps(B, s*9.5, mv-21.88, 1.8, 3., 'Marble', rl=.95) for s in (-1,1)]; steps(B, 0, mv+19.2, 2.4, 4., 'Marble', toward=1, rl=.95)
    with B.push(0,0,1.8): steps(B, 0, mv-1, .6, 8., 'Marble')
    for a, b in ((-17.7,-11.15),(-7.85,-2.75),(2.75,7.85),(11.15,17.7)): rail(B, [(a,mv-21.7),(b,mv-21.7)], 1.8, .95, 'Marble')
    for s in (-1,1):
        rail(B, [(s*17.7,mv-21.7),(s*17.7,mv-1.15)], 1.8, .95, 'Marble')
        for v in (-18,-13,-8): B.cyl(s*14,mv+v,1.8,3.15,.3,'Stone',12,.55)
        B.cyl(s*6,mv-5,1.8,3.7,.25,'Stone',10,.12)
    for s in (-1,1): rail(B, [(s*17.45,mv-.85),(s*17.45,mv+7.55)], 2.4, .95, 'Marble'); rail(B, [(s*17.45,mv+10.45),(s*17.45,mv+19.05),(s*2.3,mv+19.05)], 2.4, .95, 'Marble')
    bays = [3.8,4.2,4.8,6.0,4.8,4.2,3.8]; BZ = 2.4       # 顾恩思义殿
    with B.push(0, mv):
        hall(B,0,0,bays,2.4,13.2,2.4,BZ,5.4,1,.62,None,fr='wddDddw'.replace('D','d'),bk='sswdwss',parts=[(6,1.8,.3)],step=False,wall='Palace',wood='Lacquer',stone='Marble',plat=.2)
        for x in (-7.8,-3,3,7.8):
            for r in (6.0,12.0): B.cyl(x,r,BZ,BZ+5.4,.33,'Lacquer',14)
        n = 40
        for v in (0,18.):
            for i in range(n+1): B.cbox(-15.8+31.6*i/n, v, BZ+5.4, .42, .9, .95, 'Lacquer')
        for u in (-15.8,15.8):
            for i in range(1,16): B.cbox(u, 18.*i/16, BZ+5.4, .9, .42, .95, 'Lacquer')
        Z2 = BZ+5.4+1.1+1.2; infill(B,15.8,0,18,BZ+4.95,BZ+6.65,'Palace'); infill(B,14.4,1.8,16.2,Z2+3.95,Z2+5.2,'Palace')
        with B.push(0,9): roof_skirt(B,15.8,9,14.6,7.9,BZ+6.5,1.0,1.6,'Glaze')
        slab(B,-15.,15.,.6,17.4,Z2,.35,'Floor',(-11.85,-8.85,4.4,12.2)); stair2(B,-11.85,4.4,1.5,6.3,BZ,Z2,rmat='Lacquer',wallside=False); STAIRS.append((B.name,B.stack[-1],(-11.85,4.4,1.5,6.3,BZ,Z2),False))
        for a, b in ((.75,7.6),(17.25,10.4)): rail(B,[(14.9,b),(14.9,a),(-14.9,a),(-14.9,b)],Z2,mat='Lacquer')
        hall(B,0,1.8,[3.0,4.0,4.6,5.6,4.6,4.0,3.0][0:7],1.2,12.,1.2,0,4.4,1,.5,None,fr='ddddddd',bk='wwwdwww',sides='D',sidew=1.8,z0=Z2,step=False,wood='Lacquer',wall='Palace')
        for v in (1.8,16.2):
            for i in range(n-3): B.cbox(-14.4+28.8*i/(n-4), v, Z2+4.4, .4, .8, .42, 'Lacquer')
        with B.push(0,9): roof_hipgable(B,14.4,7.2,Z2+4.4+.95,6.35,1.5,'Glaze','Palace')
    for s in (-1,1):                                     # 缀锦阁（东）/ 含芳阁（西），正面朝中庭，楼梯在南梢间，北山墙接复道
        with B.push(s*23.4, 36., 0, -90*s):
            zu = _storey2(B,[3.2,3.6,4.4,3.6,3.2],1.8,6.6,1.8,1.05,3.9,1.1,3.3,3.2,.4,1.2,'Glaze',wood='Lacquer',wall='Palace',flip=s > 0,door=-s)
            e = 9.48; f = 10.68; rail(B,[(-s*e,6.4),(-s*e,f),(-1.1,f)] if s > 0 else [(e,6.4),(e,f),(1.1,f)],1.05,.9,'Marble'); rail(B,[(s*1.1,f),(s*e,f),(s*e,-.48),(s*2.5,-.48)],1.05,.9,'Marble'); rail(B,[(-s*2.5,-.48),(-s*e,-.48),(-s*e,3.8)],1.05,.9,'Marble')
        X = s*28.5; zf = lambda d: zu+(Z2-zu)*d/36.1     # 复道轴线：出北山墙向北，折向正楼山墙
        gallery(B,[(X,45.55,.75),(X,69,1.65),(s*17.55,69,2.1)],2.4,.3,roofed=False,wood='Lacquer',guard=.95)
        gallery(B,[(X,45.45,zu-.3),(X,46.9,zu-.3)],2.4,.3,roofed=False,wood='Lacquer',floor='Floor',guard=.95,legs=.3)
        gallery(B,[(X,46.9,zu-.3),(X,69,zf(22.1)-.3),(s*18.1,69,zf(32.5)-.3),(s*14.95,69,Z2-.3)],2.4,.3,2.7,1.1,wood='Lacquer',mat='Glaze',floor='Floor',guard=.95,foot=[1.09,1.94,2.37,None])
    for s in (-1,1):
        for u, v in ((31,12),(31,20),(40,30),(40,41),(40,54)): plant(B,'pine',s*u,v,1.1)
        for v in (84,91): plant(B,'pine',s*20,v,1.2); plant(B,'tree',s*36,v,1.)
    person(B,2,mv-25); person(B,1.5,mv-10,1.8)

def s04(B):
    yard(B,44,42,3.4,3.2,(0,2.2)); mv = 20.
    B.box(-13,13,mv-12.6,mv-.6,0,1.05,'Marble'); steps(B,0,mv-12.6,1.05,4.4,'Marble')
    for s in (-1,1): rail(B,[(s*2.6,mv-12.3),(s*12.7,mv-12.3),(s*12.7,mv-.75),(s*10.88,mv-.75),(s*10.88,mv+11.88),(s*1.1,mv+11.88)],1.05,.9,'Marble')
    hall(B,0,mv,[3.6,4.2,5.2,4.2,3.6],2.,7.4,2.,1.05,4.4,6.15,.44,'xie',1.3,fr='wdddw',bk='ssDss',parts=[(1,1.6,.4),(4,1.6,.4)],step=False,bstep=True,stone='Marble')
    for s in (-1,1):
        with B.push(s*15.1,13.,0,-90*s): hall(B,0,0,[3.2,3.8,3.2],1.4,4.6,0,.45,3.2,2.5,.28,'ying',.9)
    for s in (-1,1): plant(B,'tree',s*17,4,1.1); plant(B,'tree',s*17,36,1.1); plant(B,'pine',s*10,3.5)
    person(B,1,5)

def s05(B):
    yard(B,32,38,3.,2.,None); mv = 20.7                  # 前院 19.5，正房，后院 9
    hall(B,0,mv,[3.6,4.,3.6],1.6,5.2,0,.45,3.2,2.6,.28,'juan',1.,fr='wdw',bk='Dss',parts=[(1,1.4,.5),(2,1.4,.5)])
    B.box(-5.05,-3.85,mv+7.4,mv+7.75,0,.3,'Stone')
    hall(B,8.,31.6,[3.4,3.4],.8,3.8,0,.3,2.8,1.9,.2,'ying',.5,fr='dd',bk='ss',parts=[(1,1.1,.5)])
    for s in (-1,1): gallery(B,[(s*2.2,1.7),(s*14.6,1.7),(s*14.6,11),(s*12.6,14.5),(s*12.6,mv+.8),(s*6.2,mv+.8,.15)],1.8,.3,2.75,step=(1,0))
    for i in range(7): a, b = i*2.3+2.6, (i+1)*2.3+2.6; f = lambda v: .9*sin((v-2)*.35)*(1 if v < 17.5 else 0); B.bar((f(a),a,-.1),(f(b),b,-.1),1.4,.15,'Path')
    D = [(-9.8,38),(-9.8,20.),(-9.8,18.3),(-5,16),(-4.2,8),(-7.5,3.2),(-7.5,0)]   # 尺许石沟
    for a, b in zip(D, D[1:]):
        L = hypot(b[0]-a[0],b[1]-a[1]); nx, ny = (b[1]-a[1])/L*.235, -(b[0]-a[0])/L*.235
        B.bar((*a,.0),(*b,.0),.35,.03,'Water'); [B.bar((a[0]+k*nx,a[1]+k*ny,-.05),(b[0]+k*nx,b[1]+k*ny,-.05),.12,.14,'Stone') for k in (-1,1)]
    av = [(-1.9,1.9,0,20),(-16,-10.5,0,38),(10.5,16,0,38),(-10.4,-3.6,15,19.5),(-5.,-3.6,7,16),(-8,-4,2.5,8)]
    scatter(B,'bamboo',74,-11.5,11.5,3.2,18.6,11,(.8,1.15),av)
    plant(B,'blossom',-4,33,1.35); [plant(B,'banana',u,v) for u, v in ((-11.5,31),(-10,34.5),(2.2,31.5),(-12.5,35.5))]
    person(B,.7,11)

def s06(B):                                              # 南半为田园，北半为内院
    w = 42.; v0 = 22.
    wallrun(B,rect(w,28,v0),1.8,.4,[(0,w/2,2.2)],'Earth',.35,'Thatch',closed=True,capw=.45)
    mv = v0+15.; hall(B,0,mv,[3.,3.4,4.2,3.4,3.],1.4,5.8,0,.35,2.95,3.3,.26,'thatch',.95,fr='wwdww',parts=[(1,1.2,.4),(2,1.3,.4),(3,1.3,.4),(4,1.2,.4)],mat='Thatch',wall='Earth')
    with B.push(13.5,v0+7):
        B.box(-2.4,2.4,-2.4,2.4,0,.3,'Stone'); [B.cyl(a*2.1,b*2.1,.3,3.,.12,'Wood') for a in (-1,1) for b in (-1,1)]; roof_pyramid(B,2.1,3.,2.3,.8,'Thatch',4)
    for s in (-1,1): B.cbox(s*.97,v0,0,.22,.22,2.3,'Wood')
    B.cbox(0,v0,2.3,2.12,.2,.18,'Wood'); B.cyl(3.4,v0-1.2,0,6.2,.06,'Wood',8); B.box(3.45,4.0,v0-1.22,v0-1.18,4.7,5.9,'Cloth')
    B.cyl(-14,v0+5,0,.9,.58,'Stone',18); B.cbox(-10.5,v0+4,0,1.8,.65,.75,'Stone')
    for s in (-1,1): wallrun(B,[(s*1.2+2*sin(k*.7)+ (s*.4),v0-1-k*2.) for k in range(0,10)],1.2,.35,mat='Hedge',base=0,cap=None)
    with B.push(-22,9):                                  # 土井、辘轳、桔槔
        B.cyl(0,0,0,.35,1.2,'Stone',18); B.cyl(0,0,.35,.8,.62,'Stone',18,.58); B.cyl(0,0,.8,.81,.5,'Water',16)
        for s in (-1,1): B.cbox(s*.8,0,.35,.14,.14,1.3,'Wood')
        B.bar((-.9,0,1.5),(.9,0,1.5),.18,.18,'Wood'); B.cyl(2.6,0,0,2.6,.12,'Wood',8); B.bar((.2,0,3.3),(4.7,0,1.7),.12,.12,'Wood'); B.cyl(4.6,0,1.2,1.75,.3,'Rock',8); B.cyl(.2,0,1.,3.35,.02,'Wood',6)
    for i in range(8):                                   # 八畦 3.2×6.5
        u = 6.+(i%4)*3.8 if i < 99 else 0; v = 2.+(i//4)*7.3; B.box(u,u+3.2,v,v+6.5,0,.22,'Soil'); [plant(B,'crop',u+.5+a*.73,v+.6+b*1.05,1.,.2) for a in range(4) for b in range(6)]
    for i in range(4): u = -17.5+i*3.8; B.box(u,u+3.2,12.5,19.,0,.22,'Soil'); [plant(B,'crop',u+.5+a*.73,13.1+b*1.05,1.,.2) for a in range(4) for b in range(6)]
    scatter(B,'apricot',58,-28,28,22,51.5,21,(.8,1.25),[(-11,11,v0,v0+23),(-21.5,-20.5,0,60),(20.5,21.5,0,60),(10,17,v0+3,v0+11),(-16,-8,v0,v0+8),(-22,22,49.,51.),(-22,22,21.,23.),(-11,11,44.,47.)]); scatter(B,'apricot',12,-28,-3,1,8,22,(.8,1.2),[(-26,-16,5,13)])
    person(B,1.6,v0-3)

def s07(B):
    yard(B,36,42,3.,2.2,None); R = random.Random(8)
    for i in range(15):                                  # 插天玲珑石 12×5.5×7.2，遮住正房
        u = -5.2+10.4*(i%5)/4; v = 4.9+2.2*(i//5)*.9; h = (7.2 if i%5 in (1,2,3) else 6.2)*(1 if i//5 == 1 else .82); B.rock((u,v,h*.42),(1.6,1.45,h*.5),200+i,'Rock',rough=.45)
    for i in range(16): a = pi*i/15; B.rock((8.3*cos(a),7.5+4.6*sin(a)*(1 if i%2 else .5),.7),(1.1,.9,1.1+.7*R.random()),230+i,'Rock')
    B.box(-9,9,14.5,24.5,-.1,.05,'Path'); mv = 27.2
    hall(B,0,mv,[2.6,3.2,3.8,3.2,2.6],2.2,5.8,1.6,.45,3.2,2.3,.28,None,fr='wwdww',bk='swdws',parts=[(1,1.1,.5),(2,1.3,.5),(3,1.3,.5),(4,1.1,.5)],sidep=1.6,wood='GreenWood',bstep=True,Hf=2.9)
    with B.push(0,mv,.45):                               # 勾连搭：前卷棚 + 主卷棚
        with B.push(0,1.1): roof_gable(B,9.3,1.1,2.9,1.05,.95,'Roof',kind='juan',fill='Wall',wall_hw=7.9)
        with B.push(0,5.9): roof_gable(B,9.3,3.7,3.2,2.3,.35,'Roof',kind='juan',fill='Wall',wall_hw=7.9)
    for s in (-1,1): gallery(B,[(s*2.4,1.8),(s*16.6,1.8),(s*16.6,mv+1.1),(s*10.1,mv+1.1,.15)],1.8,.3,2.7,wood='GreenWood',step=(1,0))
    scatter(B,'vine',46,-12,12,3.5,26,31,(.7,1.3),[(-1.5,1.5,0,3)]); person(B,.8,1.0)

def s08(B):
    with B.push(0,0): wallrun(B,rect(34,30),1.1,.14,[(0,17,2.6),(2,17,2.4)],'Wood',0,None,closed=True)
    hall(B,0,15,[3.4,4.2,3.4],1.4,5.,0,.4,3.1,2.3,.26,'xie',1.05,fr='ooo',bk='sss',sides='o')
    for u0,u1,v0,v1 in ((-10.5,-7.2,6,20),(7.2,10.5,6,20),(-6.5,-2,5.5,8.6),(2,6.5,5.5,8.6)):
        wallrun(B,[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],.65,.08,(),'Wood',0,None,closed=True); scatter(B,'peony',int((u1-u0)*(v1-v0)*.8),u0+.3,u1-.3,v0+.3,v1-.3,int(u0*9+300))
    with B.push(11,25):                                  # 芍药裀
        B.box(-.92,.92,-.34,.34,0,.46,'Stone'); [B.rock((3.6*cos(a*.75),2.9*sin(a*.75),.8),(1.2,.9,1.3),260+a,'Rock') for a in range(1,7)]; scatter(B,'peony',16,-3,3,-2.5,2.5,33,avoid=[(-1.2,1.2,-.8,.8)])
    [plant(B,'tree',u,v) for u, v in ((-13,26),(-14,10),(14,8))]; person(B,1,9)

def s09(B):
    v0 = 11.                                             # 前序花园 11 m + 正院
    wallrun(B,[(-22,0),(-1.5,0)],2.4,.45,mat='Hedge',base=0,cap=None); wallrun(B,[(1.5,0),(22,0)],2.4,.45,mat='Hedge',base=0,cap=None)
    N = 28; ring = lambda r, v: [(r*cos(2*pi*i/N+pi/2), v, 1.38+r*sin(2*pi*i/N+pi/2)) for i in range(N)]   # Ø2.4 竹篱月洞门
    sq = []
    for i in range(N):
        a = 2*pi*i/N+pi/2; k = 1.75/max(abs(cos(a)),abs(sin(a))); sq.append((k*cos(a), 1.38+k*sin(a)))
    vs = ring(1.2,-.22)+[(x,-.22,max(0,z)) for x, z in sq]+ring(1.2,.22)+[(x,.22,max(0,z)) for x, z in sq]; fs = []
    for i in range(N): j = (i+1)%N; fs += [(i,N+i,N+j,j),(2*N+j,3*N+j,3*N+i,2*N+i),(j,2*N+j,2*N+i,i),(N+i,3*N+i,3*N+j,N+j)]
    B.add(vs,fs,'Hedge')
    with B.push(0,v0): yard(B,44,43,3.,2.6,(0,1.4),v=0)
    mv = v0+19.; bays = [3.4,4.,4.6,4.,3.4]              # v=mv 为主室前墙前的抱厦前檐
    hall(B,0,mv+3.2,bays,0,6.2,1.2,.6,3.6,3.15,.32,'ying',.5,fr='wdddw',bk='sswss'.replace('w','D'),parts=[(1,1.1,.4),(4,1.1,.4)],step=False,bstep=True,sides='D')
    with B.push(0,mv):                                   # 前出三间抱厦（勾连搭卷棚）
        B.box(-6.9,6.9,-.6,2.7,0,.6,'Stone'); steps(B,0,-.6,.6,3.6); [steps(B,s*4.3,-.6,.6,2.) for s in (-1,1)]
        for x in (-6.3,-2.3,2.3,6.3): B.cyl(x,0,.6,3.52,.15,'Wood')
        for a, b in ((-6.3,-2.3),(-2.3,2.3),(2.3,6.3)): front(B,(a,0),(b,0),.6,2.8,'d')
        for s in (-1,1): front(B,(s*6.3,0),(s*6.3,3.2),.6,2.8,'w')
        B.bar((-6.3,0,3.12),(6.3,0,3.12),.2,.34,'Wood')
        with B.push(0,1.6,.6): roof_gable(B,6.3,1.6,3.15,1.05,.95,'Roof',kind='juan',fill='Wall')
    with B.push(0,mv+3.2,.6):                            # 博古隔断迷宫，留不对称拱门
        for x, gaps in ((-2.3,((1.2,2.6),)),(2.3,((3.4,4.8),))):
            v = 0
            for a, b in gaps+((6.2,6.2),):
                if a-v > .2:
                    B.box(x-.19,x+.19,v,a,0,.3,'Wood'); B.box(x-.19,x+.19,v,a,3.,3.24,'Wood'); k = max(1,round((a-v)/.55))
                    for i in range(k+1): q = v+(a-v)*i/k; B.box(x-.19,x+.19,max(v,q-.02),min(a,q+.02),.3,3.,'Wood')
                    for i in range(1,6): B.box(x-.19,x+.19,v,a,.3+i*.46,.33+i*.46,'Wood')
                v = b
        for a, b in ((-2.3,-.95),(.95,2.3)): lattice(B,(a,4.9),(b,4.9),0,3.2,nx=4,nz=7,skirt=0)
        B.box(-.93,.93,4.75,5.05,0,2.65,'Wood'); B.box(-.8,.8,4.72,4.75,.15,2.5,'Mirror')
        for a, b in (((-6.2,3.0),(-5.0,3.0)),((-3.6,3.0),(-2.5,3.0)),((-5.0,3.0),(-3.6,3.0))):
            if a[0] != -5.0: lattice(B,a,b,0,3.1,pane='Green')
        B.box(-5.6,-3.25,4.3,6.0,0,.5,'Wood'); [B.cyl(u,v,.5,2.45,.04,'Wood',8) for u in (-5.55,-3.3) for v in (4.35,5.95)]; B.box(-5.6,-3.25,4.3,6.,2.4,2.45,'Cloth')
    for s in (-1,1):
        gallery(B,[(s*2.6,v0+1.8),(s*20.7,v0+1.8),(s*20.7,mv+6.3),(s*10.,mv+6.3,.3)],2.,.3,2.8,step=(1,0))
        with B.push(s*14.5,mv+15.,0,0): hall(B,0,0,[3.,3.4,3.],1.2,4.2,0,.35,2.9,2.1,.22,'ying',.7)
    B.box(-1.2,1.2,v0+.5,mv-2,-.1,.06,'Path'); plant(B,'haitang',8.5,v0+10.5,1.); [plant(B,'banana',-8.5+a,v0+10+b,1.15) for a, b in ((0,0),(1.3,1.),(-1.2,1.4),(.3,2.4),(-1.8,-.6))]
    [B.rock((u,v0+13.5,.6),(.8,.7,1.2),300+i,'Rock') for i, u in enumerate((3.2,4.1,3.8))]; plant(B,'pine',-15,v0+6.5,1.); scatter(B,'blossom',14,-20,20,2,9,41,(.7,1.),[(-2.5,2.5,0,11)]); [plant(B,'willow',s*19.5,5.5) for s in (-1,1)]
    scatter(B,'peony',16,-8,8,mv+16,mv+22,42,avoid=[(-1.5,1.5,0,60)]); person(B,1.3,4.5); person(B,1.3,v0+8)

def s10(B):                                              # 南临水：晓翠堂在前，秋爽斋在后
    B.box(-4,4,-3.6,.4,-1.3,-.3,'Stone'); B.box(-9.8,9.8,-.6,2.6,-2.2,.6,'Stone')
    for i in range(4): B.box(-4,4,-3.6-.35*(3-i)-.35,-3.6-.35*(3-i),-2.2,-1.+.15*i,'Stone')
    hall(B,0,.6,[3.,3.6,4.4,3.6,3.],2.4,5.2,1.4,.6,3.6,2.6,.3,'xie',1.1,fr='ddddd',bk='ddddd',step=False,bstep=True)
    rail(B,[(-9.6,-.45),(-4.2,-.45)],.6,.85,'Wood'); rail(B,[(4.2,-.45),(9.6,-.45)],.6,.85,'Wood'); steps(B,0,-.6,.6,8.,toward=-1)
    wallrun(B,[(-10.2,3),(-21,3),(-21,46),(21,46),(21,3),(10.2,3)],3.,.45,[(2,21,2.)])
    mv = 25.; hall(B,0,mv,[4.2,4.8,4.2],2.2,6.,0,.6,3.75,2.75,.34,'ying',1.2,fr='ddd',bk='www')
    with B.push(0,mv+2.2,.6):                            # 三间不隔断；大案与拔步床定位体
        B.box(-1.55,1.55,2.4,3.55,.75,.85,'Marble'); [B.cbox(u,v,0,.12,.12,.75,'Wood') for u in (-1.4,1.4) for v in (2.5,3.45)]; B.box(4.3,6.15,3.4,5.75,0,.5,'Wood'); B.box(4.3,6.15,3.4,5.75,2.35,2.45,'Cloth'); [B.cyl(u,v,.5,2.4,.05,'Wood',8) for u in (4.35,6.1) for v in (3.45,5.7)]
        B.box(-6.52,-6.46,2.2,3.85,1.05,3.25,'Paper')
    for s in (-1,1):
        with B.push(s*11.8,mv+5.9,0,-90*s): hall(B,0,0,[2.6,2.6],0,5.6,0,.4,3.,2.2,.24,'ying',.7,fr='dw')
        gallery(B,[(s*9.2,8.9,.3),(s*12.5,8.9),(s*18.8,8.9),(s*18.8,mv+1.1),(s*11.,mv+1.1),(s*7.5,mv+1.1,.3)],2.,.3,2.8,1.,trim=(.75,0))
    [plant(B,'tree',u,v,1.25) for u, v in ((-8,17),(-12,40),(9,40))]; [plant(B,'banana',8+a,15+a*.7,1.1) for a in (0,1.4,2.8)]; [plant(B,'banana',a,40.5,1.) for a in (-5,-3.4,3)]; [B.rock((-3.5+i*.9,16.5,.6),(.7,.6,1.1),320+i,'Rock') for i in range(3)]; person(B,1,14)

def s11(B):                                              # 局部 v 向为东，楼面西临水
    B.box(-10,10,-.3,3,-2.2,.06,'Stone'); _storey2(B_ := B.push(0,2.4),[2.8,3.2,4.,3.2,2.8],1.8,5.4,1.2,.5,3.5,.9,3.1,2.9,.3,1.,'Roof',fr='wdddw'); B.stack.pop()
    rail(B,[(-9.85,-.15),(3.85,-.15)],.06,.8)
    for i in range(8): B.box(4.,9.,-3.5+.4*i,-3.5+.4*(i+1),-2.2,-1.1+.14*i,'Stone')
    for s in (-1,1): gallery(B,[(s*8.6,3.3,.2),(s*13.,3.3),(s*16.1,7.),(s*16.1,13.3)],1.8,.3,2.6,1.,step=(0,1),trim=(.6,0))
    wallrun(B,[(-17,14),(-17,38),(17,38),(17,14)],3.,.45,[(1,17,2.2),(0,18,2.)]); scatter(B,'reed',50,-18,18,-1.6,.6,51,avoid=[(-3.5,10,-3,2)]); [plant(B,'willow',u,16+abs(u)*.2) for u in (-9,9)]; plant(B,'tree',-9,30); plant(B,'tree',10,28); person(B,1,16)

def s12(B):                                              # z=0 为世界 -0.7（上游水面）
    arch_bridge(B,16.,4.8,[(0,6.8,2.3),(-5.9,1.8,1.3),(5.9,1.8,1.3)],2.7,'Stone',-.05,.95,.9,3.)
    for s in (-1,1): B.cbox(3.3,s*3.55,-1.7,.7,.5,5.6,'Stone'); B.cbox(1.7,s*3.55,2.6,.0001,.5,.01,'Stone')
    B.box(3.2,3.4,-1.6,1.6,1.4,3.6,'Wood'); B.box(3.1,3.5,-3.8,3.8,3.75,4.05,'Wood'); B.cyl(3.3,0,4.05,4.5,.25,'Wood',12); B.sheet([[(2.55,3.3-i*.66,-.05) for i in range(11)],[(2.2,3.3-i*.66,-.4) for i in range(11)]],.02,'Water')
    with B.push(6.2,9.6,1.8): hall(B,0,0,[3.6,3.6],0,4.4,0,.3,2.85,2.25,.22,'ying',.7,fr='dw',bk='ss')
    with B.push(-10,9,.8): B.cyl(3,-.5,0,.55,.8,'Soil',16,.1); B.rock((.5,1,.2),(.7,.45,.35),340,'Rock',rough=.15)
    scatter(B,'blossom',8,-16,-4,8,13,61,(.8,1.1),[(-8.5,-5.5,7,10.5)]); scatter(B,'blossom',7,-16,-4,-13,-9,62,(.8,1.1)); person(B,0,0,2.7)
    for i in range(len(PL)-15,len(PL)): k = PL[i]; PL[i] = (k[0],k[1],k[2],0.,k[4])

def s13(B):                                              # z=0 为常水位；洞 6.0×4.6，南北贯通
    def keep(u, v, z):
        if abs(v) < 9.5 and z < 4.9:
            lim = 3.12 if z < 2.2 else 3.12*max(.0,1-((z-2.2)/2.7)**2)**.5; 
            if abs(u) < lim:
                if z > 3.9 and abs(u) < 1.9: z = 4.95
                else: u = lim if u >= 0 else -lim
        return u, v, z
    R = random.Random(12)
    for i in range(30):
        s = 1 if i%2 else -1; u = s*(4.8+(i//2%4)*1.75); v = -5.4+(i//8)*3.6+R.uniform(-.5,.5); h = 7.4-.75*(i//2%4); B.rock((u,v,h*.32),(1.9,2.4,h*.66),400+i,'Rock',keep)
    for i in range(10): B.rock((-2.6+5.2*(i%2)+R.uniform(-.6,.6),-5.6+(i//2)*2.8,6.5),(2.9,2.2,1.7),440+i,'Rock',keep)
    B.rock((.5,0,7.1),(3.2,3.,1.25),460,'Rock',rough=.25); B.box(-.62,.62,-7.9,-7.75,4.95,5.55,'Wood')
    with B.push(-15.5,8.5,1.2):
        B.cyl(0,0,-1.6,.3,3.6,'Stone',6); [B.cyl(2.75*cos(pi*i/3),2.75*sin(pi*i/3),.3,3.4,.12,'Wood') for i in range(6)]; B.stack.append(B.stack[-1]); B.stack.pop()
        roof_pyramid(B,2.5,3.4,2.0,.85,'Thatch',6); [B.cbox(0,-2.95-.3*i,-.9,1.8,.32,1.2-.15*(i+1),'Stone') for i in range(7)]
    for k in range(9):                                   # 荼蘼架 + 木香棚
        u = 14.5; v = -16+k*4.; 
        for s in (-1,1): B.cyl(u+s*1.6,v*.75,-1.8,3.8,.08,'Wood',8)
        B.bar((u-1.8,v*.75,3.8),(u+1.8,v*.75,3.8),.1,.12,'Wood'); plant(B,'vine',u,v*.75,1.5,3.6)
    for s in (-1,1): B.bar((14.5+s*1.6,-12,3.7),(14.5+s*1.6,12,3.7),.1,.12,'Wood')
    boat(B,-10.5,-20,0,78); scatter(B,'reed',34,-21,-12,-15,-8,71); scatter(B,'reed',30,-20,-8,13,18,72)

def boat(B, u, v, z, ang):
    """采莲画舫 11.0×3.2，篷顶高出水面 2.35（原案 3.1，为过沁芳桥 2.6 m 桥洞降低）。"""
    with B.push(u,v,z,ang):
        P = [(-1.6*(1-abs(t)**3),t*5.5) for t in [i/8 for i in range(-8,9)]]; row = lambda k, zz: [(x*k,y*(k*.1+.9),zz+.35*abs(y/5.5)**3) for x, y in P]+[(-x*k,y*(k*.1+.9),zz+.35*abs(y/5.5)**3) for x, y in reversed(P)]
        a, b = row(.7,-.45), row(1.,.5); n = len(a); B.add(a+b,[(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)]+[tuple(range(n)),tuple(reversed(range(n,2*n)))],'Wood')
        for s in (-1,1):
            for y in (-2.8,-.9,.9,2.8): B.cyl(s*1.25,y,.5,1.85,.06,'Wood',8)
        with B.push(0,0,0,90): roof_gable(B,2.9,1.3,1.85,.5,.25,'Wood',kind='juan',fill='Wood')

def s14(B):                                              # z=0 为常水位
    for i in range(6):
        for j in range(4): B.cyl(-5.6+2.24*i,-3.8+2.53*j,-1.6,1.1,.22,'Stone',10)
    B.box(-6.3,6.3,-4.3,4.3,1.1,1.35,'Floor')
    with B.push(0,0,1.35):
        hall(B,0,-2.7,[2.9,3.6,2.9],0,5.4,0,0,3.25,1,.28,None,fr='ddd',bk='ddd',sides='w',step=False); infill(B,4.7,-2.7,2.7,2.8,3.8,'Wood')
        for u in (-6.1,-2.9,2.9,6.1): [B.cyl(u,v,0,3.02,.12,'Wood') for v in (-4.1,4.1)]
        for s in (-1,1): [B.cyl(s*6.1,v,0,3.02,.12,'Wood') for v in (-1.2,1.2)]; rail(B,[(-6.15,s*4.15),(-.98 if s > 0 else 6.15,s*4.15)],h=.8,mat='Wood'); rail(B,[(s*6.15,-4.15),(s*6.15,-1.1)],h=.8,mat='Wood'); rail(B,[(s*6.15,1.1),(s*6.15,4.15)],h=.8,mat='Wood')
        rail(B,[(.98,4.15),(6.15,4.15)],h=.8,mat='Wood'); roof_hipgable(B,6.1,4.1,3.25,2.8,1.2,'Roof')
    for s in (-1,1): gallery(B,[(s*6.3,0,1.1),(s*9.6,0,1.),(s*11.6,-2.4,.95),(s*15.,-1.2,.95),(s*18.2,0,.85)],1.8,.25,2.6,legs=3.1,floor='Floor')
    zigzag(B,[(0,4.3),(0,8.),(-2.2,11.2),(1.4,15.2),(1.4,20.4)],1.6,1.15,'Bamboo',3.2); B.box(.5,2.3,20.35,20.8,.3,.98,'Stone')
    scatter(B,'lotus',60,-17,17,-13,-5.5,81); scatter(B,'lotus',24,-16,16,5.5,11,82,avoid=[(-3.5,3,0,14)]); person(B,0,-3.5,1.35)

def s15(B):                                              # 南临水蓼风轩，北暖香坞
    B.box(-6.4,6.4,-1,2.4,-2.2,.44,'Stone'); hall(B,0,.4,[3.2,4.,3.2],1.6,4.8,0,.45,3.1,2.35,.28,'juan',.95,fr='ddd',bk='wdw',step=False,bstep=True,sides='D'); rail(B,[(-6.2,-.3),(6.2,-.3)],.45,.8,'Wood')
    mv = 20.5; hall(B,0,mv,[3.8,4.,3.4],1.6,5.6,0,.45,3.2,2.65,.28,'juan',1.,fr='wdw',parts=[(1,1.3,.4),(2,1.3,.4)]); B.box(-.75,.75,mv+1.45,mv+1.5,.45,2.8,'Cloth')
    wallrun(B,[(-6.4,2.6),(-17,2.6),(-17,32),(17,32),(17,2.6),(6.4,2.6)],3.,.45,[(1,12,1.8),(3,14,2.)])
    with B.push(11.6,11.5,0,-90): hall(B,0,0,[3.2,3.2],0,4.4,0,.35,2.9,2.,.22,'ying',.7,fr='dw')
    for s in (-1,1): gallery(B,[(s*5.8,4.4,.15),(s*8.6,4.4),(s*8.6,mv+.8),(s*6.2,mv+.8,.15)],1.6,.3,2.7,opens=[(1,4 if s < 0 else 5)])
    plant(B,'pine',-13,8,.8); plant(B,'tree',-13,25); plant(B,'tree',13,26); scatter(B,'peony',12,-5,5,10,17,91,avoid=[(-1.2,1.2,0,20)]); person(B,1,13)

def s16(B):                                              # 南悬水
    for i in range(7): B.cyl(-9+3*i,-.3,-2.2,.1,.14,'Wood',8)
    B.box(-9.2,9.2,-.6,1.7,-.0,.35,'Floor'); hall(B,0,0,[3.4,3.4,4.2,3.4,3.4],1.6,5.8,0,.35,3.,3.15,.26,'thatch',1.,fr='wwwww',bk='ssDss',parts=[(1,1.3,.5),(4,1.3,.5)],step=False,bstep=True,mat='Thatch',wall='Earth')
    rail(B,[(-9,-.4),(9,-.4)],.35,.8,'Wood'); wallrun(B,[(-10.2,2),(-16,2),(-16,20),(16,20),(16,2),(10.2,2)],1.5,.3,[(1,9,2.),(3,9,2.)],'Hedge',0,None)
    scatter(B,'reed',170,-19,19,-3,1.2,101,(.8,1.2),[(-9.6,9.6,-4,2)]); scatter(B,'reed',90,-19,19,20.5,27.5,102,(.8,1.1),[(-2,2,0,40)]); person(B,0,12)

def s17(B):
    yard(B,32,36,3.,2.2,(0,1.4)); mv = 20.
    hall(B,0,mv,[3.4,4.2,3.4],1.6,5.6,0,.6,3.5,2.75,.32,'ying',1.1,fr='ddd')
    for s in (-1,1): hall(B,s*9.3,mv+1.4,[3.8,3.] if s > 0 else [3.4,3.4],1.,4.2,0,.35,2.9,2.05,.24,'ying',.8,fr='dw',parts=[(1,1.1,.5)])
    B.box(-13,13,2.5,18.5,-.1,.05,'Path'); [plant(B,'plum',u,v,1.) for u, v in ((-11,5),(-8,9),(-12,13),(8,5),(11,9),(7,13),(12,14),(4.5,3.5))]; [plant(B,'pine',s*14,17,.8) for s in (-1,1)]; [plant(B,'plum',u,v,1.) for u, v in ((-6,-3.5),(6,-4),(-10,-3),(11,-3),(15,-5),(-14,-4))]; plant(B,'tree',-12,31); plant(B,'bamboo',12,31); plant(B,'bamboo',10.5,32); person(B,.8,-1)

def s18(B):                                              # 八角亭，z=0 为常水位
    o = [(4.35*cos(pi/8+i*pi/4),4.35*sin(pi/8+i*pi/4)) for i in range(8)]; [B.cyl(x*.86,y*.86,-1.6,1.,.22,'Stone',10) for x, y in o]; B.prism(o,1.,1.25,'Floor'); k = 3.4/cos(pi/8); q = 2.4/cos(pi/8)
    for i in range(8):
        a = pi/8+i*pi/4; b = a+pi/4; B.cyl(k*cos(a)*.97,k*sin(a)*.97,1.25,4.6,.13,'Wood'); B.cyl(q*cos(a),q*sin(a),1.25,6.,.13,'Wood'); front(B,(q*cos(a),q*sin(a)),(q*cos(b),q*sin(b)),1.25,3.3,'d' if i%2 else 'w',doorw=.95)
        if not i%2: B.bar((k*cos(a),k*sin(a),2.),(k*cos(b),k*sin(b),2.),.07,.07,'Wood')
    for i in range(4):                                   # 四个斜面临水，栏杆转到桥头
        with B.push(0,0,1.25,90*i): h = 3.86; t = h*math.tan(pi/8); k_ = lambda a: (h*cos(a)/cos(pi/8),h*sin(a)/cos(pi/8)); rail(B,[(h,1.06),k_(pi/8),k_(3*pi/8),(1.06,h)],h=.8,mat='Wood',gap=1.5)
    roof_pyramid(B,3.4,4.6,1.15,1.1,'Roof',8,r2=2.5); B.stack.append((*B.stack[-1][:2],B.stack[-1][2]+.0,*B.stack[-1][3:])); roof_pyramid(B,2.5,5.95,3.15,.95,'Roof',8); B.stack.pop()
    for s in range(4):
        with B.push(0,0,0,90*s): zigzag(B,[(0,3.5),(0,6.5),(1.7,8.6),(0,11.2),(0,15.6)],1.8,1.15,'Wood',3.2)
    scatter(B,'lotus',50,-15,15,-14,14,111,avoid=[(-5,5,-5,5),(-2.5,3,-16,16),(-16,16,-3,3)]); person(B,.4,-4.6,1.15)

def s19(B):
    B.box(-14,14,1.2,15.2,-.5,.1,'Stone'); B.box(-3,3,-.6,1.2,-.5,.1,'Stone')
    for s in (-1,1): rail(B,[(s*3.3,1.4),(s*13.8,1.4),(s*13.8,15)],.1,.75,'Stone')
    hall(B,0,16.,[3.,3.6,4.6,3.6,3.],2.4,5.4,1.2,.6,3.7,3.3,.34,'xie',1.15,fr='soooS'.lower(),bk='swdws',parts=[(1,1.4,.4),(4,1.4,.4)],bstep=True)
    [plant(B,'pine',u,v,1.1) for u, v in ((-17,5),(17,6),(-16,20),(16,21),(-10,29),(11,29))]; [plant(B,'tree',u,v) for u, v in ((-17,12),(17,13),(3,29.5))]; person(B,2,7,.1)

def s20(B):                                              # 局部 v 向为西，馆面东临塘
    hall(B,0,2.2,[3.4,4.2,3.4],1.6,4.8,0,.3,2.95,2.3,.26,'juan',.95,fr='ddd',step=False); B.box(-6.2,6.2,-.2,1.7,-2.2,.3,'Stone'); [rail(B,[(s*2.08,-.13),(s*6.1,-.13),(s*6.1,1.55)],.3,.8,'Stone') for s in (-1,1)]
    for i in range(3): B.box(-2,2,-.3-.35*(3-i),-.3-.35*(2-i),-2.2,-.65+.22*i,'Stone')
    [B.rock((-9+i*3.,11.5+abs(i-3)*.3,1.6),(2.2,1.6,2.4+(i%3)*.5),480+i,'Rock') for i in range(7)]; scatter(B,'reed',40,-10,10,-3.5,-.6,121,avoid=[(-3.2,3.2,-5,0)]); plant(B,'tree',-9,7); person(B,0,1.4,.3)

def s21(B):
    yard(B,22,18,2.6,1.8,cap='Roof',gateroof=False); hall(B,-3.5,9.6,[3.6,3.6,3.6],0,5.4,0,.3,2.9,2.3,.24,'ying',.7,fr='wdw',parts=[(1,1.1,.5),(2,1.1,.5)]); B.cbox(-7.,13.6,3.8,.6,.6,2.6,'Wall')
    with B.push(5.4,6.,0,-90): hall(B,0,0,[3.4,3.4],0,4.6,0,.3,2.7,2.,.22,'ying',.6,fr='dw')
    [B.cyl(-8.6+i*1.2,4,0,.85,.33,'Earth',12,.42) for i in range(3)]; plant(B,'tree',-9,2.6,.8); person(B,0,4)
ALL = {f'{i:02d}': globals()[f's{i:02d}'] for i in range(1, 22)}
