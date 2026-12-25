"""P waves through the Earth, traced as rays through the PREM velocities (Dziewonski & Anderson 1981).
inner=False is the planet everyone believed in before 1936: liquid from 2,891 km down to the very centre."""
import numpy as np
R=6371.; CMB=3480.; ICB=1221.5
def vp(r,inner=True):
    r=np.asarray(r,float); x=r/R; oc=11.0487-4.0362*x+4.8023*x**2-13.5732*x**3
    return np.select([r<ICB,r<CMB,r<3630,r<5600,r<5701,r<5771,r<5971,r<6151],[11.2622-6.3640*x*x if inner else oc,oc,15.3891-5.3181*x+5.5242*x**2-2.5514*x**3,24.9520-40.4673*x+51.4832*x**2-26.6419*x**3,29.2766-23.6027*x+5.5242*x**2-2.5514*x**3,19.0957-9.8672*x,39.7027-32.6166*x,20.3926-12.2569*x],4.1875+3.9382*x)
_rg=np.r_[np.linspace(R,CMB+1e-3,6000),np.linspace(CMB-1e-3,ICB+1e-3,6000),np.linspace(ICB-1e-3,.5,6000)]
PMAX=R/vp(R-1e-3)
def ray(p,inner=True,reflect=False,n=900):
    """one ray: angle from the source, radius and time along the whole path. reflect: bounce off the inner core"""
    eta=_rg/vp(_rg,inner); bad=np.flatnonzero(eta<=p); rt=_rg[bad[0]-1] if len(bad) else .5
    if len(bad) and bad[0]>0:
        a,b=_rg[bad[0]-1],_rg[bad[0]]
        if a-b>1e-1:
            for _ in range(40):
                m=(a+b)/2; a,b=(m,b) if m/vp(m,inner)>p else (a,m)
        rt=a
    if reflect: rt=max(rt,ICB+1e-3)
    e=np.linspace(1,0,n+1); re=rt+(R-1e-3-rt)*e*e; rm=(re[1:]+re[:-1])/2; et=rm/vp(rm,inner); q=np.sqrt(np.maximum(et*et-p*p,1e-9)); dr=-np.diff(re); th=np.r_[0,np.cumsum(p/(rm*q)*dr)]; T=np.r_[0,np.cumsum(et*et/(rm*q)*dr)]
    return np.r_[th,2*th[-1]-th[-2::-1]],np.r_[re,re[-2::-1]],np.r_[T,2*T[-1]-T[-2::-1]]
def fan(ps,inner=True,reflect=False,n=120,side=1):
    """rays resampled at equal steps of time: (m,n,2) positions on the unit disc with the source on top, and the total times"""
    o=[]; tt=[]
    for p in ps: th,r,T=ray(p,inner,reflect); s=np.linspace(0,T[-1],n); a=np.interp(s,T,th); q=np.interp(s,T,r)/R; o.append(np.c_[side*q*np.sin(a),q*np.cos(a)]); tt.append(T[-1])
    return np.array(o),np.array(tt)
def delta(p,**k): return np.degrees(ray(p,**k)[0][-1])
if __name__=='__main__':
    pg=CMB/vp(CMB+1e-3); print('last ray in the mantle comes up at',round(delta(pg*1.0005),1)); ps=np.linspace(.02,pg*.9995,220); D=np.array([delta(p,inner=False) for p in ps]); i=D.argmin(); print('nearest ray through a liquid core',round(D.min(),1),'p',ps[i]/pg); pi=ICB/vp(ICB+1e-3); print('bounce off the inner core, distances',[round(delta(p*pi,reflect=True),1) for p in (.2,.6,.9,.97,.999)]); print('straight through, minutes',round(ray(1e-3)[2][-1]/60,2))
