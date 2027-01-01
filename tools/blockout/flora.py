"""植物代理体（低模占位，位置和冠幅可信，造型后续替换）与全园散布。"""
from geom import *
import random
def blob(B, c, r, sd, mat, sub=2): B.rock(c, r, sd, mat, sub=sub, rough=.3)
def P_tree(B):
    B.cyl(0,0,-.3,3.2,.2,'Wood',8,.14); [blob(B,(1.5*cos(i*2.4)*(i>0),1.5*sin(i*2.4)*(i>0),4.6+(i%3)*.8),(1.9,1.9,1.5),i,'Leaf') for i in range(5)]
def P_pine(B):
    for a, b in (((0,0,-.3),(.3,.1,2.6)),((.3,.1,2.6),(.1,.3,5.2)),((.1,.3,5.2),(.4,.2,7.2))): B.bar(a,b,.24,.24,'Wood') if 0 else B.cyl((a[0]+b[0])/2,(a[1]+b[1])/2,a[2],b[2],.17,'Wood',7,.13)
    [blob(B,(1.5*cos(i*2.4)*(1-i/9),1.5*sin(i*2.4)*(1-i/9),3.2+i*.68),(1.7-i*.13,1.5-i*.13,.42),20+i,'LeafDark',1) for i in range(7)]
def P_willow(B):
    B.cyl(0,0,-.3,3.4,.24,'Wood',8,.17); blob(B,(0,0,5.3),(2.3,2.3,1.2),40,'Leaf')
    for i in range(16): a = i*2.4; r = 1.7+.7*(i%3)/2; B.cyl(r*cos(a),r*sin(a),1.5+(i%4)*.35,5.1,.1,'Leaf',5,.34)
def _bloom(mat, r=1.3, h=2.6, n=6): 
    def f(B):
        B.cyl(0,0,-.2,h*.55,.1,'Wood',7,.08)
        for i in range(n): a = i*2.4; u, v = .85*r*cos(a), .85*r*sin(a); blob(B,(u,v,h+.35*(i%3)),(r*.72,r*.72,r*.55),50+i,mat,1); B.bar((0,0,h*.5),(u,v,h-.1),.06,.06,'Wood')
    return f
def P_haitang(B):
    B.cyl(0,0,-.3,2.1,.2,'Wood',10,.16)
    for i in range(14): a = i*2.4; r = 2.6*(i/14)**.5; B.bar((0,0,1.9),(r*cos(a),r*sin(a),4.2-r*.25),.09,.09,'Wood'); blob(B,(r*cos(a),r*sin(a),4.9-r*.42),(1.15,1.15,.8),70+i,'Blossom',2)
def P_plum(B):
    pts = [(0,0,-.2),(.25,.1,1.),(.05,.3,1.9)]; [B.cyl((a[0]+b[0])/2,(a[1]+b[1])/2,a[2],b[2],.13,'Wood',7,.1) for a, b in zip(pts,pts[1:])]
    for i in range(7): a = i*2.4; e = (1.3*cos(a),1.3*sin(a),2.5+.3*(i%3)); B.bar((.05,.3,1.7),e,.06,.06,'Wood'); [blob(B,(e[0]*k,e[1]*k+.1,1.8+(e[2]-1.8)*k+.1),(.34,.34,.26),90+i,'Plum',1) for k in (.6,1.)]
def P_bamboo(B):
    R = random.Random(5)
    for i in range(9):
        u, v, h = R.uniform(-.55,.55), R.uniform(-.55,.55), R.uniform(4.6,6.8); B.cyl(u,v,-.1,h,.035,'Bamboo',5,.02)
        for k in range(5): z = h*(.5+.1*k); a = R.uniform(0,6.3); blob(B,(u+.3*cos(a),v+.3*sin(a),z),(.42,.42,.16),100+i,'Leaf',1)
def _leafy(n, l, w, h, mat, tilt=.55):
    def f(B):
        for i in range(n):
            a = i*2.4; L = []; 
            for k in range(6): t = k/5; r = l*t*tilt; z = h*(1.35*t-.55*t*t); q = w*sin(pi*min(1,t*.9+.06))/2; L.append([(r*cos(a)-q*sin(a),r*sin(a)+q*cos(a),z),(r*cos(a)+q*sin(a),r*sin(a)-q*cos(a),z)])
            B.sheet(L,.02,mat)
    return f
def P_lotus(B):
    for i in range(7): a = i*2.4; r = .28*i**.75; z = .12+.1*(i%4); B.cyl(r*cos(a),r*sin(a),-.5,z,.012,'Leaf',4); B.cyl(r*cos(a),r*sin(a),z,z+.05,.12,'Leaf',9,.34)
    blob(B,(.2,.1,.72),(.13,.13,.16),130,'Blossom',1)
def P_reed(B):
    R = random.Random(6)
    for i in range(16): u, v, h = R.uniform(-.5,.5), R.uniform(-.5,.5), R.uniform(1.5,2.3); B.bar((u,v,-.8),(u+R.uniform(-.15,.15)+.001,v,h),.025,.02,'Reed'); B.cyl(u,v,h-.1,h+.3,.05,'Reed',5,.015)
def P_vine(B): [blob(B,(R_[0],R_[1],.16),(.5,.45,.24),140+i,'LeafDark',1) for i, R_ in enumerate(((0,0),(.5,.3),(-.45,.25),(.1,-.5)))]
def P_peony(B): blob(B,(0,0,.3),(.42,.42,.34),150,'Leaf',1); [blob(B,(.26*cos(i*2.1),.26*sin(i*2.1),.62),(.13,.13,.1),151+i,'Blossom',1) for i in range(3)]
def P_crop(B): blob(B,(0,0,.14),(.24,.24,.2),160,'Leaf',1)
PROTO = dict(tree=P_tree,pine=P_pine,willow=P_willow,blossom=_bloom('Blossom'),apricot=_bloom('Blossom',1.6,3.1,7),haitang=P_haitang,plum=P_plum,bamboo=P_bamboo,banana=_leafy(9,2.6,.62,2.7,'Leaf'),lotus=P_lotus,reed=P_reed,vine=P_vine,peony=P_peony,crop=P_crop)

def world_scatter(land, seed=2027):
    """沿岸垂柳、围墙林带、北部山林、翠嶂两翼遮挡林、芦苇荡。返回 (种类, x, n, z, s)。"""
    import numpy as np
    R = random.Random(seed); out = []; roads = [(w, land.densify(land.soften(p), 2.)) for _, w, p in land.CFG['roads']]; RP = np.array([(a, -b, w) for w, ps in roads for a, b in ps]); grid = {}
    SEG = lambda x, n: np.min(np.hypot(RP[:,0]-x, RP[:,1]-n)-RP[:,2]/2)
    def ok(x, n, gap, road=1.3, wat=1.2, pad=1.5):
        if abs(x) > 271 or abs(n) > 221: return False
        if land.water_sdf(x, n) < wat or SEG(x, n) < road: return False
        for s in land.CFG['sites']:
            u, v = land.local(s, x, n); w, d = s['size']
            if s['pivot'] == 'gate': v -= d/2-13
            if abs(u) < w/2+pad and abs(v) < d/2+pad: return False
        for b in land.CFG['bridges']:
            if hypot(x-b[1][0], n+b[1][1]) < b[4]/2+2: return False
        i, j = int(x//4), int(n//4)
        for a in range(-2,3):
            for b in range(-2,3):
                for p, q in grid.get((i+a,j+b),()):
                    if hypot(p-x,q-n) < gap: return False
        grid.setdefault((i,j),[]).append((x,n)); return True
    def put(k, n_, region, gap, s=(.85,1.25), **kw):
        c = t = 0
        while c < n_ and t < n_*25:
            t += 1; x, n = region()
            if ok(x, n, gap, **kw): out.append((k, x, n, float(land.height(x, n))-.05, R.uniform(*s))); c += 1
    def bank(lo, hi):
        def f():
            while True:
                x, n = R.uniform(-268,268), R.uniform(-215,215)
                if lo < land.water_sdf(x, n) < hi: return x, n
        return f
    U = lambda a,b,c,d: (lambda: (R.uniform(a,b), R.uniform(c,d)))
    for sg in (-1,1): put('pine',26,U(sg*40-18,sg*40+18,186,206) if 0 else U(min(sg*22,sg*72),max(sg*22,sg*72),-207,-181),3.6,(.9,1.25)); put('tree',20,U(min(sg*22,sg*80),max(sg*22,sg*80),-210,-172),4.5)
    put('willow',190,bank(1.3,4.),5.5); put('blossom',70,bank(1.5,8),4.,(.8,1.2)); put('apricot',110,U(-224,-150,34,104),3.6)
    put('pine',190,U(-262,60,160,220),4.2,(.9,1.35)); put('tree',150,U(-266,266,170,220),5.); put('pine',60,U(185,262,105,212),4.5)
    for sg in (-1,1): put('tree',170,U(min(sg*236,sg*270),max(sg*236,sg*270),-215,205),5.2,(1.,1.5))
    put('tree',190,U(-262,262,-216,-120),6.,(.9,1.35)); put('tree',160,U(-230,230,-120,150),7.,(.8,1.2)); put('bamboo',120,U(-150,-88,-135,-50),2.,(.8,1.1)); put('blossom',80,U(86,160,-125,-50),3.8,(.8,1.15))
    put('peony',150,U(-150,-96,92,104),1.4,(.8,1.2),road=.4); put('vine',120,U(-26,26,-206,-180),2.)
    k = t = 0
    while k < 330 and t < 20000:                         # 芦苇：芦雪广湾、花溆、凹晶塘
        t += 1; x, n = R.choice((U(112,168,128,166),U(-96,-50,70,146),U(-148,-112,136,166),U(165,178,20,70)))()
        if -2.2 < land.water_sdf(x, n) < .5 and not land.near_bridge(x, n, 1.5) and abs(x+72) > 5: out.append(('reed', x, n, land.LV, R.uniform(.8,1.15))); k += 1
    return out
