"""Where do you dig?"""
from assets import *
from film import shot
TOK,NYC,MAD=(35.7,139.7),(40.7,-74.),(40.2,-4.2)
def room(sc,col='#120f12',glow='#3c2c26',amb=.26): studio(sc,col,glow,y=-9,floor=False,k=.42); sc.amb('#4a4448',amb*1.3); sc.vol(.0065,(1,1,1),steps=8,mx=14)
def orbit(t,*k):
    """camera on a path given as (time,lat,lon,distance)"""
    c=curve(*[(q[0],q[1:]) for q in k])(t); return gcam(*c)
@shot('b1','@b',-.1)
def b1(k):
    sc=k.scene(); studio(sc,'#17131a','#4a3428',y=-1.33); sc.amb('#4a3a34',.25); sc.vol(.010,steps=8,mx=14); g=Globe(sc); br=sc.mat(METAL,'#d9a850','#a87830',metal=1,rough=.25,spec=1,scale=9,bump=.02); ax=23.4*np.pi/180; a=np.linspace(-np.pi/2,np.pi/2,48); arc=np.c_[-1.13*np.cos(a),1.13*np.sin(a),0*a]; sc.inst(sc.mesh(merge(xf(geo.tube(arc,.022,12),Rz(-ax)),xf(geo.cyl(.035,.12,24),Rz(-ax)@T(0,1.13,0)),xf(geo.cyl(.035,.12,24),Rz(-ax)@T(0,-1.13,0)),xf(geo.cyl(.05,.26,28),T(-.02,-1.22,0)),xf(geo.lathe([(0,.06),(.10,.05),(.16,.02),(.42,0),(.45,-.03),(.45,-.05),(0,-.05)],56,30),T(-.02,-1.27,0)))),mat=br); d=Dust(160,3.,5,3,r=(.002,.006),a=.5,k=1.2); c=curve((0,(4.4,.1,3.4)),(k.dur*.5,(2.9,.7,2.8)),(k.dur+1,(1.75,.95,2.2)))
    def f(t): g.place(Rz(-ax)@Ry(1.1+t*.75)); p=c(t)+hand(t,.02); follow(sc,p,(0,0,0),52,40); sc.look(p,(0,.03,0),32,ap=6,foc=np.linalg.norm(p)-.95); sc.parts=d.parts(t); sc.grade(fade=1-ez(t/.5))
    return sc,f
class Skewer:
    """globe, long pin, ripples where it comes out"""
    def __init__(s,sc,frm,head='#d8321f',sea=True):
        s.sc=sc; s.g=Globe(sc); s.frm=frm; s.to=anti(frm); s.n=needle(sc,head=head); s.w=rings(sc,sc.mat(CLAY,'#cdefff',scale=30,rough=.3,spec=.6,p=(.05,),ecol='#a8e0ff',emit=.25)) if sea else []; s.g.place(np.eye(4)); s.M=onglobe(*s.to)
    def at(s,t,t0,t1,out=-1.32):
        x=ein((t-t0)/(t1-t0),1.6); tip=lerp(1.75,-1.0,x) if t<t1 else lerp(-1.0,out,back((t-t1)/.5,2.2)); s.sc.set(s.n,needle_at(s.frm,float(tip))); rings_at(s.sc,s.w,s.M,t,t1); return droplets(t,t1,160,ll(*s.to),ll(*s.to),3) if s.w else None
@shot('b2','b2',-.35)
def b2(k):
    sc=k.scene(); room(sc); S=Skewer(sc,TOK); t1=k.card('b2',1)-1.1; dots=[]; m=sc.mat(CLAY,'#ffd76a',ecol='#ffc040',emit=1.6); me=sc.mesh(geo.sphere(.0085,16)); A,B=ll(*S.to),ll(-31.5,-51.0); th=np.arccos(A@B)
    for i in range(1,12): u=i/12; p=(np.sin((1-u)*th)*A+np.sin(u*th)*B)/np.sin(th); dots.append((sc.inst(me),p)); sc.I['mat'][dots[-1][0]]=m
    d=Dust(200,3.,5,3,r=(.002,.006),a=.5,k=1.2)
    def f(t):
        sp=S.at(t,.55,t1); p=orbit(t,(0,28,112,3.5),(1.2,26,134,3.1),(t1-.7,4,230,3.3),(t1+.5,-8,284,2.9),(k.dur+.6,-2,300,2.35))+hand(t,.015); [sc.set(i,T(*(q*1.012))@Sc(max(1e-3,back((t-t1-1.3-j*.11)/.3)))) for j,(i,q) in enumerate(dots)]; at=lerp((0,0,0),ll(-32,-45,.86),ez((t-t1+.6)/2.2)); follow(sc,p,(0,0,0),50,34); sc.look(p,at,34,ap=4,foc=np.linalg.norm(p)-.98); sc.parts=allparts(d.parts(t),sp)
    return sc,f
@shot('b3','b3',-.35)
def b3(k):
    sc=k.scene(); room(sc); S=Skewer(sc,NYC); t1=k.card('b3',1)-1.0; tb=k.card('b3',1)-.10; bo=sc.inst(sc.mesh(boat()),mat=sc.mat(CLAY,'#fbf4e4',scale=6,bump=.05,rough=.85,sss=.4,p=(.08,))); M=onglobe(S.to[0]+3,S.to[1]-11.5); d=Dust(200,3.,5,3,r=(.002,.006),a=.5,k=1.2); w=rings(sc,sc.mat(CLAY,'#cdefff',scale=30,rough=.3,p=(.05,),ecol='#a8e0ff',emit=.2),2)
    def f(t):
        sp=S.at(t,.35,t1); y=1.1*(1-ein((t-tb+.35)/.35,2)) if t<tb else .012*np.sin((t-tb)*5)*np.exp(-(t-tb)*.8); sc.set(bo,M@T(0,.004+y,0)@Ry(.5+.2*np.sin(t))@Rz(.12*np.sin(t*2.4)+.35*np.exp(-max(0,t-tb)*3)*np.sin(t*9)*(t>tb))@Rx(.08*np.sin(t*1.9+1))@Sc(.13)); rings_at(sc,w,M,t,tb,.17,.8); p=orbit(t,(0,30,-104,3.3),(1.0,20,-60,3.1),(t1-.3,-12,50,3.0),(t1+.9,-26,92,2.3),(k.dur+.8,-27,103,1.85))+hand(t,.012); follow(sc,p,(0,0,0),50,34); sc.look(p,lerp((0,0,0),ll(-39,99,.93),ez((t-t1+.7)/1.9)),34,ap=5,foc=np.linalg.norm(p-ll(-39,99))); sc.parts=allparts(d.parts(t),sp,droplets(t,tb,120,M[:3,3],M[:3,1],8,.7))
    return sc,f
@shot('b4','b4',-.35)
def b4(k):
    sc=k.scene(); room(sc); g=Globe(sc); g.place(np.eye(4)); c=k.card('b4',1); gold=sc.mat(CLAY,'#ff9a2e',scale=9,bump=.08,rough=.5,spec=.4,p=(.10,),flags=VCOL,ecol='#ff8a1e',emit=.30); P=antipolys(); P=sorted(P,key=lambda q:q.centroid.x); n=8; G_=[sc.inst(sc.mesh(paper(P[i*len(P)//n:(i+1)*len(P)//n],.026,3,floor=1.0)),mat=gold) for i in range(n)]; d=Dust(200,3.,5,3,r=(.002,.006),a=.5,k=1.2)
    def f(t):
        q=ez((t-c+.5)/1.); sc.I['tint'][g.i[1]]=sc.I['tint'][g.i[2]]=1-.62*q; [sc.set(i,Sc(.965+.035*back((t-c-.1-j*.13)/.5))) for j,i in enumerate(G_)]; p=orbit(t,(0,8,60,3.6),(k.dur*.5,14,-30,3.4),(k.dur+.5,24,-120,3.2))+hand(t,.015); follow(sc,p,(0,0,0),52,36); sc.look(p,(0,0,0),36,ap=3,foc=np.linalg.norm(p)-.98); sc.parts=d.parts(t)
    return sc,f
def flag_geo(c1,c2=None,h=.17,w=.12):
    u,v=np.meshgrid(np.linspace(0,1,14),np.linspace(0,1,6)); V=np.stack([u*w,h-.004-v*w*.62,.010*np.sin(u*6)*u],-1).reshape(-1,3); f=geo.grid(14,6); g=smooth(G(V,f)); g=merge(G(V,f,N=g['N']),G(V,f[:,::-1],N=-g['N'])); y=np.tile(v.ravel(),2); C=np.where((np.abs(y-.5)<.24)[:,None],srgb(c2 or c1),srgb(c1)); g['C']=C; return merge(g,color(geo.cyl(.004,h*2,8),srgb('#c8a060')))
@shot('b5','b5',-.30)
def b5(k):
    sc=k.scene(); room(sc); g=Globe(sc); m=sc.mat(CLAY,'#ffffff',scale=20,bump=.02,rough=.7,sss=.3,p=(.05,),flags=VCOL); a=sc.inst(sc.mesh(flag_geo('#d8321f')),mat=m); b=sc.inst(sc.mesh(flag_geo('#d8321f')),mat=m); nz=anti(MAD); la=label(sc,'SPAIN',.085,'#fff4dc',emit=.35,wght=650,track=.10)[0]; lb=label(sc,'NEW ZEALAND',.064,'#fff4dc',emit=.35,wght=650,track=.10)[0];  g.pin(a,*MAD); g.pin(b,*nz); g.place(np.eye(4)); gold=sc.inst(sc.mesh(paper(antipolys(),.020,3,floor=1.0)),mat=sc.mat(CLAY,'#f5b860',scale=9,bump=.08,rough=.6,p=(.1,),flags=VCOL,ecol='#ff9a2e',emit=.06)); d=Dust(200,3.,5,3,r=(.002,.006),a=.5,k=1.2)
    def f(t): p=orbit(t,(0,6,-22,2.1),(1.1,9,-13,1.85),(1.9,-2,82,2.5),(2.7,-12,160,1.95),(k.dur+.6,-13,168,1.75))+hand(t,.01); at=lerp(ll(MAD[0]-5,MAD[1],1.03),ll(nz[0]+4,nz[1],1.03),ez((t-1.15)/1.3)); follow(sc,p,at*.6,46,34); sc.look(p,at,34,ap=5,foc=np.linalg.norm(p-at*1.05)); face(sc,la,ll(MAD[0]+7,MAD[1]-12,1.09),p); face(sc,lb,ll(nz[0]+15,nz[1]-1,1.14),p,k=max(1e-3,back((t-2.40)/.34,1.4))); sc.show(lb,t>2.40); sc.parts=d.parts(t)
    return sc,f
def turned(p): # globe turned so that point p faces +x and its far side -x
    n=ll(*p); return np.linalg.inv(frame_to(n)@Rz(np.pi/2))
@shot('b6','b6',-.35)
def b6(k):
    sc=k.scene(); room(sc); g=Globe(sc); R_=Rz(np.pi/2)@np.linalg.inv(frame_to(ll(*MAD))); br=bread(sc); pm=sc.mat(CLAY,'#ffffff',scale=10,bump=.03,rough=.55,spec=.4,p=(.07,),flags=VCOL); A=sc.inst(sc.mesh(peg_geo('#c8452f')),mat=pm); B=sc.inst(sc.mesh(peg_geo('#2f7fc4',hat='#d8a030')),mat=pm); sa,sb=sc.inst(br),sc.inst(br); tl=k.card('b6',1)+1.0; d=Dust(200,3.,5,3,r=(.002,.006),a=.5,k=1.2)
    def f(t):
        g.place(Rx(.9+.10*t)@R_); x=ez((t-tl+.55)/.55); hop=.05*bump(t,tl-1.1,tl-.8,tl-.7,tl-.4)
        for q,(i,s) in ((-1,(A,sa)),(1,(B,sb))): S=Rz(-q*np.pi/2)@T(0,1.012,0); sc.set(i,S@T(0,hop,-.085)@Rx(.35*bump(t,tl-.7,tl-.3,tl+.3,tl+.9))@Sc(.30)); sc.set(s,S@T(0,lerp(.17,.018,x),lerp(.06,.10,x))@Rx(lerp(-.5,-np.pi/2,x))@Sc(.17))
        p=curve((0,(-1.75,.75,1.35)),(1.5,(-1.55,.62,1.75)),(tl-.4,(0,.42,3.05)),(k.dur+.5,(.25,.35,3.5)))(t)+hand(t,.015); at=curve((0,(-1.12,.05,0)),(1.5,(-1.0,.03,0)),(tl-.4,(0,0,0)),(k.dur+.5,(0,0,0)))(t); follow(sc,p,(0,0,0),50,36); sc.look(p,at,33,ap=4,foc=np.linalg.norm(p-V3(-1.15*(1-ez((t-2)/2)),0,0))); sc.parts=d.parts(t)
    return sc,f
@shot('b6b','b6',6.45)
def b6b(k):
    sc=k.scene(); studio(sc,'#17131a','#4a3428',y=-1.9); sc.amb('#4a4448',.32); sc.vol(.0035,steps=8,mx=14); g=Globe(sc); br=bread(sc); a,b=sc.inst(br),sc.inst(br); R_=np.linalg.inv(frame_to(ll(*MAD))); hit=1.15; d=Dust(200,3.,5,3,r=(.002,.006),a=.5,k=1.2)
    def f(t):
        x=ein((t-hit+.75)/.75,2); s=.055*np.exp(-max(0,t-hit)*4)*np.cos(max(0,t-hit)*15)*(t>hit); y=lerp(3.4,1.03,x)-s; g.place(T(0,.05,0)@Sc(1+s*.8,1-s*1.6,1+s*.8)@Ry(t*.35)@R_); sc.set(a,T(0,.05+y+.17,0)@Ry(.35+t*.35)@Rx(-np.pi/2+.05*(1-x))@Sc(2.25)); sc.set(b,T(0,.05-y-.17,0)@Ry(.2+t*.35)@Rx(np.pi/2)@Sc(2.25)); p=curve((0,(3.6,2.9,4.2)),(1.4,(3.1,2.75,4.5)),(k.dur+.6,(1.4,2.5,5.2)))(t)+hand(t,.015)+shake(t,hit,.05,.5); follow(sc,p,(0,0,0),60,44); sc.look(p,(0,.04,0),36,ap=4,foc=np.linalg.norm(p)-1.); sc.parts=allparts(d.parts(t),droplets(t,hit,90,(0,1.05,0),(0,1,0),4,.6,1.6,3.,(.006,.016),'#e8c890',k=.9))
    return sc,f
class Little:
    """a small round world with houses and trees along the equator; its axis lies along z, so the ground runs along x"""
    def __init__(s,sc,R=6.,skip=()):
        s.sc=sc; s.R=R; s.g=Globe(sc,h=.010); v=sc.mat(CLAY,'#ffffff',scale=3,bump=.05,rough=.7,spec=.15,p=(.12,),flags=VCOL); tr=[sc.mesh(tree(i)) for i in range(3)]; ho=[sc.mesh(house(0)),sc.mesh(house(1,'#dfe8e4','#2f6f9a')),sc.mesh(house(2,'#f3d6b0','#7a8a3a'))]; bo=sc.mesh(boat()); m=landmask(); q=np.random.default_rng(6); pap=sc.mat(CLAY,'#fbf4e4',scale=6,bump=.05,rough=.85,sss=.3,p=(.08,)); s.boats=[]
        for lon in np.arange(-180,180,2.1):
            for _ in range(2):
                la=q.normal()*8.; lo=lon+q.uniform(-1,1)
                if any(abs((lo-a+180)%360-180)<b and abs(la-c)<d_ for a,b,c,d_ in skip): continue
                on=m[int((90-la)/180*1024),int((lo+180)/360*2048)%2048]; h=.010
                if on: u=q.random(); i=sc.inst(tr[q.integers(3)] if u<.72 else ho[q.integers(3)],mat=v); s.g.pin(i,la,lo,h-.001,Ry(q.uniform(0,6)),(q.uniform(.045,.075) if u<.72 else q.uniform(.045,.06)))
                elif q.random()<.16: i=sc.inst(bo,mat=pap); s.g.pin(i,la,lo,.001,Ry(q.uniform(0,6)),.032)
    def turn(s,a,at=(0,0,0)): s.g.place(T(*at)@Rx(np.pi/2)@Ry(a)@Sc(s.R))
@shot('b7','b7',-.55)
def b7(k):
    sc=k.scene(); W=Little(sc); sc.env('#0b1230','#5a3c50','#1a1420',k=.8); st=stars(700,2,-.3,300,(.3,.9),1.2); c=k.card('b7',1); lens(sc,shutter=.45)
    a=lambda t:.35+.05*t+(.0 if t<c else .62*(t-c)**2 if t<c+.6 else .2232+.744*(t-c-.6)); cam=curve((0,(.9,7.9,5.4)),(c,(.35,6.95,2.9)),(k.dur+.4,(-.2,6.62,1.75)))
    def f(t): W.turn(a(t)); p=cam(t)+hand(t,.02)+shake(t,c,.02,.6); sc.look(p,(lerp(.0,1.2,ez((t-c)/2)),6.15,-.3),48,ap=4,foc=np.linalg.norm(p-V3(0,6.1,0))); sc.light(0,'sun',dir=(.55,.55,.5),col='#ffd9a8',power=3.4,rad=.03); sc.light(1,'sun',dir=(-.7,.3,-.5),col='#5a86ff',power=1.1,rad=.2); sc.amb('#5a4a5a',.25); sc.parts=starparts(st,p)
    return sc,f
@shot('b8','b8',-.35)
def b8(k):
    sc=k.scene(); LON=24.; W=Little(sc,skip=((LON,9.,0,9.),(LON,16.,-6,5.))); st=stars(2200,2,-1.,300,(.3,.9),1.5); e=Explorer(sc,.20,res=.018); rim=sc.inst(sc.mesh(geo.torus(1.,.16,48,12)),mat=sc.mat(CLAY,'#8a6a44',scale=9,bump=.3,rough=.9,p=(.4,))); hol=sc.inst(sc.mesh(geo.cyl(1.,.02,48,0.)),mat=sc.mat(CLAY,'#000000',rough=1)); c=k.card('b8',1); sg,_=label(sc,'465 m/s',.21,'#fff2d0',wght=700,emit=.5); A0=-np.radians(LON); lens(sc,shutter=.6)
    cam=curve((0,(-1.6,6.75,2.3)),(c,(-.9,6.62,1.55)),(k.dur+.5,(.05,6.72,1.05)))
    def f(t):
        W.turn(np.pi/2+A0); w=.9*t; M=T(.10,6.055,.10); sc.set(rim,M@Sc(.21,.21,.21)); sc.set(hol,M@Sc(.20,1,.20)); e.pose(T(-.23,6.055+.21,.05)@Ry(1.0),standing(t,.35*np.sin(t*1.1)),t,wind=.75,hang=1.); x=1-ez((t-.3)/.5); y=ez((t-c+.2)/.5); face(sc,sg,(.72,6.10-.5*x-.6*y,.12),cam(t)); s=np.array([np.cos(w+.7),np.sin(w+.7),.35]); s/=np.linalg.norm(s); up=clamp(s[1]*3+.25); sc.light(0,'sun',dir=s,col=mix('#ff8a4a','#ffe6c4',clamp(s[1]*1.6)),power=3.6*up,rad=.03); sc.light(1,'sun',dir=(-.5,.6,.5),col='#5a7ae0',power=.55,rad=.2); d=clamp(s[1]*2+.3); sc.env(mix('#060a1e','#2a74c0',d*.9),mix(mix('#1a2040','#ff9a5a',clamp(s[1]*4+.8)),'#c4e2f2',clamp(s[1]*1.8)),'#141420',k=.8); sc.amb(mix('#26305a','#8a7a70',d),.28); p=cam(t)+hand(t,.012); sc.look(p,lerp((.30,6.20,-.1),(.02,6.10,.05),ez((t-c)/2)),46,ap=5,foc=np.linalg.norm(p-V3(-.1,6.2,.05))); R_=Rz(w); sc.parts=starparts(st,p,R_,k=1-.75*d,cam0=None)
        q=st[0]@Rz(.9*(t-1/24))[:3,:3].T+p; sc.parts['q']=q
    return sc,f
class Disc:
    """the Earth sliced along its equator, seen from above a pole: layers, and a straight hole from rim to rim"""
    def __init__(s,sc,h=.10):
        m=sc.mat; s.sc=sc; K=[('#8a5f3c',1.,.985),('#5f9a2c',.985,.9356),('#2a62d8',.9356,.8964),('#8a4a22',.8964,.5462),('#e8862a',.5462,.1916),('#ffe6b8',.1916,0.)]; g=[]
        for i,(c,a,b) in enumerate(K): ma=m(CLAY,c,scale=7 if i<3 else 3.2,bump=.22,rough=.75,spec=.2,p=(.42,),ecol=c,emit=[0,.03,.05,.03,.75,1.1][i]); y=h/2-.006*i; g.append(withmat(geo.lathe([(a-.004,y),(a,y-.004),(a,-h/2),(0,-h/2)] if b==0 else [(max(b-.01,0),y),(a-.004,y),(a,y-.004),(a,-h/2)],160,40),ma)); 
        for a,b in ((-1,0),): g.append(withmat(xf(geo.box(2.0,.004,.062),T(0,h/2+.0005,0)),m(CLAY,'#0a0606',rough=1)))
        for z in (-1,1): g.append(withmat(xf(geo.box(2.004,.014,.008),T(0,h/2+.003,z*.035)),m(CLAY,'#f0dcb0',scale=20,rough=.6,p=(.1,),ecol='#ffd890',emit=.22)))
        s.i=sc.inst(sc.mesh(merge(*g))); s.y=h/2
    def turn(s,a,at=(0,0,0)): s.M=T(*at)@Ry(a); s.sc.set(s.i,s.M)
def arrow(sc,col,emit=.7): m=sc.mat(CLAY,col,scale=20,rough=.4,spec=.4,p=(.04,),ecol=col,emit=emit); return sc.inst(sc.mesh(geo.box(1,1,1)),mat=m),sc.inst(sc.mesh(geo.extrude([np.array([(0,-1.),(1.7,0),(0,1.)])],1.,.06)),mat=m)
def arrow_at(sc,A,M,L,w=.02,h=.014):
    """arrow along +x of M"""
    k=max(L,1e-3); sc.set(A[0],M@T(k/2,0,0)@Sc(k,h,w)); sc.set(A[1],M@T(k,0,0)@Rx(-np.pi/2)@Sc(w*1.5,w*1.5,h)); 
@shot('b9','b9',-.35)
def b9(k):
    sc=k.scene(); room(sc,'#07090f','#141c30'); D=Disc(sc); b=sc.inst(sc.mesh(geo.sphere(.030,28)),mat=sc.mat(CLAY,'#ffc62e',scale=20,rough=.3,spec=.7,p=(.05,),ecol='#ffb020',emit=.7)); ay=arrow(sc,'#ffc62e'); aw=arrow(sc,'#7cc8ff'); c=k.card('b9',1); t0,t1=.35,c+.05; lb=[label(sc,'YOU',.105,'#ffc62e',wght=700,emit=.7)[0],label(sc,'WALL',.105,'#7cc8ff',wght=700,emit=.7)[0]]; st=stars(500,4,-1,60,(.05,.14),.9); d=Dust(160,2.,3,3,r=(.0015,.004),a=.5,k=1.2)
    def f(t):
        w=.10+.16*t; D.turn(w); x=clamp((t-t0)/(t1-t0)); r=lerp(1.0,.5,x*x*.55+x*.45); hit=t-t1; z=0 if hit<0 else .018*ez(hit/.08); M=D.M@T(r,D.y+.028,-z); sc.set(b,M); q=D.M@T(r,D.y+.06,0)@Ry(np.pi/2); L=.42; arrow_at(sc,ay,q@T(0,0,-.035),L*ez(t/.5)); arrow_at(sc,aw,q@T(0,0,.045),L*r*ez(t/.5)); FL=T(0,.01,0)@Ry(-np.pi/2+.35)@Rx(-np.pi/2); sc.set(lb[0],q@T(L+.12,0,-.10)@FL@Sc(ez((t-.5)/.4)+1e-3)); sc.set(lb[1],q@T(L*r+.10,0,.17)@FL@Sc(ez((t-.7)/.4)+1e-3)); P=(D.M@np.r_[r,D.y+.028,-.036,1])[:3]; e=D.M[:3,:3]@V3(0,0,1.); sp=droplets(hit%.42,0,70,P,e*.5+V3(0,.8,0),int(hit/.42),.55,.35,2.,(.003,.008),'#ffb050',k=4.) if hit>0 else None; p=curve((0,(1.9,2.2,1.4)),(c,(1.25,1.45,1.25)),(k.dur+.6,(1.0,.75,1.0)))(t)@Ry(w*.55)[:3,:3].T+hand(t,.01); sc.look(p,lerp(M[:3,3]*.35,M[:3,3],ez((t-1)/2.5)),36,ap=3,foc=np.linalg.norm(p-M[:3,3])); follow(sc,p,(0,0,0),34,30); sc.light(2,'point',pos=P+V3(0,.10,0),col='#ffa040',power=.10*(hit>0)*np.exp(-(hit%.42)*8),rad=.02,shadow=0); sc.parts=allparts(starparts(st,p),d.parts(t),sp)
    return sc,f
@shot('b9b','b9',5.75)
def b9b(k):
    sc=k.scene(); L=Look(sc); sh=L.shaft('rock',R=5.,seed=8); e=Explorer(sc); d=Dust(260,4.5,24,1,a=.5,k=1.2); lens(sc,shutter=.35,gimax=30,nsh=1,ngi=1); H=[.35,1.05,1.7,2.4,3.05,3.7]
    def f(t):
        sh.step(15*t+3); x=3.55; spin=0; sp=[]; sk=0
        for j,h in enumerate(H):
            u=t-h; 
            if u>0: spin+=1.15*(1-np.exp(-u*2.2)); sk=sk+shake(t,h,.10,.5)
        h=max([q for q in H if q<=t],default=H[0]-.7); n=min([q for q in H if q>t],default=H[-1]+.7); u=(t-h)/(n-h); x=3.62-1.25*4*u*(1-u)*.5; e.pose(T(x,.05*np.sin(t*3),0)@Rz(-spin*.9)@Rx(.5+spin*.7),floaty(t*2.2,3,1.6),t*2,wind=.8)
        for j,q in enumerate(H): sp.append(droplets(t,q,240,(4.35,15*(t-q),0),(-.35,.95,.1),j,6.5,3.2,3.,(.010,.030),'#ffb050',k=5.,life=.9))
        cp=V3(.5,2.2,2.5)+hand(t,.05)+sk; air(sc,'rock',cam=cp,head=e.lamp()); u=t-h; sc.light(4,'point',pos=(3.7,-.2,.5),col='#ff9a40',power=26*np.exp(-u*7)*(t>H[0]),rad=.1,shadow=0,vol=0); sc.look(cp,(2.9,-.5,-.2),60,ap=1.6,foc=np.linalg.norm(cp-V3(x,0,0))); sc.parts=allparts(d.parts(t,off=lambda q:15*q),*sp)
    return sc,f
@shot('b10','b10',-.45)
def b10(k):
    sc=k.scene(); g=Globe(sc,h=.010); v=sc.mat(CLAY,'#ffffff',scale=3,bump=.05,rough=.7,spec=.15,p=(.12,),flags=VCOL); tr=[sc.mesh(tree(i)) for i in range(3)]; ho=[sc.mesh(house(0)),sc.mesh(house(1,'#dfe8e4','#2f6f9a')),sc.mesh(house(2,'#f3d6b0','#7a8a3a'))]; m=landmask(); q=np.random.default_rng(6); fl=[sc.mesh(geo.extrude([np.array([(np.cos(a)*r,np.sin(a)*r) for a,r in zip(np.arange(9)*TAU/9,q.uniform(.7,1.1,9))])],.10,.02)) for _ in range(4)]; ic=sc.mat(SNOW,'#f4fafe',scale=6,bump=.1,rough=.7,p=(.3,)); bo=sc.mesh(boat()); pap=sc.mat(CLAY,'#fbf4e4',scale=6,bump=.05,rough=.85,sss=.3,p=(.08,))
    for lo in np.arange(-180,180,3.2):
        for _ in range(3):
            la=q.uniform(56,76); l2=lo+q.uniform(-2,2); u=q.random()
            if m[int((90-la)/180*1024),int((l2+180)/360*2048)%2048]: g.pin(sc.inst(tr[q.integers(3)] if u<.8 else ho[q.integers(3)],mat=v),la,l2,.009,Ry(q.uniform(0,6)),q.uniform(.045,.08) if u<.8 else .055)
            elif u<.10: g.pin(sc.inst(bo,mat=pap),la,l2,.001,Ry(u*50),.03)
    for i in range(260): la=90-abs(q.normal())*9-.9; lo=q.uniform(-180,180); (not m[int((90-la)/180*1024),int((lo+180)/360*2048)%2048]) and g.pin(sc.inst(fl[i%4],mat=ic),la,lo,.001,Rx(-np.pi/2)@Rz(q.uniform(0,6)),q.uniform(.012,.034))
    ax=sc.inst(sc.mesh(geo.cyl(.010,1.,16)),mat=sc.mat(CLAY,'#fff4d0',ecol='#ffd070',emit=9.)); e=Explorer(sc,.16,res=.018); base=sc.inst(sc.mesh(geo.cyl(.16,.05,48,.01)),T(0,6.03,0),mat=ic); st=stars(1600,6,-1,300,(.35,.95),1.2); c=k.card('b10',1); R=6.; lens(sc,shutter=.5); lt=sc.inst(sc.mesh(geo.torus(.20,.008,56,10)),T(0,6.06,0),mat=sc.mat(CLAY,'#fff4d0',ecol='#ffd070',emit=5.))
    def f(t):
        w=.55*t+.06*t*t; g.place(Ry(w)@Sc(R)); L=5.*ez((t-.7)/1.4); sc.set(ax,T(0,6.4+L/2,0)@Sc(1,max(L,1e-3),1)); e.pose(T(0,6.06+.168,0)@Ry(.4+.12*t),standing(t,.3*np.sin(t)),t,wind=.25,hang=1.); el=curve((0,1.30),(c-.5,.86),(k.dur+.4,.38))(t); dd=curve((0,3.9),(c-.5,3.2),(k.dur+.4,2.5))(t); az=.9+.10*t; p=V3(0,6.1,0)+V3(dd*np.cos(el)*np.cos(az),dd*np.sin(el),dd*np.cos(el)*np.sin(az))+hand(t,.015); u=lerp((-np.cos(az),.3,-np.sin(az)),(0,1,0),ez((1.25-el)/.5)); sc.env('#050817','#1c2c58','#05070f',k=.8); sc.amb('#5a6a90',.30); sc.light(0,'sun',dir=(.62,.52,.35),col='#ffe2b8',power=3.3,rad=.02); sc.light(1,'sun',dir=(-.7,.25,-.5),col='#5a8cff',power=1.4,rad=.1); sc.light(2,'point',pos=(0,6.9,0),col='#ffcf80',power=1.1,rad=.1,shadow=0,range=5); sc.look(p,(0,6.1+.15*ez((t-c)/2),0),44,ap=3.5,foc=dd,up=u); sc.parts=starparts(st,p)
    return sc,f
@shot('b11','b11',-.38)
def b11(k):
    sc=k.scene(); g=GlassGlobe(sc,emit=.02); ax=sc.inst(sc.mesh(geo.cyl(.0075,2.9,16)),mat=sc.mat(CLAY,'#fff4d0',ecol='#ffd070',emit=9.)); st=stars(1500,6,-1,300,(.35,.95),1.3); d=Dust(200,2.4,4,3,r=(.0015,.005),a=.5,k=1.3); sc.env('#04060f','#101a34','#04060f',k=.8); sc.amb('#405070',.34)
    def f(t):
        g.place(Ry(2.2+.7*t)); h=ez((t-.05)/.95); sc.set(ax,T(0,1.45*(1-h),0)@Sc(1,h+1e-3,1)); p=curve((0,(2.6,1.05,2.4)),(k.dur+.5,(3.4,.45,2.7)))(t)+hand(t,.01); follow(sc,p,(0,0,0),50,44); sc.look(p,(0,0,0),37,ap=2.5,foc=np.linalg.norm(p)-.4); sc.parts=allparts(starparts(st,p),d.parts(t))
    return sc,f
SIT={'thL':Rx(-1.50)@Rz(.05),'thR':Rx(-1.50)@Rz(-.05),'chest':Rx(.05),'shL':Rz(-.10)@Rx(-1.9),'shR':Rz(.10)@Rx(-1.9),'elL':Rx(-.75),'elR':Rx(-.75)}
@shot('b12','b12',-.45)
def b12(k):
    sc=k.scene(); m=sc.mat; q=np.random.default_rng(3); gr=m(CLAY,'#5f8a3a','#5f8a3a',scale=1.6,bump=.5,rough=1,p=(.5,)); Pn=lambda u,v:(np.cos(u*TAU)*v*60,-2.62+.9*(geo.fbm(np.stack([np.cos(u*TAU)*v*60*.09,0*u,np.sin(u*TAU)*v*60*.09],-1),3,3)*2)*clamp(v*6-.3)+1.4*clamp(v*1.6-.35)**2*3,np.sin(u*TAU)*v*60); sc.inst(sc.mesh(geo.surf(Pn,90,60)),mat=gr); wo=m(WOOD,'#c98a4e','#8a5428',scale=3,bump=.12,rough=.6,spec=.3); rp=m(CLOTH,'#e8d8b8',scale=30,bump=.05,rough=.9,p=(0,0,40,300)); v=m(CLAY,'#ffffff',scale=2.4,bump=.1,rough=.8,p=(.2,),flags=VCOL)
    fr=[xf(geo.cyl(.075,4.0,20),T(0,2.1,0)@Rz(np.pi/2))]+[xf(geo.cyl(.075,5.1,20),T(x,-.32,z*.62)@Rx(-z*.255)) for x in (-1.75,1.75) for z in (-1,1)]+[xf(geo.cyl(.05,1.25,16),T(x,-.6,0)@Rx(np.pi/2)) for x in (-1.75,1.75)]; sc.inst(sc.mesh(merge(*fr)),mat=wo); L=3.35; seat=sc.inst(sc.mesh(merge(withmat(xf(geo.box(1.0,.07,.42,.02),T(0,-L,0)),wo),*[withmat(geo.tube([(x,0,0),(x,-L,0)],.022,8),rp) for x in (-.43,.43)]))); e=Explorer(sc,1.); [sc.inst(sc.mesh(tree(i)),T(x,-2.7+.0,z)@Ry(i)@Sc(h),mat=v) for i,(x,z,h) in enumerate([(-7,-9,5),(-4.6,-12,6.5),(5.5,-10,5.2),(8.5,-8,6.2),(1.5,-16,7),(-11,-4,6),(12,-2,5.5),(-8,-15,7.5),(7,-17,7)])]; cl=m(CLAY,'#fff0dc',scale=.2,bump=.1,rough=1,sss=.6,ecol='#ffe0c0',emit=.2); [sc.inst(sc.mesh(cloud(i)),T(x,y,z)@Sc(s),mat=cl) for i,(x,y,z,s) in enumerate([(-150,30,-42,1.0),(-165,44,18,1.3),(-150,24,66,.9),(-190,62,-10,1.2)])]
    A=1.02; w=TAU/3.55; th=lambda t:A*np.cos(w*(t-.35)); hy=2.1-L*np.cos(A)+.55; hz=L*np.sin(A); dm=m(CLAY,'#fff6dc',ecol='#fff0c0',emit=1.3); ds=[sc.inst(sc.mesh(geo.sphere(.032,14)),mat=dm) for _ in range(27)]; c=k.card('b12',1)
    def f(t):
        a=th(t); M=T(0,2.1,0)@Rx(-a); sc.set(seat,M); r=dict(SIT); kk=.55*np.sin(w*(t-.35)); r['knL']=Rx(1.15+kk); r['knR']=Rx(1.15+kk); r['chest']=Rx(-.12-.25*np.sin(w*(t-.35))); r['head']=Rx(-.1); e.pose(M@T(0,-L+.23,.02),r,t*1.5,wind=.6,drift=(0,0,.5*np.sin(w*(t-.35)))); sc.env('#1f70c8','#c8e4ee','#8a9a5a',power=.62,sun=srgb('#ffc880')*.7,haze=.6,disc=0,k=1.); sc.light(0,'sun',dir=(.35,.50,.80),col='#ffd8a0',power=3.9,rad=.03); sc.light(1,'sun',dir=(.6,.4,-.6),col='#a8c8ff',power=.5,rad=.2); sc.amb('#a8b0a0',.30); sc.fog('#d8e6e4',.0022,k=.9,sky=30)
        for j,i in enumerate(ds): u=j/(len(ds)-1); sc.set(i,T(0,hy,lerp(-hz,hz,u))@Sc(max(1e-3,back((t-c+.2-u*1.1)/.3))))
        p=curve((0,(5.6,-1.6,2.9)),(k.dur*.5,(6.4,-1.3,1.0)),(k.dur+.5,(6.6,-.7,-.7)))(t)+hand(t,.03); sc.look(p,(0,.25,.10),43,ap=4,foc=6.3)
    return sc,f
@shot('b13','b13',-.4)
def b13(k):
    sc=k.scene(); studio(sc,'#0e1720','#2c5068',y=-3.0,R=16); sc.amb('#4a5a6a',.28); sc.vol(.006,steps=8,mx=22); m=sc.mat; q=np.random.default_rng(1); W=3.0
    def slab(f0,f1,mat,x0,x1,nx=60): # a block between two height functions, front and sides visible
        u=np.linspace(x0,x1,nx); g=[]; F=lambda f:(lambda a,b:(a*(x1-x0)+x0,f(a*(x1-x0)+x0,(b-.5)*W),(b-.5)*W)); top=geo.surf(F(f1),nx,30); top['F']=top['F'][:,::-1]; top['N']=-top['N']; g.append(top); 
        for z,sg in ((W/2,1),(-W/2,-1)): fr=geo.surf(lambda a,b:(a*(x1-x0)+x0,lerp(f0(a*(x1-x0)+x0,z),f1(a*(x1-x0)+x0,z),b),0*a+z),nx,14); fr['N']=np.tile([0,0,sg],(len(fr['V']),1)); fr['F']=fr['F'] if sg>0 else fr['F'][:,::-1]; g.append(fr)
        for x,sg in ((x0,-1),(x1,1)): fr=geo.surf(lambda a,b:(0*a+x,lerp(f0(x,(a-.5)*W),f1(x,(a-.5)*W),b),(a-.5)*W),30,14); fr['N']=np.tile([sg,0,0],(len(fr['V']),1)); fr['F']=fr['F'][:,::-1] if sg>0 else fr['F']; g.append(fr)
        return sc.mesh(merge(*[withmat(a,mat) for a in g]))
    n=lambda x,z,s,a,f:a*geo.fbm(np.stack(np.broadcast_arrays(np.asarray(x,float)*f,0.*np.asarray(x,float),np.asarray(z,float)*f),-1),3,s)*2; fl=lambda x,z:-2.7+0*np.asarray(x,float); sea=lambda x,z:0*np.asarray(x,float); rock1=lambda x,z:-1.95+n(x,z,1,.22,.8); rock2=lambda x,z:-.12+n(x,z,2,.30,.7)-.10*np.abs(x-4.4); ice1=lambda x,z:.07+n(x,z,5,.03,1.4); base=lambda x,z:-.03+0*np.asarray(x,float); ice2=lambda x,z:1.62+n(x,z,7,.05,.9)-.020*(x-4.4)**2
    ro=m(STRATA,'#ffffff',scale=.8,bump=.4,rough=.9,spec=.1,p=(.10,.25),tex=sc.tex(palette(ROCKC,512,3))); wa=m(WATER,'#0c4a6a','#1c86a8',scale=.7,bump=.03,rough=.08,spec=1.,flags=REFL); ic=m(ICE,'#eaf8fd','#5aa8cc','#ffffff',scale=1.1,bump=.05,rough=.25,spec=.5,sss=.5,p=(14.,),ecol='#c8f0ff',emit=.10); sn=m(SNOW,'#f4fafe',scale=2,bump=.1,rough=.8,p=(.4,))
    sc.inst(slab(fl,rock1,ro,-6.4,-1.2)); sc.inst(slab(rock1,sea,wa,-6.4,-1.2)); sc.inst(slab(base,ice1,sn,-6.4,-1.2)); sc.inst(slab(fl,rock2,ro,1.8,7.0)); I2=sc.inst(slab(lambda x,z:0*np.asarray(x,float),lambda x,z:ice2(x,z)-rock2(x,z)*0,ic,1.8,7.0)); poles=[]
    for x,y,s in ((-3.8,.07,'NORTH POLE'),(4.4,1.62,'SOUTH POLE')): st=[color(xf(geo.cyl(.045,.12,20,0.),T(0,.06+.12*j,0)),srgb('#d8321f' if j%2 else '#fbf6ea')) for j in range(6)]; poles.append((sc.inst(sc.mesh(merge(*st,color(xf(geo.sphere(.085,24),T(0,.79,0)),srgb('#e8eef2')))),mat=m(CLAY,'#ffffff',scale=9,bump=.02,rough=.3,spec=.7,p=(.05,),flags=VCOL)),label(sc,s,.26,'#fff4dc',emit=.25,wght=600,track=.10)[0],x,y))
    ln=sc.inst(sc.mesh(geo.box(1,.012,.012)),mat=m(CLAY,'#ffd76a',ecol='#ffc850',emit=2.6)); c=k.card('b13',1); d=Dust(240,6.,6,3,r=(.003,.009),a=.5,k=1.2)
    def f(t):
        g=.02+.98*back((t-c-.1)/1.5,.8); sc.set(I2,T(0,-.10,0)@Sc(1,g,1)); 
        for j,(i,la,x,y) in enumerate(poles): yy=y if j==0 else 1.62*g-.10; sc.set(i,T(x,yy,.4)); sc.set(la,T(x,yy+1.02,.4)@Sc(1,ez((t-(.2 if j==0 else c+.2))/.5)+1e-3,1))
        sc.set(ln,T(-6.6+7.*ez((t+.1)/2.4),0,W/2+.02)@Sc(14.*ez((t+.1)/2.4)+.01,1,1)); p=curve((0,(-5.6,1.0,5.6)),(c,(-1.4,1.2,7.2)),(k.dur+.6,(2.6,1.9,7.4)))(t)+hand(t,.02); at=curve((0,(-3.8,.35,0)),(c,(-.6,.25,0)),(k.dur+.6,(3.0,.55,0)))(t); follow(sc,p,at,46,34); sc.look(p,at,40,ap=4,foc=np.linalg.norm(p-at)-1.); sc.parts=d.parts(t)
    return sc,f
def climb(k,down=False):
    sc=k.scene(); L=Look(sc); sh=L.shaft('ice',flip=-1,below=.30); e=Explorer(sc); disc=sc.inst(sc.mesh(geo.cyl(1.,.02,72,0.)),mat=sc.mat(CLAY,'#ffffff',ecol='#a8d4ff',emit=2.6),mask=1); d=Dust(200,4.6,24,1,a=.5,k=1.1); lens(sc,gimax=30,nsh=1,ngi=1,shutter=.35); return sc,L,sh,e,disc,d
@shot('b14','b14',-.35)
def b14(k):
    sc,L,sh,e,disc,d=climb(k); te=k.end('b14')-.35; V0=17.; H=17.; y=lambda t:H-V0*.5*te*(1-clamp(t/te))**2*1.0
    def f(t):
        h=y(t)+44; sh.step(h); top=H+44+19.-h; far=clamp((top-19.)/60); sc.set(disc,T(0,top,0)@Sc(5.4)); r=floaty(t,4,.8); a=ez((t-te*.55)/(te*.40)); r['shR']=(Rz(-1.02)@Rx(-.25))@np.eye(4) if a<=0 else Rz(lerp(-1.02,1.25,a))@Rx(-.25*(1-a)); r['elR']=Rz(-.35*(1-a))@Rx(-.5*(1-a)); r['head']=Rx(-.45*a-.1); r['chest']=Rx(-.12)@Rz(.16*a); e.pose(T(.15,.0,0)@Ry(.4+.12*t)@Rx(-.12+.05*np.sin(t)-.42*a),r,t,wind=clamp(-.2+1.2*(1-t/te)),drift=(0,-.9*(1-clamp(t/te)),0)); cp=curve((0,(1.5,-3.9,1.3)),(te*.55,(1.9,-2.7,1.9)),(k.dur+.5,(2.7,-1.35,2.0)))(t)+hand(t,.03); air(sc,'ice',cam=cp,head=e.lamp(),key=.55); sc.light(1,'point',pos=(0,top-2,0),col='#eaf4ff',power=lerp(620,2400,far),rad=3.); sc.light(2,'point',pos=(0,-30,0),col='#1c6aa8',power=700,rad=2.5,shadow=0); sc.look(cp,(.1,lerp(1.9,2.5,ez(t/te)),0),lerp(64,70,ez(t/te)),ap=1.5,foc=np.linalg.norm(cp-e.at('head',(0,1.6,0)))); sc.parts=d.parts(t,off=lambda q:-y(q))
    return sc,f
@shot('b15','b15',-.30)
def b15(k):
    sc,L,sh,e,disc,d=climb(k); g=lambda t:.5*9.8*max(0,t-.25)**2
    def f(t):
        h=61-g(t); sh.step(h); sc.set(disc,T(0,19.+g(t),0)@Sc(5.4)); r=floaty(t+8,4,1.); a=1-ez(t/1.6); r['shR']=Rz(lerp(-1.3,1.25,a))@Rx(-.25*(1-a)); r['elR']=Rz(-.35*(1-a))@Rx(-.5*(1-a)); e.pose(T(.15,0,0)@Ry(1.45+.3*t)@Rx(-.12-.5*ez(t/2.5)),r,t+8,wind=.3+.7*ez(t/2)); cp=V3(2.7,-1.4,2.0)*(1-.06*t)+V3(0,-.35*t,0)+hand(t,.03); air(sc,'ice',cam=cp,head=e.lamp(),key=.55); sc.light(1,'point',pos=(0,17.+g(t),0),col='#eaf4ff',power=lerp(620,2400,clamp(g(t)/60)),rad=3.); sc.light(2,'point',pos=(0,-30,0),col='#1c6aa8',power=700,rad=2.5,shadow=0); sc.look(cp,(.1,2.5,0),70,ap=1.5,foc=np.linalg.norm(cp-e.at('head',(0,1.6,0)))); sc.parts=d.parts(t,off=lambda q:g(q))
    return sc,f
@shot('b16','b16',-.35)
def b16(k):
    sc=k.scene(); g=Globe(sc); R_=Sc(7.); g.place(T(0,-7.,0)@Rx(.0)@R_@Ry(1.)); st=stars(1500,6,-1,300,(.35,.95),1.3); e=Explorer(sc,.34,res=.018); sn=sc.mat(SNOW,'#f4fafe',scale=2,bump=.25,rough=.8,p=(.5,)); cap=geo.surf(lambda u,v:(7.02*np.sin(.62*v+.044)*np.cos(u*TAU),7.12*np.cos(.62*v+.044)-7.05+.05*geo.fbm(np.stack([np.cos(u*TAU)*v*9,0*u,np.sin(u*TAU)*v*9],-1),3,3)+.10*np.exp(-((v-.012)/.03)**2)-.45*clamp(v*1.4-.4)**2,7.02*np.sin(.62*v+.044)*np.sin(u*TAU)),120,60,True); cap['F']=cap['F'][:,::-1] if (cap['N'][:,1].mean()<0) else cap['F']; cap['N']=np.abs(cap['N'][:,1:2])*0+np.where((cap['N'][:,1:2]<0),-cap['N'],cap['N']); sc.inst(sc.mesh(cap),mat=sn); sc.inst(sc.mesh(geo.cyl(.30,.02,48,0.)),T(0,.03,0),mat=sc.mat(CLAY,'#000308',rough=1)); c=k.card('b16',1); to=1.15; ring=sc.inst(sc.mesh(geo.torus(.62,.012,72,10)),mat=sc.mat(CLAY,'#ffe08a',ecol='#ffd060',emit=2.4)); pole=sc.inst(sc.mesh(merge(*[color(xf(geo.cyl(.022,.10,14,0.),T(0,.05+.1*j,0)),srgb('#d8321f' if j%2 else '#fbf6ea')) for j in range(12)])),T(.95,0,-.25),mat=sc.mat(CLAY,'#ffffff',scale=9,rough=.4,spec=.5,p=(.05,),flags=VCOL))
    def f(t):
        x=clamp((t-to)/1.9); y=lerp(-.9,1.28,1-(1-x)**2)-.9*(t<to); y=y-.05*np.sin(max(0,t-to-1.9)*1.2); e.pose(T(0,y,0)@Ry(.5+.5*t)@Rx(-.05),floaty(t,2,1.),t,wind=lerp(.9,.1,x)*0,drift=(0,-.35*(1-x),0)); sc.set(ring,T(0,.94,0)@Sc(ez((t-c+.3)/.6)+1e-3)); s=seg(t,0,3.); p=curve((0,(2.5,.75,3.3)),(to+1.4,(1.9,1.5,2.9)),(k.dur+.5,(.6,1.75,3.1)))(t)+hand(t,.012); sc.env('#02040c','#0c1c3c','#04060c',k=.8); sc.amb('#4a5a80',.24); sc.light(0,'sun',dir=(-.65,.42,.55),col='#fff0d8',power=3.4,rad=.02); sc.light(1,'sun',dir=(.7,.25,-.6),col='#4a86ff',power=1.6,rad=.1); sc.look(p,lerp((0,.35,0),(0,.95,0),ez((t-to)/1.6)),40,ap=5,foc=np.linalg.norm(p-V3(0,.9,0))); sc.parts=allparts(starparts(st,p),droplets(t,to-.05,260,(0,.06,0),(0,1,0),2,1.9,.7,2.6,(.006,.018),'#eaf6ff',life=1.6,k=1.1)); sc.grade(fade=ez((t-k.dur+.45)/.45),fadecol=(.93,.97,1.))
    return sc,f
