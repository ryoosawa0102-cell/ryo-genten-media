"""Out of the ice into the polar night, the still point, the green writing, the fall again, and what is true."""
from assets import *
from film import shot,times
from looks import Look,air,lens
from sc_f import card,card_at
from sc_k import rising,seabed,Tube,bear,barber,floe,frame_to_,Lines_
from sc_j import penguin
import physics
G0=9.83; VOUT=np.sqrt(2*G0*2835.)
def top(k): return k.line('l5')
def alt(k,t): x=np.clip(top(k)-t,0,30.); return 2835.-.5*G0*x*x # metres above the ice, true to physics
def spd(k,t): return G0*max(0,top(k)-t)
# ---------- the frozen sea ----------
def floetex(n=1536,L=2400.,seed=4):
    """floes, dark leads and pale ridges; repeats every L metres"""
    from scipy.spatial import cKDTree
    q=np.random.default_rng(seed); g=(np.arange(n)+.5)/n*L; X,Y=np.meshgrid(g,g); P=np.stack([X,Y],-1); w=lambda f,s:np.stack([geo.fbm(np.stack([np.cos(X/L*TAU)*f,np.sin(X/L*TAU)*f+np.cos(Y/L*TAU)*f*1.3,np.sin(Y/L*TAU)*f],-1),4,s+j) for j in (0,7)],-1)
    def vor(c,W,s_):
        r=np.random.default_rng(s_); m=int(L/c); a=(np.stack(np.meshgrid(np.arange(m),np.arange(m)),-1).reshape(-1,2)+r.uniform(0,1,(m*m,2)))*L/m; A=np.concatenate([a+(i*L,j*L) for i in (-1,0,1) for j in (-1,0,1)]); d,ix=cKDTree(A).query((P+W).reshape(-1,2),k=2,workers=1); return (d[:,1]-d[:,0]).reshape(n,n),(ix[:,0]%(m*m)).reshape(n,n)
    W=w(6.,1)*70; e1,i1=vor(300.,W,1); e2,i2=vor(95.,W*.6,2); e3,_=vor(30.,W*.3,3); sh=q.uniform(.80,1.08,20000); t=sh[i1]*sh[i2+5000]*(.90+.25*(w(14.,3)[...,0]+.5)); lead=np.exp(-(e1/ (5.+5*np.clip(w(3.,9)[...,0]*2+.3,0,2)))**2); rg=np.exp(-(e2/5.)**2)*.30+np.exp(-(e3/2.2)**2)*.10; c=np.clip(t+rg,0,1.5)[...,None]*srgb('#e4eefa'); c=c*(1-lead[...,None]*.93)+srgb('#081a30')*lead[...,None]*.93; return dict(a=c.astype('f4'))
class Ice:
    """the pack ice at night, y=0; the hole itself is only a light on it"""
    def __init__(s,sc,n=44,L=2400.):
        m=sc.mat; s.sc=sc; tx=sc.tex(cached('floes1536',floetex)['a']); s.m=m(IMAGE,'#ffffff',tex=tx,scale=.03,bump=.2,rough=.8,spec=.12,p=(.10,.02)); g=np.arange(n)-n/2; X,Z=np.meshgrid(g,g); X,Z=X.ravel(),Z.ravel(); o=np.array([(0,0),(1,0),(1,1),(0,1)],float); V=np.stack([np.stack([(X+a)*L+.31*L,0*X,(Z+b)*L+.22*L],-1) for a,b in o],1).reshape(-1,3); F=(np.arange(n*n)[:,None,None]*4+np.array([[0,2,1],[0,3,2]])).reshape(-1,3); s.i=sc.inst(sc.mesh(G(V,F,N=np.tile([0,1.,0],(len(V),1)),UV=np.tile(o,(n*n,1)))),mat=s.m)
    def place(s,y,x=0.,z=0.): s.sc.set(s.i,T(x,y,z))
MOON=V3(-.55,.36,-.62)/np.linalg.norm((-.55,.36,-.62))
def night(sc,moon=1.,k=1.,green=0.,fog=1/5200.,d=MOON):
    """polar night: no sun, a low moon, starlight; green: light from the aurora"""
    sc.env(mix('#02040c','#03100f',green*.5),mix('#10264a','#0f3f3a',green),'#0a1626',power=.40,k=k); sc.light(0,'sun',dir=d,col='#a8c6ff',power=.62*moon,rad=.02); sc.light(1,'sun',dir=(.6,.25,.7),col='#3a62b0',power=.30*moon,rad=.3,shadow=0); sc.amb(mix('#24406e','#1e6a58',green),.22*k); sc.fog(mix('#10264a','#0f3f3a',green),fog,k=k,sky=260)
def goldhole(y,k=1.,s=26.,col='#ffa22e'):
    """the hole seen from high up: a golden star on the ice"""
    return particles(np.array([[0,y+.5,0]]*4),None,np.array([5.5,s*.6,s*1.6,s*5.]),srgb(col)*np.array([[16.],[2.4],[.17],[.022]])*k,.95,2)
@shot('l1','@l')
def l1(k):
    """the last of the water, and a thin white lid"""
    from sc_k import Tube
    sc=k.scene(); m=sc.mat; v=34.; tb=top(k)-VOUT/G0; D=v*tb+2.2; e=Explorer(sc); tu=Tube(sc); lens(sc,gimax=40,nsh=1,ngi=1,shutter=.36); du=Dust(260,4.4,26,3,a=.6,k=1.4,rmin=2.4); sn=Dust(900,30,40,7,r=(.012,.036),col='#a8d8f0',a=.5,k=.8,rmin=5.6,drift=.4); lid=sc.inst(sc.mesh(geo.lathe([(0,.0),(5.,.0),(5.,.5),(0,.5)][::-1],90,30)),mat=m(ICE,'#eafaff','#7cc8ea','#ffffff',scale=.8,bump=.08,rough=.3,spec=.4,sss=.6,p=(1.5,),ecol='#bfeaff',emit=.55)); wl=sc.inst(sc.mesh(geo.lathe([(5.,5.5),(5.,0),(60.,0)],90,30)),mat=m(ICE,'#8cd0ee','#1c6a9c','#dff6ff',scale=.5,bump=.08,rough=.2,spec=.6,sss=.5,p=(1.5,),ecol='#7ad0ff',emit=.22))
    cam=curve((0,(1.5,2.6,2.2)),(1.3,(-.9,2.2,2.8)),(2.4,(-1.7,-1.4,2.3)),(k.dur+.3,(-1.2,-3.1,1.5))); at=curve((0,(0,-.1,0)),(1.3,(0,.5,0)),(2.4,(.05,1.9,0)),(k.dur+.3,(0,3.6,0)))
    def f(t):
        y=v*t; h=D-y; sc.set(lid,T(0,h+4.9,0)); sc.set(wl,T(0,h,0)); tu.step(y); n=ez((t-tb+1.9)/1.8); e.pose(T(0,.05*np.sin(t*1.7),0)@Ry(.4+.3*t)@Rx(.06),rising(t,5),t*1.7,wind=-2.3); p=cam(t)+hand(t,.05,.35)+(.02+.07*n)*np.array([wob(t,9,1),wob(t,10,2),wob(t,8.5,3)]); sd=V3(-p[2],0,p[0]); sd/=np.linalg.norm(sd)
        sc.light(0,'point',pos=p*.45+sd*2.2+V3(0,1.6,0),col='#ffe8cc',power=34,rad=.4,vol=0,range=9); sc.light(1,'point',pos=(0,-22,0),col='#ff9a4a',power=420,rad=2.,vol=0); sc.light(2,'point',pos=(0,h-1.2,0),col='#bfeaff',power=60+1100*n,rad=1.4,shadow=0); sc.fog(mix('#02121f','#0c4a74',n),.024,k=1.); sc.env('#02101c','#062a42','#020a12',k=1.); sc.amb('#1c5a88',.16+.1*n); sc.vol(.006,(1,1,1),steps=8,mx=60); sc.look(p,at(t),lerp(60,70,n),ap=1.8,foc=np.linalg.norm(p-V3(0,.4,0))); s2=sn.parts(t,off=lambda q_:-v*q_*.8); s2=s2[s2['p'][:,1]<h-.3]; sc.parts=allparts(du.parts(t,off=lambda q_:-v*q_),s2); sc.grade(fade=ein((t-tb+.10)/.10,2),fadecol=(.95,.98,1.))
    return sc,f
class Shards:
    """bits of the lid that left the hole at the same speed: they keep him company all the way up"""
    def __init__(s,sc,n=46,R=9.,seed=3,r0=1.7):
        q=np.random.default_rng(seed); m=sc.mat; s.sc=sc; s.m=m(ICE,'#eafaff','#8fd4f0','#ffffff',scale=3.,bump=.05,rough=.12,spec=1.1,sss=.6,p=(.6,),ecol='#bfeaff',emit=.05); s.g=m(CLAY,'#d8f0ff',flags=GLASS); me=[sc.mesh(geo.rock(1.,i+60,9,.6,(1,.40+.1*(i%4),.8))) for i in range(8)]; s.it=[]
        for i in range(n): d=q.normal(size=3); d/=np.linalg.norm(d); r=r0+(R-r0)*q.random()**1.3; ax=q.normal(size=3); gl_=i%3!=0; s.it.append((sc.inst(me[i%8],mat=s.g if gl_ else s.m,mask=1 if gl_ else 7),d*r,d*q.uniform(-.02,.16)+q.normal(size=3)*.05,.035+.16*q.random()**3*(1 if r>2.6 else .4),ax,q.uniform(-1.5,1.5),q.uniform(0,6)))
        p=q.normal(size=(620,3)); p/=np.linalg.norm(p,axis=1,keepdims=True); s.gp=p*(1.3+9*q.random((620,1))**1.1); s.gv=q.normal(size=(620,3))*.07; s.gr=q.uniform(.002,.007,620); s.ph=q.uniform(0,TAU,620); s.fr=q.uniform(.6,2.2,620)
    def step(s,x,spin,keep=0.):
        """x: seconds before (negative) the still moment"""
        for i,p,v,z,ax,w,a in s.it: P=p+v*x; r=np.linalg.norm(P[[0,2]]); s.sc.set(i,T(*P)@axang(ax,a+w*spin)@Sc(z))
    def glitter(s,x,spin,col='#cfe6ff',k=1.,cam=None):
        tw=np.maximum(0,np.sin(s.ph+spin*s.fr*2.4))**10; P=s.gp+s.gv*x; return particles(P,None,s.gr*(1+1.2*tw),srgb(col)*((.20+7.*tw)*k)[:,None],.95,True)
@shot('l1b','@l',3.10)
def l1b(k):
    """from the ice: a night with nothing in it, then a gun going off"""
    sc=k.scene(); m=sc.mat; I=Ice(sc); tb=top(k)-VOUT/G0; st=stars(1700,4,ymin=-.02,R=20000.,r=(.7,1.7),k=1.3); q=np.random.default_rng(6); im=m(ICE,'#eaf6ff','#8cc4e4','#ffffff',scale=.7,bump=.08,rough=.25,spec=.5,sss=.5,p=(1.2,),ecol='#a8dcff',emit=.03); rk=[sc.mesh(geo.rock(1.,i+20,16,.45,(1,.7,1))) for i in range(7)]; CP=V3(26.,1.7,104.); fw=-CP*(1,0,1); fw/=np.linalg.norm(fw); sd=np.cross(fw,(0,1,0))
    for i in range(120): # ridges of broken ice between us and the hole
        a=q.uniform(-1,1); r=np.exp(q.uniform(np.log(9),np.log(420))); c=CP*(1,0,1)+fw*r+sd*a*r*1.0; w=.5+.030*r; 
        if np.hypot(c[0],c[2])<14: continue
        [sc.inst(rk[(i+j)%7],T(c[0]+q.normal()*w*2.6,-.1,c[2]+q.normal()*w*.9)@Ry(q.uniform(0,6))@Rz(q.uniform(-.5,.5))@Sc(q.uniform(.25,1.)*(.35+.016*r)),mat=im) for j in range(4)]
    I.place(0.); us=sc.inst(sc.mesh(geo.sphere(1.,16)),mat=m(CLAY,'#ffd070',ecol='#ffe0a0',emit=12.)); n=5200; U=q.random((n,6)); an=U[:,0]*TAU; D0=np.c_[np.cos(an),0*an,np.sin(an)]; r0=4.8*np.sqrt(U[:,4]); vy=10+150*U[:,1]**1.7*(1-.35*r0/4.8); vr=(.6+7.*U[:,3]**2)*(1-.55*U[:,1]); dr=.10+.55*U[:,5]
    m_=1100; W=q.random((m_,5)); wa=W[:,0]*TAU; wd=np.c_[np.cos(wa),0*wa,np.sin(wa)]; wr=4.6*np.sqrt(W[:,1]); wv=8+118*W[:,2]**1.5; wo=(.8+5.5*W[:,3])*(1-.5*W[:,2]); wk=.55+.35*W[:,4]
    def fly(x,D_,r_,v_,o_,d_): x=max(x,0.); e_=(1-np.exp(-d_*x))/d_; vt=G0/d_; return D_*(r_+o_*e_)[:,None]+np.c_[0*r_,(v_+vt)*e_-vt*x,0*r_]
    def f(t):
        x=t-tb; w=float(x>0); h=VOUT*max(x,0)-.5*G0*max(x,0)**2; night(sc,1.15,1.05); gl=np.exp(-max(x,0)*.8)*w; pre=ez(t/.08); sc.light(2,'point',pos=(0,7+min(h,60)*.4,0),col='#ffb858',power=30*pre+9000*gl+700*w,rad=3.,shadow=0); sc.light(3,'point',pos=(0,h+1,0),col='#ffd898',power=5200*np.exp(-h/200)*w,rad=1.,shadow=0); sc.set(us,T(0,h,0)@Sc((1.+h*.0030) if w else 1e-3))
        d=np.hypot(CP[0],CP[2]); el0=.235; el=lerp(el0,min(np.arctan2(h,d)-.10,1.22),ez5((x-.42)/1.35)) if w else el0; p=CP+hand(t,.06,.3)+shake(t,tb+.30,.30,1.5,8)+sd*.9*t; p[1]=max(p[1],.6); sc.look(p,p+fw*np.cos(el)+V3(0,np.sin(el),0),58,ap=0); parts=[starparts(st,p)]
        if w:
            C=fly(x,wd,wr,wv,wo,wk); hot=(np.exp(-np.maximum(C[:,1],0)/34.)*np.exp(-x*.42)+.55*np.exp(-np.abs(C[:,1]-h)/22.))[:,None]; ok=C[:,1]>-2; sz=(1.6+4.6*(1-np.exp(-x*.9)))*(.55+.9*W[:,4]); parts.append(particles(C[ok],None,sz[ok],(srgb('#ffb450')*1.15*hot+srgb('#9cc0ee')*.15)[ok],.10*np.exp(-x*.10),False))
            P=fly(x,D0,r0,vy,vr,dr); Q=fly(x-1/24,D0,r0,vy,vr,dr); ok=P[:,1]>-.1; hb=np.exp(-P[:,1:2]/40.)*np.exp(-x*.4); parts.append(particles(P[ok],Q[ok],(.10+.34*U[:,5]**5)[ok],(srgb('#ffd088')*2.6*hb+srgb('#b8d4f8')*.42)[ok],.95,False)); a2=np.arange(260)*2.39996; rg=5+34*(1-np.exp(-x*1.3))*np.sqrt((a2*.37)%1); G_=np.c_[rg*np.cos(a2),.6+1.4*x*np.exp(-rg/20.),rg*np.sin(a2)]; parts.append(particles(G_,None,1.4+2.8*(1-np.exp(-x)),srgb('#ffc880')*.55*np.exp(-x*.9)*np.exp(-rg/18.)[:,None]+srgb('#a8c8f0')*.15,.10*np.exp(-x*.5),False)); parts.append(particles(np.array([[0,h,0]]*2+[[0,3.,0]]),None,np.array([5.+h*.028,16.+h*.085,46.]),srgb('#ffc870')*np.array([[2.6],[.50],[.55*np.exp(-x*.5)]]),.95,2))
        sc.parts=allparts(*parts); sc.grade(expo=1.1)
    return sc,f
def pov(k,sc,e,t,p,at,fov,sh=None,st=None,du=None,glow=1.,ap=2.,foc=None,roll=0.,extra=(),rot=None):
    """common part of every shot that rides with him: the ice at its true distance, streaming frost, stars"""
    h=alt(k,t); x=t-top(k); v=spd(k,t); sc.look(p,at,fov,roll,ap=ap,foc=np.linalg.norm(p-V3(0,.4,0)) if foc is None else foc); a=[starparts(st,p,rot)] if st else []
    if du: s=min(1.,(v+.0)/30.); a.append(du.parts(t,off=lambda q:-alt(k,q),k=1.+v/22.))
    if sh: sh.step(x,x); a.append(sh.glitter(x,x*1.0))
    a.append(goldhole(-h-1.1,glow,18+h*.012)); sc.parts=allparts(*a,*extra); return h,x,v
@shot('l2','l2',-.45)
def l2(k):
    """looking back down at the ice"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,40,9.,3,2.2); st=stars(1300,4,ymin=-.02,R=20000.,r=(.6,1.5),k=1.4); du=Dust(260,5.5,30,3,r=(.002,.006),a=.8,k=3.2,rmin=1.3); lens(sc,shutter=.40); cam=curve((0,(.8,2.5,1.0)),(k.dur*.5,(-.8,2.5,1.4)),(k.dur+.4,(-1.9,1.5,1.7))); at=curve((0,(.0,-1.6,.0)),(k.dur*.5,(.1,-1.0,0)),(k.dur+.4,(.1,.3,0))); q=np.random.default_rng(2); n=200; a=q.uniform(0,TAU,n); r=q.uniform(0,1,n)**.6; pr=np.c_[r*np.cos(a),q.uniform(0,1,n)**2,r*np.sin(a)]
    def f(t):
        h=alt(k,t); I.place(-h-1.1); night(sc,1.2,1.05); e.pose(T(0,.04*np.sin(t*1.7),0)@Ry(.35+.4*np.sin(t*.4))@Rx(.08),rising(t,5),t*1.6,wind=-2.3); p=cam(t)+hand(t,.05,.35)+.012*np.array([wob(t,8,1),wob(t,9,2),wob(t,8.5,3)])*(1-t/k.dur); sc.light(2,'point',pos=(0,-9,1.),col='#ffb858',power=lerp(420,40,ez(t/3.5)),rad=1.,shadow=0); sc.light(3,'point',pos=p*.7+V3(1.4,1.2,.8),col='#cfe0ff',power=9.,rad=.4,shadow=0); x=t-top(k)+VOUT/G0; C=pr*(30+20*x,60+40*x,30+20*x)*(1,np.exp(-x*.12),1)+(0,-h-1.1,0); cl=particles(C,None,(15+12*x)*(.6+.8*r),srgb('#ffa83c')*.021*np.exp(-pr[:,1:2]*2.5)*np.exp(-x*.10),.95,2); pov(k,sc,e,t,p,at(t),lerp(64,58,t/k.dur),sh,st,du,1.6,extra=(cl,))
    return sc,f

@shot('l3','l3',-.45)
def l3(k):
    """why it is winter up here: the same Sun, the other end of a leaning planet"""
    sc=k.scene(); m=sc.mat; G=Globe(sc); tilt=np.radians(23.44); A=Rz(tilt); N_=A[:3,1]; st=stars(1500,8,R=400.,r=(.3,1.1),k=1.3); sun=V3(3.95,-1.30,-.55); sd=sun/np.linalg.norm(sun); sm=m(CLAY,'#ffd060',scale=3,bump=.05,ecol='#ffb52a',emit=2.6,p=(.1,)); s0=sc.inst(sc.mesh(geo.sphere(.62,50)),mat=sm); ray=sc.mesh(merge(*[xf(geo.extrude([np.array([(-.11,.74),(.11,.74),(0,1.10 if i%2 else .98)])],.05,.008),Rz(i*TAU/16)) for i in range(16)])); s1=sc.inst(ray,mat=m(CLAY,'#ffb52a',scale=3,bump=.05,ecol='#ff9a1a',emit=1.6)); vm=m(CLAY,'#ffffff',scale=6,bump=.05,rough=.7,spec=.2,sss=.15,p=(.05,),flags=VCOL); pg=sc.mesh(penguin()); q=np.random.default_rng(4)
    for i in range(7): G.pin(sc.inst(pg,mat=vm),-90+q.uniform(3.4,7.5),i*51+q.uniform(-14,14),.012,Ry(q.uniform(0,6)),q.uniform(.058,.074))
    br=sc.mesh(barber(1.2,.09)); G.add(sc.inst(br,mat=vm),T(.07,-1.012,.0)@Rx(np.pi)@Sc(.16)); G.add(sc.inst(br,mat=vm),T(-.07,1.0,.0)@Sc(.16)); fm=[sc.mesh(xf(floe(i),Rx(-np.pi/2))) for i in range(6)]; im=m(CLAY,'#f4fbff',scale=2.,bump=.12,rough=.55,spec=.3,sss=.35,p=(.05,))
    for i in range(70): r=q.uniform(.03,.26)**1; a=q.uniform(0,TAU); n=V3(np.sin(r)*np.cos(a),np.cos(r),np.sin(r)*np.sin(a)); G.add(sc.inst(fm[i%6],mat=im),frame_to_(n)@T(0,1.001,0)@Ry(a*3)@Sc(q.uniform(.020,.050)))
    e=Explorer(sc,.125,res=.024); ln=sc.inst(sc.mesh(geo.cyl(.010,1.,16)),mat=m(CLAY,'#ffd890',ecol='#ffb040',emit=5.)); c1=k.card('l3',1); cam=curve((0,(-.55,-1.75,2.35)),(1.3,(-.75,-1.35,2.75)),(c1+.7,(-1.35,1.15,2.55)),(k.dur+.4,(-1.10,1.70,1.75))); at=curve((0,(1.00,-1.02,0)),(1.3,(.80,-.85,0)),(c1+.7,(-.30,.92,0)),(k.dur+.4,(-.44,1.18,0)))
    def f(t):
        G.place(A@Ry(.4+.10*t)); sc.set(s0,T(*sun)); p=cam(t)+hand(t,.008); face(sc,s1,sun,p,1.); sc.I['m'][s1]=(sc.I['m'][s1].reshape(3,4)@Rz(.25*t)).ravel(); y=1.36+.05*eout(t/k.dur); sc.set(ln,A@T(0,(1.0+y-.15)/2,0)@Sc(1,y-1.15,1)); e.pose(A@T(0,y,0)@Ry(-.5),rising(t,2),t,wind=-2.); sc.env('#02040c','#0a1430','#02040c',k=.6); sc.light(0,'sun',dir=sd,col='#ffdfa8',power=4.8,rad=.03); sc.light(1,'sun',dir=(-.75,.35,.55),col='#5a80c8',power=.42,rad=.2,shadow=0); sc.light(2,'point',pos=N_*1.30+V3(-.1,.05,.42),col='#cfe0ff',power=.075,rad=.05); sc.amb('#28427a',.24); sc.look(p,at(t),42,ap=2.4,foc=np.linalg.norm(p-(-N_*1.05 if t<c1-.1 else N_*1.2))); sc.parts=starparts(st,p)
    return sc,f
@shot('l3b','l3',3.10)
def l3b(k):
    """no sunrise anywhere: all round the horizon, dark"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,40,9.,3,2.2); st=stars(1700,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.5); du=Dust(260,5.5,30,3,r=(.002,.006),a=.8,k=3.2,rmin=1.3); lens(sc,shutter=.26)
    def f(t):
        h=alt(k,t); I.place(-h-1.1); night(sc,1.2,1.05); r_=rising(t,7,.8); r_['head']=Ry(.75*np.sin(t*.95-.7))@Rx(.02); e.pose(T(0,.04*np.sin(t*1.5),0)@Ry(-.55+.10*t),r_,t*1.3,wind=-1.6); a=lerp(-.60,.62,ez(t/(k.dur+.5))); p=V3(2.35*np.sin(a),.75-.10*t,2.35*np.cos(a))+hand(t,.05,.3); d=p/np.linalg.norm(p); sc.light(3,'point',pos=p*.8+V3(1.2*np.cos(a),1.3,-1.2*np.sin(a)),col='#cfe0ff',power=7.5,rad=.4,shadow=0); sc.light(2,'point',pos=(0,-8,0),col='#ffb858',power=26,rad=1.,shadow=0); pov(k,sc,e,t,p,(0,.42,0),56,sh,st,du,1.3)
    return sc,f
@shot('l4','l4',-.45)
def l4(k):
    """slower, and slower, until the frost in the air stands still"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,48,8.,3,1.7); st=stars(1700,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.5); du=Dust(380,5.5,30,3,r=(.002,.006),a=.8,k=3.2,rmin=1.0); lens(sc,shutter=.45); cam=curve((0,(1.5,-2.0,2.1)),(k.dur*.42,(-1.3,-.6,2.5)),(k.dur*.8,(-2.5,1.5,1.7)),(k.dur+.4,(-1.7,2.1,1.7))); at=curve((0,(0,.9,0)),(k.dur*.42,(0,.55,0)),(k.dur*.8,(0,.10,0)),(k.dur+.4,(0,-.05,0)))
    def f(t):
        h=alt(k,t); I.place(-h-1.1); night(sc,1.2,1.05); w=ez(t/k.dur); a=rising(t*.8,3); b=STILL(t*.6); r_={j:blend(a[j],b[j],w) for j in a}; e.pose(T(0,.05*np.sin(t*1.2),0)@Ry(.3+.10*t),r_,t*(1.4-.7*w)*.9,wind=lerp(-2.0,.05,w)); p=cam(t)+hand(t,.04,.28); sc.light(3,'point',pos=p*.7+V3(1.4,1.5,.6),col='#cfe0ff',power=9.,rad=.4,shadow=0); sc.light(2,'point',pos=(0,-8,0),col='#ffb858',power=22,rad=1.,shadow=0); pov(k,sc,e,t,p,at(t),54,sh,st,du,1.4)
    return sc,f
def blend(A,B,w):
    """between two joint rotations"""
    from scipy.spatial.transform import Rotation as Ro,Slerp
    M=np.eye(4); M[:3,:3]=Slerp([0,1],Ro.from_matrix(np.stack([A[:3,:3],B[:3,:3]])))(clamp(w)).as_matrix(); return M
def STILL(t):
    """upright and at rest, as if standing on something"""
    q=lambda f,p,a:a*np.sin(t*f+p); return {'hip':Rx(0.),'chest':Rx(-.04+q(.7,0,.015)),'head':Rx(-.05+q(.5,1,.03))@Ry(q(.31,.4,.12)),'shL':Rz(.38+q(.6,.3,.05))@Rx(-.16),'shR':Rz(-.10+q(.55,1.3,.05))@Rx(-.05),'elL':Rz(.30)@Rx(-.62+q(.6,.9,.05)),'elR':Rz(-.16)@Rx(-.55+q(.65,2,.05)),'haL':Rx(-.30),'haR':Rx(-.25),'thL':Rx(-.05+q(.5,.7,.03))@Rz(.03),'thR':Rx(-.12+q(.45,2.6,.03))@Rz(-.03),'knL':Rx(.12),'knR':Rx(.26),'foL':Rx(.16),'foR':Rx(.22)}
@shot('l5','l5',-.45)
def l5(k):
    """thirty-eight minutes, eleven seconds: everything stops"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,48,8.,3,1.7); st=stars(1700,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.5); du=Dust(420,5.5,30,3,r=(.002,.006),a=.8,k=3.2,rmin=.8); T_=top(k); lens(sc,shutter=.12); cam=curve((0,(.95,.95,1.75)),(k.dur*.5,(.35,.80,1.45)),(k.dur+.4,(-.35,.66,1.30))); at=curve((0,(0,.45,0)),(k.dur*.5,(.02,.52,0)),(k.dur+.4,(.03,.54,0)))
    def f(t):
        x=min(t,T_)+.02*max(0,t-T_); h=alt(k,x); I.place(-h-1.1); night(sc,1.2,1.05); s_=t*.6; e.pose(T(0,.03*np.sin(x*1.2),0)@Ry(.42),STILL(s_),x*.7*.9+3.,wind=.05); p=cam(t)+hand(t,.02,.2); sc.light(3,'point',pos=p*.7+V3(1.1,1.2,.5),col='#dfeaff',power=5.4,rad=.3,shadow=0); sc.light(2,'point',pos=(0,-8,0),col='#ffb858',power=18,rad=1.,shadow=0); sc.look(p,at(t),44,ap=4.2,foc=np.linalg.norm(p-V3(0,.55,.1))); sh.step(x-T_,x-T_); sc.parts=allparts(starparts(st,p),du.parts(x,off=lambda q:-alt(k,q)),sh.glitter(x-T_,(x-T_)*1.+.5*t),goldhole(-h-1.1,1.4,52.))
    return sc,f
class Small:
    """the small planet: pack ice all the way round, a thin rim of air"""
    def __init__(s,sc,R=60.):
        m=sc.mat; s.sc=sc; s.R=R; tx=sc.tex(cached('floes1536',floetex)['a']); g=geo.sphere(R,200); V=g['V']; n=V/R; a=np.arccos(np.clip(n[:,1],-1,1)); az=np.arctan2(n[:,2],n[:,0]); g['UV']=np.c_[.5+.46*np.sin(np.minimum(a,1.55))*np.cos(az)/1.0,.5+.46*np.sin(np.minimum(a,1.55))*np.sin(az)]; s.i=sc.inst(sc.mesh(g),mat=m(IMAGE,'#ffffff',tex=tx,scale=.5,bump=.2,rough=.8,spec=.15,p=(.10,.02)))
    def place(s,y): s.c=V3(0,y-s.R,0); s.sc.set(s.i,T(*s.c))
    def air(s,p,k=1.,col='#5a9ae8',col2=None,n=260):
        """a soft glow along the limb seen from p"""
        d=s.c-p; D=np.linalg.norm(d); d/=D; rr=s.R*1.006; q=np.sqrt(max(D*D-rr*rr,1e-6)); cc=p+d*(q*q/D); r=rr*q/D; u=np.cross(d,(0,1,.001)); u/=np.linalg.norm(u); v=np.cross(u,d); a=np.arange(n)*TAU/n; P=cc+(u*np.cos(a)[:,None]+v*np.sin(a)[:,None])*r; ok=P[:,1]>s.c[1]-.2*s.R; return particles(P[ok],None,s.R*.040,srgb(col)*.16*k,.95,True)
@shot('l6','l6',-.45)
def l6(k):
    """standing still, on top of the world"""
    sc=k.scene(); W=Small(sc,26.); e=Explorer(sc); sh=Shards(sc,60,8.,3,1.7); st=stars(2300,4,ymin=-1.,R=20000.,r=(.6,1.5),k=1.5); du=Dust(160,5.5,12,3,r=(.002,.006),a=.8,k=3.,rmin=.9); c1=k.card('l6',1); H=3.2; lens(sc,shutter=.10)
    def f(t):
        u=ez5((t-c1+1.9)/(k.dur-c1+1.7)); W.place(-H-1.1); night(sc,1.3,1.05,.0,fog=0.); a=-.35+.42*t*(1-.30*u); r=np.exp(lerp(np.log(2.4),np.log(30.),u)); el=lerp(.06,.24,u); p=V3(r*np.sin(a)*np.cos(el),.30+r*np.sin(el),r*np.cos(a)*np.cos(el))+hand(t,.02,.2); e.pose(T(0,.03*np.sin(t*.6),0)@Ry(.42),STILL(t*.6+3),5.4+t*.10,wind=.05); s_=V3(np.cos(a),0,-np.sin(a)); sc.light(3,'point',pos=p/r*min(r,2.4)*.9+s_*1.4+V3(0,1.2,0),col='#dfeaff',power=8.,rad=.3,shadow=0); sc.light(2,'point',pos=(0,-3.2,0),col='#ffb858',power=2.4,rad=.4,shadow=0); sc.look(p,(0,lerp(.40,-4.6,u**1.3),0),lerp(50,44,u),ap=lerp(3.0,.5,u),foc=r); sh.step(0,.02*t); sc.parts=allparts(starparts(st,p),W.air(p,1.),du.parts(.1*t),sh.glitter(0,t*.5),particles(np.array([[0,-H-1.05,0]]*3),None,np.array([.05,.16,.5]),srgb('#ffa22e')*np.array([[14.],[1.6],[.16]]),.95,2))
    return sc,f

# ---------- the green writing ----------
AUR=[(0.,'#2dff86',.0),(.045,'#4dff8e',1.),(.22,'#2cf59a',.62),(.48,'#1fb8a8',.26),(.72,'#6a4cff',.13),(1.,'#d8389a',.0)]
def aurcol(a): x=[q[0] for q in AUR]; c=np.array([srgb(q[1])*q[2] for q in AUR]); return np.stack([np.interp(a,x,c[:,i]) for i in range(3)],-1)
def noise1(x,seed=0): x=np.asarray(x,float); return geo.fbm(np.stack([x,0*x+seed*7.3,0*x+seed*3.1],-1),3,seed)
def curtain(P,t,H,r,seed=0,k=1.,m=8,shutter=.2,reveal=None,fine=1.,up=(0,1,0),pen=0.):
    """a hanging curtain of light. P (n,3): its lower edge; H height; reveal (n,) 0..1 how far each ray has come up"""
    n=len(P); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; x=L/H; ray=np.clip(.62+1.7*noise1(x*1.6-t*.22,seed)+.9*noise1(x*9.*fine+t*.5,seed+1),.05,1.8); h=H*np.clip(.78+1.3*noise1(x*.9+t*.16,seed+2)+.35*noise1(x*6.-t*.3,seed+3),.25,1.7); rv=np.ones(n) if reveal is None else reveal; ray=ray*rv+pen*np.exp(-((rv-.5)/.28)**2)*1.6; h=h*(.25+.75*rv); u=np.asarray(up,float); j=(np.arange(n)*.618034)%1.; a=np.r_[0,(np.arange(m-1)+1.)]/m; A2=np.clip(a[None]+np.where(a[None]>0,(j[:,None]-.5)/m,0),0,1)**1.35; B2=np.c_[A2[:,1:],np.ones(n)]; A=A2.ravel(); B=B2.ravel(); Q=np.repeat(P,m,0); hh=np.repeat(h,m); rr=np.repeat(ray,m); p0=Q+u*(hh*A)[:,None]; q0=p0+u*(hh*(B-A)/max(shutter,1e-3))[:,None]; c=aurcol((A+B)/2+.02)*rr[:,None]*k; ok=rr>.01; return particles(p0[ok],q0[ok],r*(1+1.2*A[ok]),c[ok],1.,True)
def ringpath(R,a0,a1,n,t=0.,seed=0,w=.10,f=(3.,7.,15.),y=0.):
    """a wavy path round the observer"""
    a=np.linspace(a0,a1,n); q=seed*1.7; rr=R*(1+w*(.55*np.sin(a*f[0]+q+t*.20)+.30*np.sin(a*f[1]+2*q-t*.31)+.14*np.sin(a*f[2]+3*q+t*.52))); da=.05*np.sin(a*f[1]*1.3+q+t*.2); return np.c_[rr*np.sin(a+da),0*a+y,-rr*np.cos(a+da)]
def wheel(sc,st,p,phi,trail,k=1.):
    """the stars turning about the zenith, with trails phi long"""
    d,r,c=st; n=len(d); m=1 if trail<.004 else max(2,int(trail/.045)+2); 
    if m==1: return starparts(st,p,Ry(phi),k)
    a=phi-np.linspace(0,trail,m); C,Sn=np.cos(a),np.sin(a); P=np.stack([d[:,None,0]*C+d[:,None,2]*Sn,np.repeat(d[:,1:2],m,1),-d[:,None,0]*Sn+d[:,None,2]*C],-1); sh=max(sc.f.shutter,1e-3); A=P[:,:-1].reshape(-1,3); B=P[:,1:].reshape(-1,3); w=np.tile(np.linspace(1,.35,m-1),n)[:,None]; return particles(A+p,A+(B-A)/sh+p,np.repeat(r,m-1)*.9,np.repeat(c,m-1,0)*w*k*1.5,1.,True)
POLE=lambda p,k=1.:particles(np.array([[0,20000.,0]]*3)+p,None,np.array([-2.6,-9.,-34.]),srgb('#e8f0ff')*np.array([[7.],[.55],[.09]])*k,1.,2)
def glowband(t,k=1.,R=2600.,n=90,y=60.,r=300.):
    """soft green light along the whole horizon"""
    a=np.arange(n)*TAU/n; q=.6+.8*np.clip(noise1(a*1.5+t*.05,5)+.35,0,1); return particles(np.c_[R*np.sin(a),0*a+y,-R*np.cos(a)],None,r,srgb('#30e080')*.115*k*q[:,None],1.,2)
@shot('l7','l7',-.45)
def l7(k):
    """the North Star straight overhead; then the horizon, and a green light"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,48,8.,3,1.7); st=stars(1500,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.6); lens(sc,shutter=.10); c1=k.card('l7',1); tl=c1-.62
    def f(t):
        w=ez5((t-tl)/1.7); g=ez((t-tl-.2)/2.2); I.place(-2836.); night(sc,1.2,1.05,.55*g); r_=STILL(t*.6+7); r_['head']=Rx(lerp(-.72*ez(t/.9),-.02,w)); e.pose(T(0,.03*np.sin(t*.6),0)@Ry(np.pi),r_,6.2+t*.10,wind=.05); p=V3(lerp(.35,.95,w),lerp(-.50,.72,w),lerp(1.35,2.75,w))+hand(t,.02,.2); el=lerp(1.22,.045,w); az=lerp(.05,.10,w); d=V3(np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)); sc.light(3,'point',pos=(1.7,1.7,1.9),col='#dfeaff',power=lerp(7.,3.,g),rad=.3,shadow=0); sc.light(2,'point',pos=(-1.2,.7,-3.6),col='#4affa0',power=16*g,rad=1.,shadow=0); sc.look(p,p+d,lerp(62,54,w),ap=lerp(.6,1.6,w),foc=np.linalg.norm(p-V3(0,.5,0)),up=(0,1,0)); sh.step(0,.02*t); tr=.62*ez((t-.15)/2.4)*(1-ez((t-tl+.15)/.45)); parts=[wheel(sc,st,p,.10*t+.0,tr),POLE(p,1-.8*w),sh.glitter(0,t*.5)]
        if g>0: parts+=[glowband(t,g),curtain(ringpath(1500.,-1.35,1.6,900,t,1,y=-46.),t,250.*g+1,4.6,1,.30*g,shutter=.10),curtain(ringpath(2100.,-1.5,1.4,800,t,4,y=-60.),t,280.*g+1,6.5,4,.20*g,shutter=.10)]
        sc.parts=allparts(*parts)
    return sc,f

@shot('l8','l8',-.45)
def l8(k):
    """green on a face"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,40,8.,5,1.7); st=stars(1500,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.6); lens(sc,shutter=.10)
    def f(t):
        I.place(-2836.); night(sc,.9,1.,.9); sc.f.env.aurora=.42; sc.f.env.aurorat=.30*t+2.; r_=STILL(t*.6+7); r_['head']=Rx(-.12)@Ry(.10*np.sin(t*.8)); e.pose(T(0,.03*np.sin(t*.6),0)@Ry(-.30),r_,8.+t*.10,wind=.05); p=V3(.28-.12*t,.30,1.62-.10*t)+hand(t,.012,.2); g=1+.35*noise1(np.array([t*1.3]),3)[0]*2; sc.light(3,'point',pos=(1.5,1.1,2.2),col='#6affb4',power=8.*g,rad=.6,shadow=0); sc.light(2,'point',pos=(-1.7,.9,-.6),col='#7a6aff',power=6.,rad=.4,shadow=0); sc.light(4,'point',pos=(-1.0,.5,2.0),col='#ffe6d0',power=5.5,rad=.4,shadow=0); sc.look(p,(.02,.58,0),46,ap=3.4,foc=np.linalg.norm(p-V3(0,.55,.1))); sh.step(0,.02*t); sc.parts=allparts(starparts(st,p,k=.8),glowband(t+6,.8),sh.glitter(0,t*.5,'#b8ffd8'))
    return sc,f
def fieldline(L,az,n=90,r0=.50):
    """one line of the Earth's magnet, from the iron in the south round to the iron in the north"""
    a=np.arcsin(np.sqrt(r0/L)); th=np.linspace(np.pi-a,a,n); r=L*np.sin(th)**2; return np.c_[r*np.sin(th)*np.cos(az),r*np.cos(th),r*np.sin(th)*np.sin(az)]
@shot('l8b','l8',1.10)
def l8b(k):
    """from the iron, up the way we came, to the top; and the wind from the Sun runs into it"""
    from sc_h import Section
    from sc_g import Lines,sparks,magneto
    sc=k.scene(); m=sc.mat; S_=Section(sc,step=.004); S_.place(np.eye(4)); st=stars(1500,8,R=300.,r=(.5,1.4),k=1.3); LZ=[(L,a) for L in (1.75,3.2,7.) for a in ((np.pi,0.,np.pi+.55,-.55,np.pi-.62,.62,-1.15,np.pi+1.15) if L<2 else (np.pi,0.,np.pi+.55,-.55,np.pi-.30,.30,-1.15,np.pi+1.15))]; P=np.array([magneto(fieldline(L,a)+(0,0,.045),2.2,.50) for L,a in LZ]); g1=m(CLAY,'#d8ffe8',ecol='#4affa0',emit=2.6); ln=Lines(sc,P,.0042,g1,6); q=np.random.default_rng(4); sw=[]
    for i in range(16): x0=q.uniform(-.46,.46); y0=q.uniform(-.42,.42); 
    path=sc.inst(sc.mesh(geo.cyl(.0065,2.16,14)),T(0,.02,.034),mat=m(CLAY,'#ffd890',ecol='#ffb040',emit=4.5)); e=Explorer(sc,.040,res=.03); be=sc.inst(sc.mesh(geo.sphere(.020,20)),mat=m(CLAY,'#ffffff',ecol='#ffe0a0',emit=9.)); n=900; U=q.random((n,4)); c1=k.card('l8',2); cam=curve((0,(.62,.02,1.12)),(1.6,(.30,.55,1.05)),(c1-.35,(-.18,1.22,1.62)),(k.dur+.3,(-1.0,1.35,4.5))); at=curve((0,(.10,.12,0)),(1.6,(.02,.62,0)),(c1-.35,(-.02,.96,0)),(k.dur+.3,(-.62,.36,0)))
    def wind(t): 
        x=-7.5+((U[:,0]*11+3.4*t)%11); a=U[:,1]*TAU; r0=2.9*np.sqrt(U[:,2]); r=np.sqrt(r0**2+5.4*np.maximum(0,x+2.25+.25*r0)); return np.c_[x,r*np.cos(a),r*np.sin(a)],x
    def f(t):
        g=ez(t/1.0); br=1+.25*np.sin(t*3); ln.step(P,.0042*(.6+.4*g)); y=1.115; e.pose(T(0,y,.034)@Ry(.3),STILL(t),t,wind=.05); up=lerp(-.20,1.09,ez(t/2.4)); sc.set(be,T(0,up,.040)); w=ez((t-c1+.75)/.7); p=cam(t)+hand(t,.010); sc.env('#02040c','#071026','#02040c',k=.6); follow(sc,p,at(t),16,14); sc.light(3,'point',pos=(0,up,.22),col='#ffd890',power=.10,rad=.03,shadow=0); sc.light(4,'point',pos=(0,1.25,.25),col='#5affa8',power=.30*w,rad=.08,shadow=0); sc.look(p,at(t),40,ap=2.2,foc=np.linalg.norm(p-at(t))); X,x=wind(t); Y,_=wind(t-1/24); ok=(x<3.2)&(np.abs(X-Y).max(1)<1.); wd=particles(X[ok],Y[ok]*1.+(Y[ok]-X[ok])*1.2,.013,srgb('#ffc048')*9.*w*np.clip((3.2-x[ok])/2,0,1)[:,None],.95,True) if w>0 else None; a=np.linspace(0,TAU,300); rp=np.c_[.30*(1+.05*np.sin(a*5+t))*np.cos(a),0*a+.965,.30*(1+.05*np.sin(a*5+t))*np.sin(a)]; au=curtain(rp,t*2,.16,.0050,2,1.1*w*br,6,sc.f.shutter); sp=sparks(P,t,int(420),5,.28,.012,.0085,'#d0ffe4',4.); sp2=sparks(P[8:,45:],t,260,9,.9,.02,.009,'#fff0b0',5.*w) if w>0 else None
        sc.parts=allparts(starparts(st,p),wd,sp,sp2,au)
    return sc,f
def script(n=2000,R=1900.):
    """the line it writes: loops, like a signature by a hand that never lifts the pen"""
    q=np.linspace(0,1,1200); N=6; ph=TAU*N*q; A=np.interp(q*N,[0,.5,1.5,2.5,3.5,4.5,5.5,6.],[1.,1.,.42,.50,.95,.40,.52,.30]); x=q+(.052+.030*A)*-np.sin(ph)*1.25; y=A*(1-np.cos(ph))/2; x=x+.10*y; e=np.linspace(0,1,260)[1:]; x=np.r_[x,x[-1]+.10*np.sin(e*np.pi*.62)-.98*e**1.25]; y=np.r_[y,y[-1]-.20*np.sin(np.minimum(e*3,1)*np.pi/2)-.05*np.sin(e*np.pi)]; d=np.r_[0,np.cumsum(np.hypot(np.diff(x)*1.7,np.diff(y)*.55))]; u=np.linspace(0,1,n); x=np.interp(u*d[-1],d,x); y=np.interp(u*d[-1],d,y); az=np.radians(-41+80*x); el=np.radians(15.5+21*y); return u,np.c_[R*np.sin(az)*np.cos(el),R*np.sin(el),-R*np.cos(az)*np.cos(el)]
@shot('l8c','l8',6.70)
def l8c(k):
    """writing on the sky"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,40,8.,3,1.7); st=stars(1500,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.5); lens(sc,shutter=.10); u,P0=script(); T0=.10; T1=k.dur-.85
    def f(t):
        I.place(-2836.); g=ez(t/2.6); night(sc,.85,1.,.95); fr=1.06*ez((t-T0)/(T1-T0)*.5+.0)*2 if False else 1.10*(1-(1-clamp((t-T0)/(T1-T0)))**1.35); r_=STILL(t*.6+9); r_['head']=Rx(-.32)@Ry(lerp(.45,-.42,clamp(fr))); e.pose(T(0,.03*np.sin(t*.6),0)@Ry(np.pi),r_,9.+t*.10,wind=.05); p=V3(.35-.12*t,lerp(-.35,-.15,t/k.dur),lerp(5.2,4.5,ez(t/k.dur)))+hand(t,.02,.2); P=P0+np.c_[12*np.sin(u*60+t*.9),9*np.sin(u*47-t),0*u]; rv=ez((fr-u)*14.); cu=curtain(P,t,300.,3.4,3,.62,8,sc.f.shutter,reveal=rv,pen=1.6); C_=np.r_[P[1:],P[-1:]]; cu=np.concatenate([cu,particles(P,P+(C_-P)/sc.f.shutter,4.2,srgb('#a8ffc8')*(1.5*rv*(.75+.6*noise1(u*30-t,8)))[:,None],1.,True)]); j=int(clamp(fr)*(len(u)-1)); tip=P[j]; lit=clamp(fr); sc.light(3,'point',pos=(1.6,2.4,2.6),col='#e8f4ff',power=9.,rad=.6,shadow=0); sc.light(2,'point',pos=(-1.5,1.4,-2.6),col='#4affa0',power=18*lit,rad=1.,shadow=0); sc.light(1,'sun',dir=(0,.75,-.65),col='#3aff9a',power=.40*lit,rad=.4,shadow=0)
        sc.look(p,p+V3(.02,.30,-1.),66,ap=.7,foc=np.linalg.norm(p),roll=.02*np.sin(t*.7)); tg=particles(np.array([tip,tip,tip+(0,60,0)]),None,np.array([14.,60.,190.]),srgb('#c8ffe0')*np.array([[6.],[.9],[.22]])*(fr<1.04),.95,2); far=curtain(ringpath(2600.,-1.5,1.5,700,t,4,y=-60.),t,330.,8.,4,.16,7,sc.f.shutter); sh.step(0,.02*t); sc.parts=allparts(starparts(st,p,k=.9),glowband(t+9,.9),far,cu,tg,sh.glitter(0,t*.5,'#b8ffd8'))
    return sc,f
@shot('l9','l9',-.45)
def l9(k):
    """and then, of course"""
    sc=k.scene(); I=Ice(sc); e=Explorer(sc); sh=Shards(sc,60,7.,3,1.5); st=stars(1300,4,ymin=-.05,R=20000.,r=(.6,1.5),k=1.5); lens(sc,shutter=.36); t0=k.line('l9')+.42; du=Dust(260,5.,16,3,r=(.002,.006),a=.8,k=2.4,rmin=.6)
    def f(t):
        x=max(0,t-t0); d=.5*9.83*1.5*x*x; I.place(-2836.); night(sc,1.1,1.,.6); w=ez(x/.5); a=STILL(t*.6+9); b=floaty(t*1.5,3); a['head']=Rx(.42*ez((t-.15)/.45)); r_={j:blend(a.get(j,np.eye(4)),b[j],w) for j in b}; e.pose(T(.02,-d,.0)@Ry(.5+.35*x)@Rx(.10*w+.18*x),r_,9.+t*.2+x*2.4,wind=lerp(.05,1.15,w)); fo=.78*d*ez(x/.9); p=V3(.95,1.55,1.75)+hand(t,.02,.25)-V3(.35,-.25,.75)*ez(x/1.6)-V3(0,fo,0); ty=lerp(.35,-9.,ez(x/1.5))-fo; sc.light(3,'point',pos=(1.5,1.6,1.7),col='#cfe8ff',power=8.,rad=.3,shadow=0); sc.light(4,'point',pos=(1.2,.8-d,1.2),col='#cfe8ff',power=5.*w,rad=.3,shadow=0); sc.light(2,'point',pos=(-1.8,.8,-1.),col='#4affa0',power=9.,rad=.6,shadow=0); sc.look(p,(.05,ty,.0),lerp(48,56,ez(x/1.5)),ap=1.8*(1-ez((x-.2)/.8)),foc=max(1.2,np.linalg.norm(p-V3(0,-d,0))),up=lerp((0,1,0),(-.2,1.,-.6),ez(x/1.5)))
        for (i,P,v,z,ax,wv,a_) in sh.it: sc.set(i,T(*(P-(0,d,0)))@axang(ax,a_+x*wv)@Sc(z))
        gl=sh.glitter(0,t*.5); gl['p'][:,1]-=d; gl['q'][:,1]=gl['p'][:,1]+(9.83*1.5*x/24 if x>0 else 0); sc.parts=allparts(starparts(st,p),glowband(t+12,.7),du.parts(.1*t),gl,goldhole(-2836.,1.6,52.))
    return sc,f

SUNL=V3(.80,-.42,.55)/np.linalg.norm((.80,-.42,.55))
@shot('l10','l10',-.45)
def l10(k):
    """there and back, there and back: summer at one end, winter at the other"""
    from sc_h import Section
    sc=k.scene(); m=sc.mat; S_=Section(sc,step=.004); S_.place(np.eye(4)); st=stars(1500,8,R=300.,r=(.5,1.4),k=1.3); tl=sc.inst(sc.mesh(geo.cyl(.0060,2.05,14)),T(0,0,.035),mat=m(CLAY,'#ffe8c0',ecol='#ffc870',emit=1.2)); be=sc.inst(sc.mesh(geo.sphere(.030,26)),mat=m(CLAY,'#ffffff',ecol='#ffd070',emit=10.)); vm=m(CLAY,'#ffffff',scale=6,bump=.05,rough=.7,spec=.2,sss=.15,p=(.05,),flags=VCOL); pg=sc.mesh(penguin()); PG=[(sc.inst(pg,mat=vm),a,z,s_) for a,z,s_ in ((-.13,.00,.135),(-.215,-.06,.115),(.13,-.01,.125),(.21,-.09,.140),(.055,-.17,.110))]; bb=sc.inst(sc.mesh(bear()),mat=m(CLAY,'#ffffff',scale=7,bump=.10,rough=.8,sss=.3,p=(.05,),flags=VCOL)); fm=[sc.mesh(xf(floe(i),Rx(-np.pi/2))) for i in range(6)]; im=m(CLAY,'#f4fbff',scale=2.,bump=.12,rough=.55,spec=.3,sss=.35,p=(.05,)); q=np.random.default_rng(3)
    for i in range(46): r=q.uniform(.06,.42); a=q.uniform(np.pi,TAU) if i>8 else q.choice([0.,np.pi])+q.uniform(-.1,.0); n=V3(np.sin(r)*np.cos(a),np.cos(r),min(-.02,np.sin(r)*np.sin(a))); n/=np.linalg.norm(n); sc.inst(fm[i%6],frame_to_(n)@T(0,.999,0)@Ry(a*3)@Sc(q.uniform(.022,.062)),mat=im)
    sun=V3(.62,-1.36,-.35); s0=sc.inst(sc.mesh(geo.sphere(.13,40)),mat=m(CLAY,'#ffd060',scale=3,bump=.05,ecol='#ffb52a',emit=2.6,p=(.1,))); ray=sc.inst(sc.mesh(merge(*[xf(geo.extrude([np.array([(-.11,.74),(.11,.74),(0,1.10 if i%2 else .98)])],.05,.008),Rz(i*TAU/16)) for i in range(16)])),mat=m(CLAY,'#ffb52a',scale=3,bump=.05,ecol='#ff9a1a',emit=1.6)); C0=k.t0-k.line('l10')*0; L10=k.line('l10')-59.70; X=[L10+x for x in (59.45,63.30,65.05,65.74,66.26,66.86,67.34,67.90,68.44,68.98,69.52,70.06,70.6)]; prof=physics.fall(physics.R,1.); tp=prof[:,0]/prof[-1,0]; yp=prof[:,1]/physics.R; mv=yp.max()
    def bead(t):
        if t<=X[0]: return 1.12
        j=min(np.searchsorted(X,t)-1,len(X)-2); u=(t-X[j])/(X[j+1]-X[j]); y=float(np.interp(clamp(u),tp,yp))*1.12; return y if j%2==0 else -y
    cam=curve((0,(.42,1.52,1.75)),(X[0]+1.6,(.55,.35,2.35)),(X[1]-.2,(.42,-1.42,2.05)),(X[2],(.10,.10,3.6)),(X[6],(-.25,.18,4.6)),(k.dur+.5,(-.5,.35,6.6))); at=curve((0,(0,.92,0)),(X[0]+1.6,(0,.15,0)),(X[1]-.2,(.04,-.92,0)),(X[2],(0,-.05,0)),(X[6],(0,-.12,0)),(k.dur+.5,(0,-.25,0)))
    def f(t):
        y=bead(t); sc.set(be,T(0,y,.040)); hs=sum(np.exp(-((t-x)/.16)**2) for x in X[1::2]); hn=sum(np.exp(-((t-x)/.16)**2) for x in X[2::2]); p=cam(t)+hand(t,.010); sc.set(s0,T(*sun)@Sc(1+.18*hs)); face(sc,ray,sun,p,.17*(1+.25*hs)); sc.I['m'][ray]=(sc.I['m'][ray].reshape(3,4)@Rz(.4*t)).ravel()
        for j,(i,a,z,s_) in enumerate(PG): n=V3(np.sin(a),-np.cos(a),z); n/=np.linalg.norm(n); jump=.045*hs*abs(np.sin(j*1.7+2)); sc.set(i,frame_to_(n)@T(0,1.012+jump,0)@Ry(np.pi+.45*np.sin(j*2.1)+.25*np.sin(t*2+j))@Sc(s_))
        n=V3(-.20,1,-.02); n/=np.linalg.norm(n); sc.set(bb,frame_to_(n)@T(0,1.022,0)@Ry(-np.pi/2+.2*np.sin(t))@Rx(-.25*hn)@Sc(.20)); sc.env('#02040c','#08122a','#02040c',k=.6); d=np.linalg.norm(p-at(t)); follow(sc,p,at(t),17,9); sc.light(3,'point',pos=sun+V3(0,.05,.55),col='#ffc060',power=.55*(1+2.2*hs),rad=.10,shadow=0); sc.light(4,'point',pos=(0,y,.24),col='#ffd890',power=.13,rad=.03,shadow=0); sc.light(5,'point',pos=(-.15,1.45,.35),col='#6ab0ff',power=.10+.65*hn,rad=.10,shadow=0); sc.light(6,'point',pos=(.30,-1.34,.55),col='#ffe2a8',power=.42*(1+hs),rad=.08,shadow=0); sc.look(p,at(t),40,ap=2.0,foc=np.linalg.norm(p-at(t))); Y=np.array([bead(t-j*.014) for j in range(16)]); tr=particles(np.c_[0*Y,Y,0*Y+.040],None,np.linspace(.030,.006,16),srgb('#ffc860')*np.linspace(1.6,.05,16)[:,None],.9,True); a=np.linspace(0,TAU,300); rp=np.c_[.34*(1+.05*np.sin(a*5+t))*np.cos(a),0*a+.955,.34*(1+.05*np.sin(a*5+t))*np.sin(a)]; w_=ez((t-1.)/1.); sc.parts=allparts(starparts(st,p),tr,curtain(rp,t*2,.15,.0055,2,.55*(.5+1.6*hn),6,sc.f.shutter),*[particles(np.array([[0,s_*1.12,.05]]),None,.10+.14*(1-h_),srgb(c)*1.8*h_,.95,2) for s_,h_,c in ((-1,hs,'#ffc050'),(1,hn,'#a8d8ff')) if h_>.02])
    return sc,f

@shot('l11','l11',-.45)
def l11(k):
    """the same place, as it is: nobody has dug anything"""
    from sc_c import Pole
    sc=k.scene(); P=Pole(sc,shaft=False,hole=False); m=sc.mat; from assets import spade_geo; sp=sc.inst(sc.mesh(spade_geo()),mat=m(CLAY,'#c42814',scale=6,bump=.03,rough=.30,spec=.8,p=(.06,))); y0=P.h(0,.4); sn=m(SNOW,'#e8f0f8',scale=7,bump=.5,rough=.85,p=(1.,),sss=.2); q=np.random.default_rng(3); [sc.inst(sc.mesh(geo.rock(1.,70+i,16,.35,(1,.7,1))),T(.17+q.normal()*.07,y0+.02,.45+q.normal()*.07)@Sc(q.uniform(.025,.075)),mat=sn) for i in range(11)]; cam=curve((0,(-1.55,y0+.42,3.35)),(k.dur+.4,(-.72,y0+.55,2.25))); at=(.30,y0+.42,0.)
    def f(t): P.flags(t); sc.set(sp,T(0,y0-.10,.40)@Ry(.5)@Rx(-.16)@Rz(-.10)@Sc(.1)); p=cam(t)+hand(t,.012); sc.look(p,at,46,ap=3.6,foc=np.linalg.norm(p-V3(0,y0+.3,.4))); sc.parts=allparts(P.halo(p),P.snowdrift(t+3,p,700)); sc.grade(expo=.92)
    return sc,f
@shot('l11b','l11',2.40)
def l11b(k):
    """the rock closes it, the iron fills it"""
    from sc_h import Section
    sc=k.scene(); m=sc.mat; S_=Section(sc,step=.004); S_.place(np.eye(4)); c=dict(S_.c); c.update(brid=m(GRAIN,'#8a4a22','#5a2a14','#b06a34',scale=24,bump=.03,rough=.45,spec=.4,p=(.45,.25),ecol='#ff6a1a',emit=.05,flags=WORLD),oliv=m(GRAIN,'#7fbf38','#3c8a26','#d6f27a',scale=42,bump=.02,rough=.35,spec=.5,p=(.5,.0),emit=.10,flags=WORLD),ring=m(GRAIN,'#2f72f0','#123fb4','#8cc6ff',scale=46,bump=.02,rough=.3,spec=.6,p=(.5,.0),emit=.16,flags=WORLD),outer=m(MOLTEN,scale=7.,bump=.05,rough=.4,spec=.3,p=(.70,.5),emit=1.1,flags=WORLD),inner=m(CRYSTAL,'#fff0d2','#ffd9a0',scale=16,rough=.3,spec=.6,p=(.4,.6),ecol='#ffd9a0',emit=.9,flags=WORLD)); st=stars(1500,8,R=300.,r=(.5,1.4),k=1.3); w=.030; z0=.030; sl=sc.inst(sc.mesh(geo.box(2*w,2.004,.012,.002)),T(0,0,z0),mat=m(CLAY,'#0a0504',scale=8,rough=.9)); ed=m(CLAY,'#ffe8c0',ecol='#ffc870',emit=1.6); eg=[sc.inst(sc.mesh(geo.cyl(.0032,2.004,8)),T(sx*w,0,z0+.007),mat=ed) for sx in (-1,1)]; q=np.random.default_rng(5); ck=[sc.mesh(dict(cube(1.,1.,1.),V=cube(1.,1.,1.)['V']-(0,.2,0))) for i in range(1)]+[sc.mesh(geo.rock(.62,30+i,12,.35)) for i in range(5)]; IT=[]
    for s_ in (1,-1):
        y=.552
        while y<.998:
            lay='brid' if y<.8964 else 'ring' if y<.9356 else 'oliv' if y<.990 else 'crust'; h=q.uniform(.034,.052) if lay=='brid' else .022
            for sx in (-1,1): IT.append((sc.inst(ck[q.integers(0,6)],mat=c[lay]),sx,s_*(y+q.uniform(-.006,.006)),h*1.35,.50+1.05*(y-.546)/.454+q.uniform(-.04,.04),q.uniform(-.6,.6),q.uniform(-.4,.4)))
            y+=h*.62
    mo=[sc.mesh(geo.sphere(1.,24)) for _ in range(1)]; FE=[]; y=-.53
    while y<.54:
        if abs(y)>.185:
            for sx in (-1,1): FE.append((sc.inst(mo[0],mat=c['outer']),sx,y+q.uniform(-.01,.01),q.uniform(.042,.060),1.92+.95*(1-(abs(y)-.19)/.36)*.9+q.uniform(-.05,.05)))
        y+=.030
    CR=[]; y=-.18
    while y<.19: CR.append((sc.inst(ck[q.integers(1,6)],mat=c['inner']),1 if len(CR)%2 else -1,y,.066,2.95+q.uniform(-.08,.08),q.uniform(-1,1),0.)); y+=.030
    cam=curve((0,(.55,.62,3.0)),(1.8,(.20,.30,2.55)),(k.dur+.4,(-.35,-.05,2.05))); at=curve((0,(0,.03,0)),(1.8,(0,.02,0)),(k.dur+.4,(0,.0,0)))
    def f(t):
        P=[]
        for i,sx,y,h,t0,a,b in IT+CR:
            u=back((t-t0)/.26,1.4) if t>t0 else 0; sc.show(i,u>0); 
            if u>0: sc.set(i,T(sx*lerp(w+.03,.012,u),y,z0+.006+.004*np.sin(y*90))@Rz(a+.9*(1-u)*sx)@Ry(b)@Sc(h*(.45+.55*min(u,1.05))))
            x=t-t0-.16
            if 0<x<.5: g=np.random.default_rng(int(abs(y)*9999)+(1 if sx>0 else 0)); n=9; v=g.normal(size=(n,3))*(.16,.10,.12)+(0,0,.20); P.append(particles(np.c_[g.uniform(-w,w,n),y+g.uniform(-.02,.02,n),0*g.random(n)+z0+.03]+v*x,None,.0035*(1-x/.5)+.0006,srgb('#c89a6a')*.9,.8*(1-x/.5)))
        g_=0
        for i,sx,y,h,t0 in FE:
            u=back((t-t0)/.36,1.9) if t>t0 else 0; sc.show(i,u>0); g_+=np.exp(-((t-t0-.1)/.22)**2)
            if u>0: sc.set(i,T(sx*lerp(w+.05,.014,min(u,1.1)),y,z0-.004)@Sc(h*u,h*.80*u,.011+.011*u))
        p=cam(t)+hand(t,.008)+.010*bump(t,.45,.7,1.5,1.8)*np.array([wob(t,9,1),wob(t,10,2),0]); sc.env('#02040c','#08122a','#02040c',k=.6); follow(sc,p,at(t),17,9); sc.light(3,'point',pos=(0,.0,.45),col='#ff9a3a',power=.030*g_,rad=.1,shadow=0); sc.look(p,at(t),40,ap=2.0,foc=np.linalg.norm(p-at(t))); sc.parts=allparts(starparts(st,p),*P)
    return sc,f
def pct_tex(sc):
    """a ruler for the way through the planet: 0 to a little more than 1 per cent"""
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('RGB',(260,1900),'#ead0a0'); d=ImageDraw.Draw(im); F=ImageFont.truetype(geo.FONTS+'/Jost.ttf',78); F.set_variation_by_axes([600]); q=np.random.default_rng(1)
    for i in range(300): x=q.integers(0,260); d.line([(x,0),(x+q.integers(-14,14),1900)],fill=tuple(int(c) for c in np.array([226,196,146])+q.integers(-12,12)),width=int(q.integers(1,3)))
    for c in range(0,23): y=40+c*80; L=120 if c%10==0 else 84 if c%10==5 else 50; d.rectangle([0,y-3,L,y+3],fill='#c8281a' if c==20 else '#3a2414')
    for c,s_ in ((0,'0 %'),(10,'0.5'),(20,'1 %')): d.text((132 if c!=10 else 104,40+c*80-58),s_,font=F,fill='#c8281a' if c==20 else '#3a2414')
    return sc.tex(srgb(np.asarray(im)/255.))
@shot('l11c','l11',5.90)
def l11c(k):
    """where the deepest hole ever made stops, and where one per cent is"""
    from sc_d import tundra,derrick,ROCKC as _r
    from looks import palette,ROCKC
    sc=k.scene(); m=sc.mat; studio(sc,'#0c1420','#2a4c68',y=-9.,R=16.,floor=False,k=.55); U=3.20; km=U/127.42; W=5.; HC=40*km; B,hg=tundra(sc,W=W,H=HC,n=90,seed=5); fz=W/2; y0=0.; oc=m(GRAIN,'#7fbf38','#3c8a26','#d6f27a',scale=5.5,bump=.05,rough=.30,spec=.6,p=(.5,.0),emit=.08); sc.inst(sc.mesh(geo.box(W,5.2,W,.02)),T(0,-HC-2.6,0),mat=oc); vc=m(CLAY,'#ffffff',scale=7,bump=.04,rough=.6,spec=.3,p=(.10,),flags=VCOL); dk=.62; yT=float(max(hg(x,fz-.05) for x in (-.5,-.3,-.1))); de=sc.inst(sc.mesh(derrick()),T(-.30,.0,fz-.26)@Sc(.27),mat=vc); X=-.30; L=12.262*km; st_=m(METAL,'#d4d8dc','#7a6a5c',metal=1,rough=.3,spec=1.1,scale=8,bump=.03); ho=sc.inst(sc.mesh(geo.box(1.,1.,.03,0.)),mat=m(CLAY,'#060403',rough=1.)); pi_=sc.inst(sc.mesh(geo.cyl(.011,1.,12)),mat=st_); from sc_d import tricone; tc=sc.inst(sc.mesh(tricone(st_,st_)),mat=st_); hot=m(CLAY,'#ff5a30',ecol='#ff4a20',emit=2.6); mr=m(IMAGE,'#ffffff',tex=pct_tex(sc),scale=8,bump=.02,rough=.5,spec=.4,p=(.06,)); g=geo.surf(lambda u,v:((u-.5)*.52,-v*3.8,0*u),2,2); wd=m(WOOD,'#d8b078','#a87a40',scale=4,bump=.04,rough=.5,spec=.3); sc.inst(sc.mesh(merge(withmat(xf(g,T(0,0,.031)),mr),withmat(xf(geo.box(.52,3.8,.06,.004),T(0,-1.9,0)),wd))),T(.45,.08,fz+.05)); ln=sc.inst(sc.mesh(geo.box(4.2,.016,.02,.002)),T(0,-U,fz+.01),mat=hot); rk=m(STRATA,'#ffffff',scale=2.2,bump=.35,rough=.85,p=(.11,.10),tex=sc.tex(palette(ROCKC,256,6))); q=np.random.default_rng(4); CH=[(sc.inst(sc.mesh(geo.rock(.075,90+i,14,.4,(1,.8,.7))),mat=rk),-1 if i%2 else 1,-L+.02+.036*i,.42+.09*i) for i in range(8)]; t1=.55
    cam=keys((0,(-.10,.42,4.75)),(.85,(-.16,.06,4.30)),(1.75,(.10,-3.02,4.9)),(k.dur+.4,(.20,-3.20,5.5))); at=keys((0,(-.10,.10,fz)),(.85,(-.12,-.08,fz)),(1.75,(.06,-3.30,fz)),(k.dur+.4,(.12,-3.36,fz)))
    def f(t):
        sq=ez((t-.45)/.9); sc.set(ho,T(X,yT*.0-L/2+.02,fz+.004)@Sc(.075,L,1.)); sc.set(pi_,T(X,-L/2+.10,fz+.030)@Rz(.010*np.sin(t*40)*(t>.4)*(1-ez((t-1.2)/.4)))@Sc(1,L+.02,1)); sc.set(tc,T(X,-L+.03,fz+.03)@Ry(3*min(t,.5))@Sc(.045))
        for i,sx,y,t0 in CH: u=back((t-t0)/.22,1.5) if t>t0 else 0; sc.show(i,u>0); sc.set(i,T(X+sx*lerp(.11,.030,min(u,1.08)),y,fz-.005)@Rz(y*40)@Sc(.4+.6*u))
        p=cam(t)+hand(t,.012)+.012*bump(t,.4,.6,1.1,1.3)*np.array([wob(t,9,1),wob(t,10,2),0]); r=1+1.6*np.exp(-((t-1.75)/.25)**2); sc.mats[hot]['emit']=2.2*ez((t-1.3)/.4)*r+.2; sc._md=True; follow(sc,p,at(t),30,14); sc.light(3,'point',pos=(X,.55,fz+.5),col='#ffd8a0',power=1.4,rad=.1); sc.look(p,at(t),36,ap=2.6,foc=np.linalg.norm(p-at(t)))
    return sc,f
class Viewer:
    """whoever is watching this: a chair, a table, a lamp and a film"""
    def __init__(s,sc,pic=None):
        from sc_h import seated,quad
        from PIL import Image
        m=sc.mat; s.sc=sc; s.w=seated(sc,np.eye(4),coat='#4a6a8a',hair='#3a2a20',glasses=False); wd=m(WOOD,'#8a5a30','#4a2c14',scale=4,bump=.08,rough=.45,spec=.4); br=m(METAL,'#e8bc68','#a87430',metal=1,rough=.25,spec=1.1,scale=7,bump=.02); al=m(METAL,'#c0c4ca','#8a9098',metal=1,rough=.35,spec=1.,scale=8); sh=m(CLAY,'#f2d8a0',scale=9,bump=.03,rough=.7,sss=.6,p=(.05,),ecol='#ffcf80',emit=1.1); b=lambda x,y,z,*p:xf(geo.box(x,y,z,.006),T(*p)); L=[b(.46,.04,.44,0,.45,-.02)]+[b(.035,.45,.035,sx*.20,.22,z) for sx in (-1,1) for z in (-.21,.17)]+[b(.035,.56,.035,sx*.20,.73,-.225) for sx in (-1,1)]+[b(.40,.055,.02,0,y,-.225) for y in (.62,.76,.90)]+[b(1.30,.035,.62,0,.755,.62)]+[b(.045,.74,.045,sx*.60,.37,z) for sx in (-1,1) for z in (.36,.88)]
        im=Image.open(pic or SCRATCH+'/stills/screen.png').convert('RGB').resize((960,540)); sm=m(IMAGE,'#ffffff',tex=sc.tex(srgb(np.asarray(im)/255.)),rough=.2,spec=.5,emit=1.7); s.i=[sc.inst(sc.mesh(merge(*[withmat(g,wd) for g in L]))),sc.inst(sc.mesh(merge(withmat(b(.44,.265,.012,0,0,0),al),withmat(xf(quad(.420,.236),Ry(np.pi)@T(0,0,.0075)),sm),withmat(b(.05,.14,.02,0,-.18,.01),al),withmat(b(.20,.010,.12,0,-.250,.01),al)))),sc.inst(sc.mesh(merge(withmat(geo.lathe([(0,.03),(.06,.03),(.08,.0),(0,0)],30,30),br),withmat(xf(geo.cyl(.008,.36,10),T(0,.20,0)),br),withmat(geo.lathe([(.055,.50),(.115,.33),(.110,.33),(.050,.50)],40,30),sh))))]; s.rel=[np.eye(4),T(0,1.030,.74),T(.47,.775,.60)]
    def place(s,M,t,nod=.05,look=0.):
        [s.sc.set(i,M@r) for i,r in zip(s.i,s.rel)]; s.w.step(t,look,nod,0.,M); s.scr=(M@np.r_[0,1.03,.70,1])[:3]; s.lp=(M@np.r_[.47,1.16,.60,1])[:3]
@shot('l12','l12',-.45)
def l12(k):
    """somebody is watching this, on a chair"""
    sc=k.scene(); m=sc.mat; V=Viewer(sc); studio(sc,'#0b0d14','#1a2234',y=-9.,R=16.,floor=False,k=.42); q=np.random.default_rng(3); fl=m(WOOD,'#9a6a3a','#5a3618',scale=2.2,bump=.08,rough=.5,spec=.35); pk=[]
    for i in range(30):
        x=-2.2+.15*i; z=-3.+q.uniform(-1,0)
        while z<3.2: L=q.uniform(1.2,2.2); pk.append(color(xf(geo.box(.145,.045,L-.006,.004),T(x,-.0225,z+L/2)),np.ones(3)*q.uniform(.75,1.15))); z+=L
    sc.inst(sc.mesh(merge(*pk)),mat=fl); so=m(CLAY,'#3a2618',scale=2.,bump=.6,rough=.95,p=(.5,)); rk=[sc.mesh(geo.rock(1.,i+3,16,.4)) for i in range(5)]; st=m(CLAY,'#8a7260',scale=3,bump=.3,rough=.85,p=(.4,)); [sc.inst(rk[i%5],T(q.uniform(-1.6,1.6),-.25-q.random()*2.2,q.uniform(.2,2.4))@Ry(i)@Sc(q.uniform(.03,.16)),mat=st if i%3 else so) for i in range(150)]; sc.inst(sc.mesh(geo.box(9.,5.,.1,0.)),T(0,-2.60,2.5),mat=so); ru=sc.inst(sc.mesh(geo.lathe([(0,.012),(1.12,.012),(1.15,.006),(1.15,0)],80,40)),T(0,.0,.30),mat=m(CLOTH,'#a8321f',scale=12,bump=.12,rough=.95,sss=.1,p=(0,0,60,60))); wl=sc.inst(sc.mesh(geo.box(9.,3.,.1,0.)),T(0,1.5,2.35),mat=m(CLAY,'#5a6272',scale=1.5,bump=.05,rough=.9,p=(.1,))); cam=curve((0,(-.60,1.46,-.62)),(.95,(-.62,1.32,-.86)),(1.52,(-.56,.40,-1.05)),(k.dur+.1,(-.42,-.85,-1.05))); at=curve((0,(.05,1.05,.72)),(.95,(.02,.96,.62)),(1.52,(.0,.20,.5)),(k.dur+.1,(.0,-1.0,.9))); d=Dust(100,2.,3,4,r=(.0008,.003),a=.5,k=1.3)
    def f(t): V.place(np.eye(4),t,nod=.02); p=cam(t)+hand(t,.006); sc.light(0,'point',pos=V.lp-V3(0,.04,0),col='#ffcf8a',power=4.6,rad=.07); sc.light(1,'point',pos=(0,1.05,.52),col='#6affb8',power=.35,rad=.12); sc.light(2,'point',pos=(-1.9,2.3,-1.2),col='#ffd8b0',power=7.5,rad=.4); sc.light(3,'point',pos=(p[0]-.2,-.55,p[2]+.5),col='#ffcf98',power=1.1*ez((.35-p[1])/.5),rad=.2); sc.amb('#3a4a6a',.12); sc.look(p,at(t),46,ap=2.6,foc=lerp(np.linalg.norm(p-V3(0,1.2,0)),1.7,ez((t-1.1)/.5))); sc.parts=d.parts(t,c=(0,1.2,.3)); sc.grade(fade=ein((t-k.dur+.14)/.14))
    return sc,f
@shot('l12b','l12',1.61)
def l12b(k):
    """the green, the blue"""
    sc=k.scene(); L=Look(sc); X=[(0.,'rock'),(.10,'oliv'),(.92,'ring'),(1.36,'brid')]; v=lambda t:92.*t; sh=L.shaft('rock',*[(n,v(a)) for a,n in X[1:]],R=5.,seed=3); lens(sc,shutter=.32); d=Dust(300,4.6,34,2,a=.8,k=2.,r=(.006,.016)); ed=[a for a,_ in X]+[9.]; nm=[n for _,n in X]
    def f(t):
        y=v(t); sh.step(y); i=max(j for j in range(4) if t>=ed[j]); nx=min(3,i+1); w=ez((t-ed[i+1]+.22)/.24); cp=V3(1.3*np.cos(t*1.3),4,1.3*np.sin(t*1.3)); air(sc,nm[i],nm[nx],w,cam=cp,head=(0,-60,0),vol=.010); sc.look(cp+hand(t,.02),(0,-9,0),lerp(74,84,ez(t/k.dur)),roll=t*.40,ap=1.2); sc.parts=d.parts(t,off=v); sc.grade(fade=max(1-ez(t/.12),ein((t-k.dur+.10)/.10)),fadecol=(0,0,0) if t<1 else (1,.72,.36))
    return sc,f
@shot('l12i','l12',3.11)
def l12i(k):
    """the sea of iron"""
    from sc_g import Iron
    sc=k.scene(); I=Iron(sc,7,n=13,rmin=13.,rmax=80.,floor=120.); v=46.; e=I.e
    def f(t):
        I.step(t*1.6,v*t); e.pose(T(0,900,0),{}); p=V3(2.2*np.sin(t*.9),2.+0*t,2.2*np.cos(t*.9))+hand(t,.04); I.air(p,1.+1.2*(1-ez(t/.35))); sc.light(3,'point',power=0); sc.look(p,p+V3(-.50,lerp(-.95,-.62,ez(t/k.dur)),-.62),70,roll=.35-.30*t,ap=1.,foc=20.); sc.parts=I.parts(t,lambda q:v*q); sc.grade(expo=1.+1.4*(1-ez(t/.4)),fade=max(.7*(1-ez(t/.14)),ein((t-k.dur+.14)/.14)),fadecol=(1,.95,.85) if t>.5 else (1,.72,.36))
    return sc,f
@shot('l12c','l12',4.31)
def l12c(k):
    """the place where every way is up"""
    from sc_i import Centre,sign_geo
    sc=k.scene(); C=Centre(sc); m=sc.mat; wo=m(CLAY,'#c42a18',scale=9,bump=.06,rough=.5,spec=.4,p=(.10,)); ink=m(CLAY,'#fff6e0',rough=.6,ecol='#fff0d0',emit=.35); ms=sc.mesh(sign_geo(wo,ink)); g_=(1+5**.5)/2; Dn=np.array([(0,1,g_),(0,1,-g_),(0,-1,g_),(0,-1,-g_),(1,g_,0),(1,-g_,0),(-1,g_,0),(-1,-g_,0),(g_,0,1),(g_,0,-1),(-g_,0,1),(-g_,0,-1)])/np.hypot(1,g_); Dn=Dn@(Rx(.35)@Rz(.22))[:3,:3].T; I=[sc.inst(ms) for _ in Dn]; sc.show(C.e.i,False); sc.show(C.e.gl,False); sc.show(C.e.sci,False)
    def f(t):
        p=V3(.9*np.sin(-.5+.7*t),.35-.1*t,3.3+.55*t)+hand(t,.02); C.e.pose(T(0,-40,0),{}); 
        for j,(i,D) in enumerate(zip(I,Dn)): P=D*(1.05+.35*eout(t/.7)+.04*np.sin(t*1.3+j)); z=p-P; z=z-D*(z@D); z/=np.linalg.norm(z)+1e-6; x=np.cross(D,z); M=np.eye(4); M[:3,0]=x; M[:3,1]=D; M[:3,2]=z; M[:3,3]=P; sc.set(i,M@Sc(1.15*back(t/.35+.35)))
        C.light(p,.85); sc.look(p,(0,0,0),56,.5*t,ap=2.4,foc=np.linalg.norm(p)-1.); sc.parts=allparts(C.d.parts(t*.25),particles(np.zeros((2,3)),None,np.array([.10,.42]),srgb('#ffe2a8')*np.array([[3.4],[.5]]),.95,2)); sc.grade(expo=.84,fade=1-ez(t/.16),fadecol=(1,.95,.85))
    return sc,f
@shot('l12d','l12',6.06)
def l12d(k):
    """all of it, under your chair"""
    sc=k.scene(); c=CutEarth(sc); c.place(np.eye(4)); V=Viewer(sc); st=stars(1500,5,R=300.,r=(.5,1.4),k=1.3); a=.10; K=.215; MV=T(a*.2,.992,a*.2)@Ry(np.pi/4+.55)@Sc(K); 
    def f(t):
        x=ez5((t+.25)/(k.dur-.5)); d=float(np.exp(lerp(np.log(.32),np.log(3.75),x)))*(1+.012*t); az=np.pi/4+lerp(.55,-.16,x); el=lerp(.05,.17,x); tg=V3(.05*(1-x),lerp(.02,.30,x),.05*(1-x)); p=tg+d*V3(np.cos(az)*np.cos(el),np.sin(el),np.sin(az)*np.cos(el))+hand(t,.004)*d; V.place(MV,t,nod=.08+.30*ez((t-k.dur+1.6)/.8)); sc.env('#02040c','#0a1630','#03050c',k=.5); sc.amb('#5a5a70',.20); rg=np.cross(tg-p,(0,1,0)); rg/=np.linalg.norm(rg); sc.light(0,'point',pos=p+(rg*-.55+V3(0,.5,0))*d,col='#fff0dc',power=1.35*d*d,rad=.06*d); sc.light(1,'sun',dir=(-.6,.3,-.7),col='#4a8aff',power=1.6); sc.light(2,'point',pos=V.lp-V3(0,.04*K,0),col='#ffcf8a',power=.13,rad=.012); sc.light(3,'point',pos=(V.scr+(MV@np.r_[0,1.03,.45,1])[:3])/2,col='#6affb8',power=.030,rad=.02); sc.look(p,tg,40,ap=lerp(2.2,1.6,x),foc=lerp(d,np.linalg.norm(p-V3(0,1.15,0)),x)); sc.parts=starparts(st,p)
    return sc,f
