import json, math, random
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity as af
S='/tmp/claude-0/s/629285230507/scratchpad/'; random.seed(5); U=random.uniform
I=json.load(open(S+'isl.json')); P=json.load(open(S+'plan.json'))
big=lambda g:g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area)
parts=lambda g:[] if g.is_empty else [g] if g.geom_type=='Polygon' else [q for q in g.geoms if q.geom_type=='Polygon']
L={}
for name,p in zip(['marina','park','port','city','beach','airport'],I):
    q=Polygon([(2.6*x-1298,1841-2.6*y) for x,y in p]).buffer(0)
    if name=='marina': q=unary_union([q,box(-268,-2090,-140,-2050),af.scale(Point(-190,-2060).buffer(1),85,62),LineString([(66,-2050),(62,-2125)]).buffer(28)])
    if name=='city': q=q.union(Polygon([(100,60),(150,40),(184,-60),(184,-170),(140,-260),(60,-300),(60,60)]).buffer(12))
    q=big(q.buffer(5).buffer(-10).buffer(5)); L[name]=q.simplify(3)
NEEDW={'beach':120,'airport':120,'city':150,'port':150,'park':110,'marina':110}
body={k:big(q.buffer(-NEEDW[k]/2+5).buffer(NEEDW[k]/2-5)) for k,q in L.items()}
ring={k:big(body[k].buffer(-60).buffer(8 if k=='beach' else 26 if k=='airport' else 38)).simplify(2) for k in L}
for k,q in L.items(): print(k,round(q.area/1e6,2),'km2',[int(v) for v in q.bounds])
# ---------- streets
G={}
def grid(k,xs,ys): 
    r=ring[k]; out=[]
    for x in xs: out.append(LineString([(x,-3000),(x,3000)]).intersection(r))
    for y in ys: out.append(LineString([(-3000,y),(3000,y)]).intersection(r))
    G[k]=[g for g in out if not g.is_empty and g.length>50]
COLS=[-665,-555,-445,-335,-225,-115,0,115,225,335,445]; ROWS=[-600,-500,-394,-290,-186,-46,152.5,306.5,541,640,745,850,955]
grid('city',COLS,ROWS); G['city']=[g for g in G['city']]+[LineString([(-115,372),(115,372)])]
grid('beach',[-1027,-900,-770,-640,-510],[541,640,745,850,960,1075,1190,1310,1430,1550])
G['airport']=[LineString([(445,1200),(445,1330)]).intersection(ring['airport']),LineString([(0,1330),(1000,1330)]).intersection(ring['airport'])]; grid('port',[520,640,760,880,1000,1130],[-160,-280,-394,-510,-630,-750,-870,-990,-1110])
G['port']+= [LineString([(760,-1110),(760,-1700)]).intersection(ring['port']),LineString([(1000,-1110),(1000,-1450)]).intersection(ring['port']),LineString([(300,-1330),(1300,-1330)]).intersection(ring['port'].intersection(box(740,-1500,1300,-1200)))]
grid('park',[-860,-740],[-1000,-1230]); grid('marina',[-130],[-1760,-1890])
G['port']=[g.difference(box(300,-1770,756,-1118)) for g in G['port']]
roads={k:unary_union([ring[k].exterior.buffer(6.5)]+[g.buffer(6) for g in G[k]]) for k in L}
# ---------- bridges
def way(n,a,b,A,B,w=8):
    l=LineString([a,b]); s=l.difference(unary_union([L[A],L[B]])); s=max(s.geoms,key=lambda q:q.length) if s.geom_type!='LineString' else s
    r1=l.intersection(ring[A].exterior); r2=l.intersection(ring[B].exterior); pt=lambda r,q:min([r] if r.geom_type=='Point' else r.geoms,key=lambda z:z.distance(q)); 
    print(n,'over water',round(s.length)); return n,LineString([pt(r1,s).coords[0],pt(r2,s).coords[0]]),s,w
W=[way('Sunehri Bridge',(-1000,745),(-200,745),'beach','city'),way('Udaan Bridge',(445,600),(445,1500),'city','airport'),way('Jyoti Bridge',(-200,-394),(1000,-394),'city','port',10),way('Rangoli Bridge',(-640,-350),(-690,-1050),'city','park'),way('Motia Bridge',(-690,-1290),(-60,-1720),'park','marina'),way('Nilam Bridge',(-60,-1760),(640,-1760) if 0 else (640,-1700),'marina','port')]
# ---------- metro
MW=[[-1070,541],[-115,541,60],[-115,1510,60],[445,1510,60],[445,541,60],[115,541,58],[115,-510,60],[1000,-510,60],[1000,-1290]]
ST=[('Beach',-1027,541),('Midtown West',-280,541),('Lantern Square',-115,692),('Airport',445,1385),('North End',445,800),('Wedge Corner',280,541),('Old Street',115,230),('Arch Park',115,-116),('Stadium',900,-510),('Business Bay',1000,-800),('Port',1000,-1240)]
def rounded(W):
    o=[tuple(W[0][:2])]
    for i in range(1,len(W)-1):
        p,q,n=W[i-1],W[i],W[i+1]; r=q[2]; d=lambda a,b:((b[0]-a[0])/math.dist(a[:2],b[:2]),(b[1]-a[1])/math.dist(a[:2],b[:2])); a=d(q,p); b=d(q,n)
        for t in range(9): t/=8; A=(q[0]+a[0]*r*(1-t),q[1]+a[1]*r*(1-t)); B=(q[0]+b[0]*r*t,q[1]+b[1]*r*t); o.append((A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t))
    return o+[tuple(W[-1][:2])]
metro=LineString(rounded(MW))
for n,x,y in ST: 
    k=[k for k in L if ring[k].contains(Point(x,y).buffer(30))]; print('station',n,k or 'NOT INSIDE')
# ---------- special plots (nothing else is built on them)
def rc(x,y,w,h): return box(x-w/2,y-h/2,x+w/2,y+h/2)
port_y=ring['port'].intersection(box(300,-1760,752,-1120)).buffer(-10)
SP=dict(stadium=rc(1065,-337,104,88) if 0 else rc(1066,-215,110,112),market=rc(940,-337,96,92),yard=port_y,runway=None,wheel=Point(-640+20,-1330).buffer(56) if 0 else Point(-600,-1290).buffer(50),plaza=None)
# ---------- buildings
Bl=[]; Tr=[]; Lawn=[]
city_in=ring['city'].buffer(-9)
free=lambda g,k:all(not g.intersects(s) for s in SP.values() if s is not None)
old=[(Polygon(b[0]).buffer(0),b[1]) for b in P['blds']]
nold=0
keep=[]
for g,h in old:
    c=g.centroid
    if -592<=c.x<=477 and -426<=c.y<=987 and city_in.contains(g) and not g.intersects(metro.buffer(0) if 0 else Point(9e5,0)): Bl.append((g,h,'t' if h>70 else 'b')); keep.append(g); nold+=1
kept=unary_union([g.buffer(4) for g in keep]) 
def fill(k,area,cell,gap,fn):
    x0,y0,x1,y1=area.bounds
    for blk in parts(ring[k].difference(roads[k].buffer(4)).intersection(area)):
        a0,b0,a1,b1=blk.bounds; nx=max(1,round((a1-a0)/cell)); ny=max(1,round((b1-b0)/cell)); cx=(a1-a0)/nx; cy=(b1-b0)/ny
        for i in range(nx):
            for j in range(ny):
                X=a0+(i+.5)*cx; Y=b0+(j+.5)*cy; g=box(X-cx/2+gap,Y-cy/2+gap,X+cx/2-gap,Y+cy/2-gap)
                if not blk.contains(g) or not free(g,k): 
                    if blk.contains(Point(X,Y)) and free(Point(X,Y).buffer(8),k) and not(k=='city' and kept.contains(Point(X,Y))): Tr.append((X,Y,5))
                    continue
                if k=='city' and g.intersects(kept): continue
                r=fn(X,Y,g); 
                if r: Bl.append(r)
arch=box(-85,-180,85,-52)
def f_city(X,Y,g):
    if arch.contains(Point(X,Y)): Tr.append((X,Y,6)); return
    q=random.random()
    if q<.16: Lawn.append(g); Tr.extend([(X+U(-14,14),Y+U(-14,14),5) for _ in range(5)]); return
    t=q>.55 and Y>-420; return (af.scale(g,U(.8,1),U(.8,1)),U(80,170) if t else U(14,40),'t' if t else 'b')
fill('city',box(-900,-800,700,1200),46,3.5,f_city)
def f_beach(X,Y,g):
    if random.random()<.12: Tr.extend([(X+U(-9,9),Y+U(-9,9),5) for _ in range(3)]); return
    Tr.append((X+12,Y+12,3.6)); return (af.scale(g,.62,.52),8,random.choice('hij'))
fill('beach',box(-1400,300,0,1800),30,1,f_beach)
def f_port(X,Y,g):
    if Y>-450: return (af.scale(g,U(.85,1),U(.8,1)),U(10,30),'b') if random.random()>.1 else Tr.append((X,Y,6))
    if Y>-1110: 
        if random.random()<.14: Lawn.append(g); Tr.extend([(X+U(-12,12),Y+U(-12,12),5) for _ in range(4)]); return
        return (af.scale(g,U(.72,.95),U(.72,.95)),U(90,320),'t')
    return (af.scale(g,1,.72),12,'s')
fill('port',box(200,-2000,1500,200),50,4,f_port)
def f_mar(X,Y,g): return (af.scale(g,.72,.6),12,random.choice('hij')) if random.random()>.25 else Tr.append((X,Y,5))
fill('marina',box(-500,-2200,300,-1400),34,1,f_mar)
park=ring['park'].buffer(-8).difference(roads['park'].buffer(3))
for _ in range(900):
    x,y=U(-1050,-450),U(-1650,-700)
    if park.contains(Point(x,y)) and free(Point(x,y).buffer(6),'park') and math.dist((x,y),(-800,-1110))>62: Tr.append((x,y,U(4,8)))
for k in L:      # palms and trees by the shore
    c=body[k].buffer(-15).exterior; n=int(c.length/(16 if k in('beach','marina','park') else 24))
    for i in range(n): p=c.interpolate(i/n,normalized=True); Tr.append((p.x,p.y,4.2))
print('kept buildings',nold,'all',len(Bl))
in_sea=[g for g,_,_ in Bl if not any(q.buffer(-12).contains(g) for q in L.values())]; print('buildings touching water:',len(in_sea))
json.dump(dict(land={k:[(round(x,1),round(y,1)) for x,y in q.exterior.coords] for k,q in L.items()},metro=MW,stops=ST,ways=[(n,list(l.coords),w) for n,l,s,w in W]),open(S+'newmap.json','w'))

# ---------- picture
from html import escape
K=.5; OX,OY=-1350,1860; WW,HH=2740,4190; X=lambda x:round((x-OX)*K,1); Y=lambda y:round((OY-y)*K,1)
def path(g):
    d=''
    for q in parts(g):
        for r in [q.exterior,*q.interiors]: d+='M'+'L'.join(f'{X(x)},{Y(y)}' for x,y in r.coords)+'Z'
    return d
line=lambda l:'M'+'L'.join(f'{X(x)},{Y(y)}' for x,y in l.coords)
o=[]; A=o.append; W_,H_=int(WW*K),int(HH*K)
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_}" height="{H_}" viewBox="0 0 {W_} {H_}"><defs><filter id="b"><feGaussianBlur stdDeviation="9"/></filter></defs><rect width="100%" height="100%" fill="#2c6f96"/>')
land=unary_union(list(L.values()))
A(f'<path d="{path(land.buffer(60))}" fill="#4f9cb8" opacity=".55" filter="url(#b)"/><path d="{path(land.buffer(18))}" fill="#7cc2cc" opacity=".6" filter="url(#b)"/>')
A(f'<path d="{path(land)}" fill="#e6d3a1" stroke="#cdb67e" stroke-width="1"/>')
COL=dict(city='#c9c6bd',port='#c6c3bb',airport='#a9bf86',beach='#a8c882',park='#93c274',marina='#cfd0b0')
SH=dict(city=7,port=6,airport=12,beach=40,park=12,marina=10)
for k in L: A(f'<path d="{path(L[k].buffer(-SH[k]))}" fill="{COL[k]}"/>')
A(f'<path d="{path(port_y.buffer(8))}" fill="#a7a59f"/>')
A(f'<path d="{path(arch.intersection(ring["city"]))}" fill="#86b766"/>')
for g in Lawn: A(f'<path d="{path(g)}" fill="#8fbe70"/>')
for k in L: A(f'<path d="{path(roads[k])}" fill="#5b5e64"/>')
for k in L: A(f'<path d="{line(LineString(ring[k].exterior.coords))}" fill="none" stroke="#f2d469" stroke-width=".7" stroke-dasharray="5 4"/>')
# runway
R0,R1=(330,1560),(800,1440); rw=LineString([R0,R1]); A(f'<path d="{path(rw.buffer(27,cap_style="flat"))}" fill="#45484f"/><path d="{line(rw)}" stroke="#fff" stroke-width="1.6" stroke-dasharray="9 7"/>')
for t in (0.02,.98): p=rw.interpolate(t,normalized=True); 
term=box(520,1342,700,1372); A(f'<path d="{path(box(500,1372,740,1412))}" fill="#8b8d90"/><path d="{path(term)}" fill="#eef1f4" stroke="#8896a3"/>')
for x in (530,590,650,710): A(f'<g transform="translate({X(x)},{Y(1394)}) scale(.8)" fill="#fff" stroke="#667" stroke-width=".6"><path d="M0,-13L2.5,-5L15,3V6L2.5,2L2,10L6,13H-6L-2,10L-2.5,2L-15,6V3L-2.5,-5Z"/></g>')
# port: containers, cranes, ships
yard=port_y.buffer(-22); cc=['#c0392b','#2471a3','#d68910','#1e8449','#7d8790','#e0e0e0','#a04000']
for x in range(330,760,44):
    for y in range(-1750,-1130,20):
        g=box(x,y,x+36,y+13)
        if yard.contains(g): 
            for i in range(3): A(f'<rect x="{X(x+i*12)}" y="{Y(y+13)}" width="{11.4*K}" height="{13*K}" fill="{random.choice(cc)}"/>')
c=L['port'].exterior; west=[p for p in (c.interpolate(d) for d in range(0,int(c.length),62)) if p.x<470 and -1650<p.y<-1130]
for p in west: A(f'<g transform="translate({X(p.x+8)},{Y(p.y)})"><rect x="-16" y="-4" width="26" height="8" fill="none" stroke="#1f4e79" stroke-width="2"/></g>')
def ship(x,y,a,l,w,f,box_=True): 
    A(f'<g transform="translate({X(x)},{Y(y)}) rotate({a})"><path d="M{-l/2},{-w/2}H{l*.36}L{l/2},0L{l*.36},{w/2}H{-l/2}Z" fill="{f}" stroke="#222" stroke-width=".5"/>'+(''.join(f'<rect x="{-l*.3+i*l*.085}" y="{-w*.32}" width="{l*.075}" height="{w*.64}" fill="{random.choice(cc)}"/>' for i in range(7)) if box_ else f'<rect x="{-l*.25}" y="{-w*.25}" width="{l*.45}" height="{w*.5}" rx="2" fill="#fff"/>')+'</g>')
ship(352,-1250,-81,58,11,'#1d4d3a'); ship(322,-1470,-86,50,10,'#7b241c')
# bridges
for n,l,s,w in W: A(f'<path d="{line(l)}" stroke="#1d3a4c" stroke-opacity=".45" stroke-width="{w*2.6*K}" transform="translate(4,6)"/><path d="{line(l)}" stroke="#f4f1ea" stroke-width="{w*2.7*K}"/><path d="{line(l)}" stroke="#5b5e64" stroke-width="{w*1.8*K}"/><path d="{line(l)}" stroke="#f2d469" stroke-width=".8" stroke-dasharray="6 5"/>')
j=W[2][2]; 
for t in (.3,.7): p=j.interpolate(t,normalized=True); A(f'<path d="M{X(p.x-150)},{Y(p.y)-7}L{X(p.x)},{Y(p.y)-15}L{X(p.x+150)},{Y(p.y)-7}M{X(p.x-150)},{Y(p.y)+7}L{X(p.x)},{Y(p.y)+15}L{X(p.x+150)},{Y(p.y)+7}" fill="none" stroke="#e59a3a" stroke-width="1.6"/><rect x="{X(p.x)-4}" y="{Y(p.y)-16}" width="8" height="32" rx="3" fill="#d9772b"/>')
# trees, buildings with a shadow
A('<g fill="#4d8a4a">'+''.join(f'<circle cx="{X(x)}" cy="{Y(y)}" r="{r*K:.1f}"/>' for x,y,r in Tr if land.contains(Point(x,y)) and not any(roads[k].contains(Point(x,y)) for k in L) and not Point(x,y).within(rw.buffer(34)) and not Point(x,y).within(box(490,1330,750,1420)))+'</g>')
FC=dict(b=['#c98d6f','#d6a98a','#b9785e','#dcc3a0'],t=['#6d86a8','#8398b5','#57708f','#9aa9bd','#7b7fa6'],h=['#d9694a'],i=['#e08e4f'],j=['#4f8fb0'],s=['#8f9aa3','#a3adb5'])
for g,h,t in Bl:
    if t=='h' or t=='i' or t=='j': pass
    e=min(26,h*.075); A(f'<path d="{path(af.translate(g,e,-e*.8))}" fill="#16202b" opacity=".28"/>')
for g,h,t in Bl: A(f'<path d="{path(g)}" fill="{random.choice(FC[t])}" stroke="#fff" stroke-opacity=".45" stroke-width=".5"/>')
# landmarks
def coastx(k,y,side): r=L[k].intersection(box(-3000,y-1,3000,y+1)).bounds; return r[0] if side<0 else r[2]
def ell(x,y,a,b,f,s='#fff',w=1): A(f'<ellipse cx="{X(x)}" cy="{Y(y)}" rx="{a*K}" ry="{b*K}" fill="{f}" stroke="{s}" stroke-width="{w}"/>')
ell(1066,-215,54,55,'#d9dde2','#7a828c'); ell(1066,-215,34,36,'#5fae55','#fff')
m=SP['market']; A(f'<path d="{path(m)}" fill="#d9a441"/>'); [A(f'<path d="M{X(m.bounds[0])},{Y(m.bounds[1]+i*14)}H{X(m.bounds[2])}" stroke="#b03a2e" stroke-width="3"/>') for i in range(1,7)]
wx,wy=-600,-1290; ell(wx,wy,50,50,'#f7e3ef','#d63384',3); [A(f'<path d="M{X(wx)},{Y(wy)}l{25*math.cos(a/12*6.283):.1f},{25*math.sin(a/12*6.283):.1f}" stroke="#d63384"/>') for a in range(12)]
ell(-800,-1110,58,44,'#5fb0cf','#e8f4f8',1.5)
def light(x,y): ell(x,y,13,13,'#fff','#d9772b',2.5); ell(x,y,5,5,'#d9772b')
def tower(x,y,r,f): A(f'<circle cx="{X(x)+9}" cy="{Y(y)+8}" r="{r*K}" fill="#16202b" opacity=".35"/>'); ell(x,y,r,r,f,'#fff',2); ell(x,y,r*.45,r*.45,'#fff')
HL=(604,524); LI=(150,-1540); EY=(coastx('port',-950,-1)+19,-950); light(*LI); tower(-280,230,34,'#35608f'); tower(*EY,20,'#d9772b')
ell(*HL,17,17,'#50555c','#ffd34d',2); A(f'<text x="{X(HL[0])}" y="{Y(HL[1])+5}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">H</text>')
def pier(x0,y0,x1,y1,w=9): A(f'<path d="M{X(x0)},{Y(y0)}L{X(x1)},{Y(y1)}" stroke="#a9794c" stroke-width="{w*K*1.6}"/>')
PI=((-1140,700),(-1270,700)); pier(*PI[0],*PI[1],14); ell(-1270,700,18,18,'#a9794c','#ffd34d',1.5)
def docks(x,y,dx,dy,n,sx,sy,l):
    for i in range(n): a,b=x+sx*i,y+sy*i; pier(a,b,a+dx*l,b+dy*l,5); ship(a+dx*l*.6+sx*.36,b+dy*l*.6+sy*.36,90 if dy else 0,15,6,'#fff',False)
docks(-245,-1800,-1,0,1,0,0,1) if 0 else None
for y in (-1800,-1845,-1890,-1935,-1980): x=coastx('marina',y,-1); pier(x+8,y,x-62,y,5); ship(x-38,y+18,0,20,7,'#fff',False)
for y in (-470,-505): x=coastx('city',y,1); pier(x-6,y,x+55,y,5)
ship(x+45,-452,0,18,7,'#fff',False)
x=-770; pier(x,L['park'].intersection(box(x-1,-3000,x+1,3000)).bounds[1]+6,x,-1690,5); ship(x+22,-1672,90,16,6,'#fff',False)
for x,y,a,l,w,b in ((-60,-900,20,34,9,0),(180,-1150,-25,34,9,0),(-1000,-420,15,26,8,0),(230,1200,40,26,8,0),(1130,1290,35,46,10,1),(-640,1720,0,1,1,0),(1000,1150,30,24,7,0),(-420,-1350,-30,22,7,0)):
    if l>2: ship(x,y,a,l,w,'#7b241c' if b else '#f7f7f7',bool(b))
# metro
A(f'<path d="{line(metro)}" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round" opacity=".9"/><path d="{line(metro)}" fill="none" stroke="#d6204e" stroke-width="4" stroke-dasharray="10 4"/>')
for n,x,y in ST: A(f'<circle cx="{X(x)}" cy="{Y(y)}" r="8.5" fill="#fff" stroke="#d6204e" stroke-width="3"/><text x="{X(x)}" y="{Y(y)+4.3}" font-size="12" font-weight="800" fill="#d6204e" text-anchor="middle">M</text>')
# labels
def lab(t,x,y,dx=0,dy=0,f='#14202c',bg='#ffffff',fs=15,dot=1):
    px,py=X(x)+dx,Y(y)+dy; w=len(t)*fs*.63+12
    if dot and (dx or dy): A(f'<path d="M{X(x)},{Y(y)}L{px},{py}" stroke="#14202c" stroke-width="1.4"/><circle cx="{X(x)}" cy="{Y(y)}" r="3.4" fill="#ffd34d" stroke="#14202c" stroke-width="1.2"/>')
    A(f'<rect x="{px-w/2:.1f}" y="{py-fs*.78:.1f}" width="{w:.1f}" height="{fs*1.5:.1f}" rx="5" fill="{bg}" fill-opacity=".93" stroke="#14202c" stroke-opacity=".35"/><text x="{px}" y="{py+fs*.36:.1f}" font-size="{fs}" font-weight="600" fill="{f}" text-anchor="middle">{escape(t)}</text>')
def head(n,t,s,x,y): 
    px,py=X(x),Y(y); w=max(len(t)*13.6,len(s)*7.7)+66; A(f'<g><rect x="{px-w/2:.0f}" y="{py-30}" width="{w:.0f}" height="60" rx="12" fill="#14202c" fill-opacity=".92"/><circle cx="{px-w/2+29:.0f}" cy="{py}" r="19" fill="#ffd34d"/><text x="{px-w/2+29:.0f}" y="{py+9}" font-size="25" font-weight="800" text-anchor="middle" fill="#14202c">{n}</text><text x="{px-w/2+56:.0f}" y="{py-3}" font-size="22" font-weight="700" fill="#fff">{t}</text><text x="{px-w/2+56:.0f}" y="{py+18}" font-size="14" fill="#cfe3ee">{s}</text></g>')
def pin(x,y,t,f): A(f'<circle cx="{X(x)}" cy="{Y(y)}" r="10" fill="{f}" stroke="#fff" stroke-width="2"/><text x="{X(x)}" y="{Y(y)+4.6}" font-size="13" font-weight="800" fill="#fff" text-anchor="middle">{t}</text>')
exec(open(S+'labels.py').read())
A('</svg>'); open(S+'newmap.svg','w').write(''.join(o))
bad=[t for t in Bl if t[0].intersects(rw.buffer(30))]; print('on runway',len(bad))
