"""Named looks: wall materials, light and air for every layer of the Earth, so that all scenes agree with each other."""
from kit import *
def palette(cols,n=512,seed=0,thin=(2,22),j=.16):
    r=np.random.default_rng(seed); c=np.array([srgb(x) for x in cols]); a=np.zeros((n,1,3)); y=0; last=-1
    while y<n:
        h=int(r.integers(*thin)); i=r.integers(len(c)); i=(i+1)%len(c) if i==last else i; last=i; a[y:y+h]=c[i]*r.uniform(1-j,1+j); y+=h
    return a
ROCKC=['#8a6a4c','#a8855c','#6b5344','#c2a074','#57483f','#8f7f6a','#74563f','#b98d5e','#4b3d38']
class Look:
    """wall, props, lights(sc,head) and air for one layer"""
    def __init__(s,sc):
        m=sc.mat; s.sc=sc; s.tx=sc.tex(palette(ROCKC,512,3))
        s.ice=m(ICE,'#e6f6fb','#4aa0cc','#ffffff',scale=.55,bump=.07,rough=.22,spec=.55,sss=.55,p=(1.5,),ecol='#c8f0ff',emit=.10)
        s.icedeep=m(ICE,'#7cc4e4','#0f4d7c','#d8f4ff',scale=.55,bump=.07,rough=.18,spec=.7,sss=.5,p=(1.5,),ecol='#5ac0ff',emit=.06)
        s.rock=m(STRATA,'#ffffff',scale=.8,bump=.42,rough=.85,spec=.12,p=(.030,.10),tex=s.tx); s.rockp=m(CLAY,'#7d6450',scale=1.6,bump=.5,rough=.85,spec=.12,p=(.7,))
        s.oliv=m(CLAY,'#16380c',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#ff8a2a',emit=.10); s.olivp=m(GEM,'#7cc832','#17581a','#e2ff8c',scale=1.,bump=.02,rough=.12,spec=1.1,p=(0,1.5),ecol='#ff8c2e',emit=.26,sss=.15)
        s.ring=m(CLAY,'#051650',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#ff5a40',emit=.06); s.ringp=m(GEM,'#2f78ff','#08268c','#b8e0ff',scale=1.,bump=.02,rough=.10,spec=1.2,p=(0,1.1),ecol='#ff6a4a',emit=.32,sss=.15)
        s.brid=m(CLAY,'#2c1206',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#ff6a1e',emit=.5); s.bridp=m(GEM,'#a8662e','#4c2410','#e8b060',scale=.9,bump=.06,rough=.26,spec=.8,p=(0,2.6),ecol='#ff6a1a',emit=.08,sss=.05)
        s.bridhot=m(CLAY,'#5a1c08',scale=1.2,bump=.3,rough=.6,spec=.3,p=(.5,),ecol='#ff5a10',emit=2.2); s.bridhotp=m(GEM,'#8a4420','#4c1a0a','#e08a40',scale=.9,bump=.06,rough=.30,spec=.7,p=(0,6.5),ecol='#ff5a10',emit=.12,sss=.05)
        s.iron=m(CLAY,'#3a2a1c',scale=1.2,bump=.3,rough=.5,spec=.5,p=(.4,),ecol='#ffb060',emit=.5); s.ironp=m(GEM,'#f2e2c8','#8a6a48','#fff6e4',scale=.7,bump=.03,rough=.18,spec=1.,metal=.8,p=(0,1.8),ecol='#ffb45c',emit=.05,flags=REFL)
        s.molten=m(MOLTEN,'#ffffff',scale=.10,bump=.12,rough=.35,spec=.5,p=(1.,.8),emit=1.)
    def layer(s,n,d,tint=None):
        k,w,p={'ice':('ice',s.ice,None),'icedeep':('ice',s.icedeep,None),'rock':('rock',s.rock,s.rockp),'oliv':('gem',s.oliv,s.olivp),'ring':('gem',s.ring,s.ringp),'brid':('block',s.brid,s.bridp),'bridhot':('block',s.bridhot,s.bridhotp),'iron':('iron',s.iron,s.ironp)}[n]; return (d,k,w,p,tint)
    def shaft(s,*names,**k):
        """names: 'ice', or ('rock',700.) = starts at that travelled depth, or ('rock',700.,tint)"""
        return Shaft(s.sc,[s.layer(n,-1e9 if i==0 else 0) if isinstance(n,str) else s.layer(n[0],n[1],n[2] if len(n)>2 else None) for i,n in enumerate(names)],**k)
AIR={ # below: glow from the deep; above: light from the entrance side; key: soft light travelling beside the camera; fog; ambience
 'ice':dict(below=('#3c9ad8',0),above=('#e8f7ff',5200),key=('#fff2dc',30),fog=('#0e4a78',.011,1.),amb=('#4a9ac8',.20)),
 'icedeep':dict(below=('#2a80c8',420),above=('#9cd8ff',900),key=('#ffeccc',34),fog=('#03203a',.016,1.),amb=('#1c5a88',.16)),
 'rock':dict(below=('#ff8a3c',500),above=('#a8c8e8',500),key=('#ffe6c0',80),fog=('#0c0806',.015,1.),amb=('#5a4c40',.14)),
 'oliv':dict(below=('#dcff80',1500),above=('#8fd050',400),key=('#fff0d0',60),fog=('#142806',.011,1.),amb=('#4c7a24',.18)),
 'ring':dict(below=('#7ab0ff',1900),above=('#4070e0',400),key=('#fff0e0',60),fog=('#041246',.011,1.),amb=('#2448a8',.20)),
 'brid':dict(below=('#ff9440',1700),above=('#a06030',300),key=('#ffe8c8',64),fog=('#200a03',.011,1.),amb=('#70441f',.16)),
 'bridhot':dict(below=('#ff7a28',4200),above=('#a04a20',400),key=('#ffe0b8',46),fog=('#3c1003',.011,1.),amb=('#7a3a12',.20)),
 'iron':dict(below=('#ffe4b0',5200),above=('#ffd090',900),key=('#e8f0ff',46),fog=('#2a1a0a',.006,1.),amb=('#6a4c2c',.14))}
def air(sc,a,b=None,t=0.,cam=(0,3,0),head=(0,0,0),k=1.,key=1.,below=1.,vol=.012,side=1.,fogk=1.):
    """set lights and fog for look a, blended towards b by t. lights: 0 key beside the camera, 1 deep glow, 2 from above, 3 headlamp"""
    A=AIR[a]; B=AIR[b or a]; c=lambda n:(mix(A[n][0],B[n][0],t),lerp(A[n][1],B[n][1],t)); K,kp=c('key'); D,dp=c('below'); U,up=c('above'); cam=np.asarray(cam,float); d=-cam/(np.linalg.norm(cam)+1e-6); sd=np.cross(d,(0,1,.01)); sd/=np.linalg.norm(sd)+1e-6; kpos=cam*.42+sd*2.7*side+V3(0,1.5,0); rr=np.hypot(kpos[0],kpos[2]); kpos=kpos*V3(min(1,3.6/max(rr,.1)),1,min(1,3.6/max(rr,.1)))
    sc.light(0,'point',pos=kpos,col=K,power=kp*k*key,rad=.4,vol=0); sc.light(1,'point',pos=(0,-34,0),col=D,power=dp*k*below,rad=2.5); sc.light(2,'point',pos=(0,44,0),col=U,power=up*k,rad=2.5,shadow=0); sc.light(3,'point',pos=head,col='#fff0d8',power=.030,rad=.06,range=.9,shadow=0,vol=0)
    F0,F1=A['fog'],B['fog']; sc.fog(mix(F0[0],F1[0],t),lerp(F0[1],F1[1],t)*fogk,k=k); G0,G1=A['amb'],B['amb']; sc.amb(mix(G0[0],G1[0],t),lerp(G0[1],G1[1],t)*k)
    if vol: sc.vol(vol,(1,1,1),steps=8,mx=60)
def lens(sc,**k): [setattr(sc.f,a,v) for a,v in k.items()]
