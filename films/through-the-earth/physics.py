"""Fall through the Earth: every number spoken in the film comes from here.
Density profile: PREM (Dziewonski & Anderson 1981). No air, no friction, no rotation."""
import numpy as np
G=6.67430e-11; R=6371e3
def rho(r):
    x=r/R; k=r/1e3
    if k<1221.5: d=13.0885-8.8381*x*x
    elif k<3480: d=12.5815-1.2638*x-3.6426*x**2-5.5281*x**3
    elif k<5701: d=7.9565-6.4761*x+5.5283*x**2-3.0807*x**3
    elif k<5771: d=5.3197-1.4836*x
    elif k<5971: d=11.2494-8.0298*x
    elif k<6151: d=7.1089-3.8045*x
    elif k<6346.6: d=2.6910+0.6924*x
    elif k<6356: d=2.900
    elif k<6368: d=2.600
    elif k<6371: d=1.020
    else: d=0.0
    return d*1e3
N=20000; rr=np.linspace(0,R,N+1); d=np.array([rho(0.5*(a+b)) for a,b in zip(rr[:-1],rr[1:])])
M=np.concatenate([[0],np.cumsum(d*4/3*np.pi*(rr[1:]**3-rr[:-1]**3))])
g=np.zeros(N+1); g[1:]=G*M[1:]/rr[1:]**2
def grav(r):
    a=abs(r)
    return np.interp(a,rr,g) if a<=R else G*M[-1]/a**2
def fall(r0,dt=0.05):
    r=r0;v=0.;t=0.;out=[(t,r,v)]
    while True:
        def f(r,v): return v,-np.sign(r)*grav(r)
        k1=f(r,v);k2=f(r+dt/2*k1[0],v+dt/2*k1[1]);k3=f(r+dt/2*k2[0],v+dt/2*k2[1]);k4=f(r+dt*k3[0],v+dt*k3[1])
        r+=dt/6*(k1[0]+2*k2[0]+2*k3[0]+k4[0]); v+=dt/6*(k1[1]+2*k2[1]+2*k3[1]+k4[1]); t+=dt
        out.append((t,r,v))
        if v>=0: break
    return np.array(out)
if __name__=="__main__":
    ms=lambda s:f"{int(s//60)}:{s%60:04.1f}"
    P=np.array([0]+list(np.cumsum((d*0.5*(g[1:]+g[:-1])*np.diff(rr))[::-1])))[::-1]
    print("surface g",g[-1],"max g",g.max(),"at depth",(R-rr[g.argmax()])/1e3,"centre pressure GPa",P[0]/1e9,"atm",P[0]/101325)
    for h in (0.,2835.):
        o=fall(R+h); T=o[-1,0]; print(f"start {h} m above sea: full trip {ms(T)}  vmax {abs(o[:,2]).max():.0f} m/s = {abs(o[:,2]).max()*3.6:.0f} km/h")
        dep=(R+h-o[:,1])/1e3
        for k in [0.4,2.8,3.9,12.262,40,150,410,660,2891,5150,6371]:
            i=np.searchsorted(dep,k); print(f"  depth {k:8.2f} km  t={ms(o[i,0])}  v={-o[i,2]:.0f} m/s ({-o[i,2]*3.6:.0f} km/h) g={grav(o[i,1]):.2f}")
        i=np.where((o[:,1]<-R))[0]
        if len(i): i=i[0]; print("  leaves the ground at the far side: t",ms(o[i,0]),"v",-o[i,2],"m/s",-o[i,2]*3.6,"km/h; top",(-o[-1,1]-R),"m; seconds rising",T-o[i,0])
    rhom=M[-1]/(4/3*np.pi*R**3); print("uniform-density trip",ms(np.pi*np.sqrt(R/g[-1])),"half orbit",ms(np.pi*np.sqrt(R/g[-1])), "circular v",np.sqrt(g[-1]*R))
    print("mean density",rhom,"half period any uniform sphere",ms(np.sqrt(3*np.pi/(4*G*rhom))))
    print("core+mantle share: core mass frac",np.interp(3480e3,rr,M)/M[-1],"vol",(3480/6371)**3)
    print("light/neutrino crossing",2*R/2.998e8*1e3,"ms")
    print("equator speed",2*np.pi*6378137/86164,"m/s; at half depth",np.pi*6378137/86164)
    print("density jump CMB",rho(3480.1e3),rho(3479.9e3))
