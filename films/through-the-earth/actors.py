"""The falling explorer: one smooth body from a distance field, skinned to a small skeleton and posed every frame."""
import numpy as np
from geo import *
from engine import T as Tr, Rx, Ry, Rz, axang, Sc
J={ # joint: (parent, rest position). y up, facing +z, 1 unit = roughly 1 m, height 1.75
 'hip':(None,(0,.92,0)),'chest':('hip',(0,1.16,0)),'neck':('chest',(0,1.42,0)),'head':('neck',(0,1.50,0)),
 'shL':('chest',(.21,1.34,0)),'elL':('shL',(.40,1.13,.0)),'haL':('elL',(.55,.92,.05)),'shR':('chest',(-.21,1.34,0)),'elR':('shR',(-.40,1.13,.0)),'haR':('elR',(-.55,.92,.05)),
 'thL':('hip',(.105,.86,0)),'knL':('thL',(.13,.50,.01)),'foL':('knL',(.14,.12,-.01)),'thR':('hip',(-.105,.86,0)),'knR':('thR',(-.13,.50,.01)),'foR':('knR',(-.14,.12,-.01))}
NAMES=list(J)
P0={k:np.array(v[1],float) for k,v in J.items()}
def _suit(P):
    d=smin(sd_ell(P,(0,1.20,0),(.215,.27,.155)),sd_ell(P,(0,.92,0),(.19,.17,.15)),.09)
    for s,a in ((1,'L'),(-1,'R')):
        d=smin(d,sd_cap(P,P0['sh'+a],P0['el'+a],.082,.070),.06); d=smin(d,sd_cap(P,P0['el'+a],P0['ha'+a]*.96+P0['el'+a]*.04,.072,.060),.025)
        d=smin(d,sd_cap(P,P0['th'+a],P0['kn'+a],.112,.090),.06); d=smin(d,sd_cap(P,P0['kn'+a],P0['fo'+a]+(0,.04,0),.092,.082),.03)
    # soft rolls in the cloth at the joints
    y=P[...,1]; r=0
    for c,k in ((P0['elL'],.05),(P0['elR'],.05),(P0['knL'],.07),(P0['knR'],.07),(np.array([0,1.02,0]),.09)):
        q=np.linalg.norm(P-c,axis=-1); r=r+.0055*np.sin(q*2*np.pi/.045)*np.exp(-(q/(k*2.0))**2)
    return d-r
def _glove(P,a):
    h=P0['ha'+a]; s=1 if a=='L' else -1; d=sd_ell(P,h+(s*.035,-.045,.005),(.052,.066,.05)); d=smin(d,sd_cap(P,h+(s*.01,-.03,.04),h+(-s*.0,-.075,.085),.024,.021),.02)
    for i,dx in enumerate((-.03,-.01,.012,.033)): d=smin(d,sd_cap(P,h+(s*.045+dx*.5,-.08,.01+dx*.9),h+(s*.075+dx*.5,-.145+abs(dx)*.4,.02+dx*1.1),.019,.016),.012)
    return np.minimum(d,sd_cap(P,h+(-s*.012,.02,-.003),h+(s*.004,-.004,0),.066,.066))
def _boot(P,a):
    f=P0['fo'+a]; d=smin(sd_cap(P,f+(0,.10,0),f+(0,-.03,0),.092,.085),sd_ell(P,f+(0,-.062,.075),(.082,.062,.145)),.05); return np.maximum(d,-(P[...,1]-.012))
def _w(V,bones):
    """skin weights: closeness to the surface of each body part"""
    R=dict(hip=lambda P:sd_ell(P,(0,.92,0),(.19,.17,.15)),chest=lambda P:sd_ell(P,(0,1.21,0),(.22,.27,.16))); q={'sh':(.082,.070),'el':(.072,.060),'th':(.112,.090),'kn':(.092,.082)}
    D=np.stack([R[n](V) if n in R else sd_cap(V,P0[a],P0[b],*q[n[:2]]) for n,a,b in bones],1); D=D-D.min(1,keepdims=True); w=np.exp(-(D/.022)**2*.5); return w/w.sum(1,keepdims=True)
def spline(P,n):
    """Catmull-Rom through the points"""
    P=np.asarray(P,float); m=len(P); t=np.linspace(0,m-1-1e-9,n); i=t.astype(int); f=(t-i)[:,None]; q=lambda k:P[np.clip(i+k,0,m-1)]; a,b,c,d=q(-1),q(0),q(1),q(2); return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
class Explorer:
    def __init__(s,sc,scale=1.,res=.014,col='#f0a818'):
        s.sc=sc; s.k=scale; m=sc.mat; s.m_suit=m(CLOTH_,col,'#d98a10',scale=14,bump=.05,rough=.75,spec=.25,sss=.15,p=(0,0,900,900)); s.m_red=m(0,'#d23a24',scale=16,bump=.05,rough=.55,spec=.45,p=(.1,)); s.m_dark=m(0,'#26303a',scale=16,bump=.04,rough=.6,spec=.4,p=(.1,)); s.m_white=m(0,'#efe6d2',scale=16,bump=.03,rough=.45,spec=.6,p=(.06,)); s.m_glass=m(0,'#f4fbff',flags=2); s.m_vis=m(0,'#0d1420',rough=.12,spec=1.2,flags=1); s.m_brass=m(10,'#d8a548','#a8772a',metal=1,rough=.28,spec=1,scale=14,bump=.02); s.m_lamp=m(0,'#ffffff',ecol='#fff0cc',emit=14); s.m_tail=m(0,'#ff5030',ecol='#ff3a20',emit=9); s.m_scarf=m(CLOTH_,'#d8341f',scale=20,bump=.05,rough=.85,sss=.35,p=(0,0,160,900)); s.m_face=m(0,'#e9b98c',scale=16,bump=.02,rough=.6,spec=.3,sss=.3,p=(.05,)); s.m_hair=m(0,'#4a2c1c',scale=30,bump=.1,rough=.7,p=(.2,)); s.m_eye=m(0,'#1a1410',rough=.2,spec=1)
        parts=[]; B=[('hip','hip','chest'),('chest','chest','neck'),('shL','shL','elL'),('elL','elL','haL'),('shR','shR','elR'),('elR','elR','haR'),('thL','thL','knL'),('knL','knL','foL'),('thR','thR','knR'),('knR','knR','foR')]
        g=march(_suit,(-.72,.05,-.24),(.72,1.52,.24),res); w=_w(g['V'],B); W=np.zeros((len(w),len(NAMES))); [W.__setitem__((slice(None),NAMES.index(b[0])),w[:,i]) for i,b in enumerate(B)]; parts.append((g,W,s.m_suit))
        def rigid(g,j,mat): W=np.zeros((len(g['V']),len(NAMES))); W[:,NAMES.index(j)]=1; parts.append((g,W,mat))
        for a in 'LR':
            h=P0['ha'+a]; f=P0['fo'+a]; rigid(march(lambda P:_glove(P,a),h-(.17,.2,.12),h+(.17,.1,.16),.009),'ha'+a,s.m_red); rigid(march(lambda P:_boot(P,a),f-(.13,.135,.13),f+(.13,.2,.26),.012),'fo'+a,s.m_red); rigid(xf(cyl(.098,.035,28),Tr(*(f+(0,.105,0)))),'fo'+a,s.m_dark)
        # backpack, belt, collar
        rigid(xf(box(.32,.40,.17,.05),Tr(0,1.20,-.215)),'chest',s.m_white); rigid(xf(box(.20,.10,.05,.02),Tr(0,1.29,-.31)),'chest',s.m_red); rigid(xf(cyl(.045,.36,24),Tr(.12,1.19,-.30)),'chest',s.m_brass); rigid(xf(cyl(.045,.36,24),Tr(-.12,1.19,-.30)),'chest',s.m_brass); rigid(xf(sphere(.022,20),Tr(0,1.43,-.25)),'chest',s.m_tail); rigid(xf(torus(.185,.026,40,12),Tr(0,.985,0)@Sc(1,1,.78)),'hip',s.m_dark); rigid(xf(box(.09,.06,.03,.01),Tr(0,.985,.15)),'hip',s.m_brass); rigid(xf(torus(.135,.034,48,14),Tr(0,1.425,0)),'neck',s.m_brass)
        for x in (.1,-.1): rigid(tube(spline([(x*1.1,1.36,-.15),(x*1.2,1.425,-.04),(x*1.15,1.37,.105),(x*1.0,1.20,.158),(x*1.0,1.08,.15),(x*1.1,1.0,.12)],30),.015,10),'chest',s.m_dark)
        # head inside a glass bubble
        rigid(xf(sphere(.128,40,1.1),Tr(0,1.615,.0)),'head',s.m_face); hair=march(lambda P:np.maximum(sd_ell(P,(0,1.63,-.012),(.143,.155,.145)),-smin(sd_ell(P,(0,1.585,.12),(.115,.125,.115)),sd_box(P,(0,1.45,0),(.3,.06,.3)),.02))+.006*np.sin(P[...,0]*90)*np.cos(P[...,2]*50),(-.17,1.45,-.18),(.17,1.82,.16),.009); rigid(hair,'head',s.m_hair)
        for x in (.045,-.045): rigid(xf(sphere(.0155,16,1.25),Tr(x,1.622,.122)),'head',s.m_eye)
        rigid(xf(sphere(.019,16),Tr(0,1.592,.132)),'head',s.m_face)
        s.gl=sc.inst(sc.mesh(withmat(xf(lathe(np.c_[.225*np.sin(np.linspace(0.02,2.35,34)),.225*np.cos(np.linspace(.02,2.35,34))],56,80),Tr(0,1.605,0)),s.m_glass)),mask=1); rigid(xf(torus(.118,.036,48,14),Tr(0,1.468,-.004)@Rx(.10)),'neck',s.m_scarf); rigid(xf(cyl(.05,.05,28),Tr(0,1.815,.06)@Rx(1.0)),'head',s.m_white); rigid(xf(cyl(.038,.02,28),Tr(0,1.832,.086)@Rx(1.0)),'head',s.m_lamp)
        g=merge(*[withmat(p[0],p[2]) for p in parts]); s.V=g['V']; s.N=g['N']; s.W=np.concatenate([p[1] for p in parts]); s.nb=[np.flatnonzero(s.W[:,i]>1e-4) for i in range(len(NAMES))]; s.mesh=sc.mesh(g,dyn=True); s.i=sc.inst(s.mesh); s.root=np.eye(4)
        u=np.linspace(0,1,40); s.sn=40; sg=G(np.zeros((160,3)),np.zeros((1,3),int)); s.sF=np.concatenate([grid(40,2)[:,::-1],grid(40,2)+80]); s.scm=sc.mesh(dict(V=np.random.rand(160,3),F=s.sF,N=np.ones((160,3)),UV=np.tile(np.c_[np.r_[u,u],np.repeat([0,1],40)],(2,1)),M=np.full(len(s.sF),s.m_scarf)),dyn=True); s.sci=sc.inst(s.scm)
    def pose(s,root,rot,scarf_t=0.,wind=0.,drift=(0,0,0),hang=0.):
        """rot: joint -> 4x4 local rotation. root: world matrix. hang: 1 when standing on the ground, the scarf then hangs or blows to the side with the wind"""
        M={}; 
        for k in NAMES:
            par=J[k][0]; L=Tr(*P0[k])@rot.get(k,np.eye(4))@Tr(*(-P0[k])); M[k]=L if par is None else M[par]@L
        V=np.zeros_like(s.V); N=np.zeros_like(s.N)
        for i,k in enumerate(NAMES):
            ix=s.nb[i]
            if len(ix): w=s.W[ix,i,None]; V[ix]+=w*(s.V[ix]@M[k][:3,:3].T+M[k][:3,3]); N[ix]+=w*(s.N[ix]@M[k][:3,:3].T)
        N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; A=root@Sc(s.k)@Tr(0,-1.05,0); s.sc.update(s.mesh,V@A[:3,:3].T+A[:3,3],N@root[:3,:3].T); s.sc.set(s.i,np.eye(4)); s.A=A; s.M=M; s.sc.set(s.gl,A@M['head'])
        # scarf: a long ribbon trailing from the back of the neck, slow travelling waves; drift bends it (world units)
        n=s.sn; u=np.linspace(0,1,n); t=scarf_t; L=1.45; nb=M['neck']; env=u**.8
        side=.16*np.sin(u*4.6-t*1.35+.4)*env+.05*np.sin(u*10.5-t*2.3)*env; up=np.sin(u*np.pi*.55)*.62*L*.5+u*.30*L+.09*np.sin(u*6.0-t*1.8)*env; back=-.115-.42*L*(1-np.cos(u*1.35))*.9-.05*np.sin(u*7-t*1.6)*env
        c=np.c_[side+.03,1.46+up*(.55+.45*wind),back-u*.25*(1-wind)]
        if hang>0:
            ph=.10+1.22*wind; h2=.88+.40*wind; w1=(.05+.10*wind)*np.sin(u*6.5-t*(1.2+5*wind))*env; c2=np.c_[.115+u*h2*np.sin(ph)*.93+w1*np.cos(ph)*.3,1.445-u*h2*np.cos(ph)+w1*np.sin(ph),.165-u*h2*np.sin(ph)*.36+w1*.7*(.4+wind)+.02*np.sin(u*np.pi)]; c=c*(1-hang)+c2*hang
        tg=np.gradient(c,axis=0); tg/=np.linalg.norm(tg,axis=1,keepdims=True); tw=.35+.62*np.sin(u*2.2-t*.55)+.28*np.sin(u*5-t*1.2)*env; a0=np.cross(tg,(0,0,1.)); a0/=np.linalg.norm(a0,axis=1,keepdims=True)+1e-9; b0=np.cross(tg,a0); wd=(a0*np.cos(tw)[:,None]+b0*np.sin(tw)[:,None])*(.058*np.minimum(1,.45+u*6))[:,None]
        P=np.r_[c-wd,c+wd]@nb[:3,:3].T+nb[:3,3]; P=P@A[:3,:3].T+A[:3,3]+np.r_[u,u][:,None]**1.4*np.asarray(drift,float); Nn=smooth(G(P,grid(n,2)))['N']; h=.009*s.k; s.sc.update(s.scm,np.r_[P-Nn*h,P+Nn*h],np.r_[-Nn,Nn])
    def head(s): return (s.A@s.M['head']@np.r_[0,1.6,0,1])[:3]
    def lamp(s): return (s.A@s.M['head']@np.r_[0,1.52,.205,1])[:3]
    def at(s,j,p): return (s.A@s.M[j]@np.r_[np.asarray(p,float),1])[:3]
CLOTH_=11
def floaty(t,seed=0.,calm=1.):
    """weightless drift: loose arms, bent knees, slow counter-rotations"""
    q=lambda f,p,a:a*calm*np.sin(t*f+p+seed); r={}
    r['chest']=Rx(-.10+q(.7,0,.07))@Rz(q(.5,1,.05)); r['head']=Rx(-.12+q(.6,2,.10))@Ry(q(.43,.5,.32)); r['hip']=Rx(q(.5,.4,.05))
    r['shL']=Rz(1.02+q(.8,.3,.17))@Rx(-.25+q(.66,1.1,.2)); r['shR']=Rz(-1.02+q(.75,2.3,.17))@Rx(-.25+q(.7,.2,.2)); r['elL']=Rz(.35+q(.9,.9,.2))@Rx(-.5+q(.8,2,.2)); r['elR']=Rz(-.35+q(.85,0.2,.2))@Rx(-.5+q(.9,1.4,.2)); r['haL']=Rx(q(1.1,0,.25)); r['haR']=Rx(q(1.0,1,.25))
    r['thL']=Rx(-.62+q(.6,.7,.20))@Rz(.16+q(.5,0,.05)); r['thR']=Rx(-.30+q(.55,2.6,.22))@Rz(-.18+q(.45,1,.05)); r['knL']=Rx(1.05+q(.65,1.9,.25)); r['knR']=Rx(.75+q(.6,.6,.28)); r['foL']=Rx(.35+q(.9,.2,.12)); r['foR']=Rx(.3+q(.8,1.7,.12)); return r
def standing(t,look=0.):
    b=np.sin(t*1.7)*.012; return {'chest':Rx(.03+b),'head':Rx(.05)@Ry(look),'shL':Rz(-.42)@Rx(.05+b),'shR':Rz(.42)@Rx(.05-b),'elL':Rx(-.18),'elR':Rx(-.18),'thL':Rz(-.01),'thR':Rz(.01)}
