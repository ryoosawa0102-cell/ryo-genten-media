"""Voice, music and effects into one track. The music follows the narrator: it steps back under every line and comes forward in the gaps."""
import os,sys,json,time,numpy as np,soundfile as sf
from scipy import signal as sg
from scipy.ndimage import maximum_filter1d,gaussian_filter1d,uniform_filter1d
from sound import *
import timeline
S_=os.environ.get('FILM_SCRATCH','/tmp/claude-0/s/442179176133/scratchpad'); CHS='abcdefghijklmn'
def peak(x,f,g,q=1.):
    A=10**(g/40); w=TAU*f/SR; a=np.sin(w)/(2*q); b=[1+a*A,-2*np.cos(w),1-a*A]; c=[1+a/A,-2*np.cos(w),1-a/A]; return sg.lfilter(np.array(b)/c[0],np.array(c)/c[0],x,axis=0).astype('f4')
def shelf(x,f,g):
    A=10**(g/40); w=TAU*f/SR; al=np.sin(w)/2*np.sqrt(2); c=np.cos(w); q=2*np.sqrt(A)*al
    b=[A*((A+1)+(A-1)*c+q),-2*A*((A-1)+(A+1)*c),A*((A+1)+(A-1)*c-q)]; a=[(A+1)-(A-1)*c+q,2*((A-1)-(A+1)*c),(A+1)-(A-1)*c-q]; return sg.lfilter(np.array(b)/a[0],np.array(a)/a[0],x,axis=0).astype('f4')
def follow(e,at,re,hop):
    """attack/release smoothing of a control signal"""
    ka,kr=np.exp(-hop/at),np.exp(-hop/re); o=np.empty(len(e)); s=e[0]
    for i,v in enumerate(e): s=(ka if v>s else kr)*s+(1-(ka if v>s else kr))*v; o[i]=s
    return o
def comp(x,thr=-24.,ratio=2.6,at=.006,re=.09,knee=6.):
    h=48; n=len(x)//h+1; e=np.pad(x.astype('f8')**2,(0,n*h-len(x))).reshape(n,h).mean(1); l=10*np.log10(uniform_filter1d(e,8)+1e-10); o=l-thr; r=np.where(o<-knee/2,0,np.where(o>knee/2,o,(o+knee/2)**2/(2*knee)))*(1-1/ratio); g=-follow(r,at,re,h/SR); return x*db(np.interp(np.arange(len(x)),np.arange(n)*h+h/2,g)).astype('f4')
def deess(x,thr=-34.):
    b=sg.sosfilt(sg.butter(2,[5200,9500],'band',fs=SR,output='sos'),x).astype('f4'); h=48; n=len(x)//h+1; e=np.pad(b.astype('f8')**2,(0,n*h-len(x))).reshape(n,h).mean(1); l=10*np.log10(uniform_filter1d(e,6)+1e-10); r=np.clip((l-thr)*.55,0,9); g=follow(r,.002,.05,h/SR); return x-b*(1-db(-np.interp(np.arange(len(x)),np.arange(n)*h+h/2,g))).astype('f4')
def voice(T,N):
    v=np.zeros(N,'f4')
    for k,l in T['lines'].items():
        y,sr=sf.read(f'{S_}/vo/{k}.wav',dtype='f4'); x=sg.resample_poly(y,2,1).astype('f4'); assert sr==24000; x=hp(x,70); g=np.clip(-20-lufs(np.stack([x,x],1)*.7071),-5,5); x=x*db(g); i=int(l['start']*SR); v[i:i+len(x)]+=x[:N-i]
    v=peak(v,230,-1.5,.9); v=peak(v,3300,1.5,.8); v=peak(v,9600,-6.5,1.0); v=deess(v); v=comp(v)
    act=np.zeros(N//480+1); e=uniform_filter1d(np.pad(v**2,(0,len(act)*480-N)).reshape(-1,480).mean(1),5); act[:]=(e>db(-44)**2); return v,act
def curve_(act,at,re,pre=.12,hold=.30):
    """0..1 'somebody is speaking', a touch early, held over the pauses inside a line"""
    a=maximum_filter1d(act,int((pre+hold)/.01)+1,origin=int((pre-hold)/.02)); return follow(a,at,re,.01)
def up(c,N): return np.interp(np.arange(N),np.arange(len(c))*480+240,c).astype('f4')
def bus(kind,N,eq=False):
    o=np.zeros((N,2),'f4'); T=timeline.load(); st_={c['id']:c['start'] for c in T['chapters']}
    for c in CHS: x=np.load(f'{S_}/{kind}/{c}.npy'); x,q=match(x) if eq else (x,0); eq and print(c,'eq',np.round(q,1)); i=int(round((st_[c]-1)*SR)); a=max(0,-i); b=min(len(x),N-i); o[i+a:i+b]+=x[a:b]
    return o
TILT=np.array([[25,-9],[31,-6],[63,-.5],[125,.5],[250,1.],[500,0],[1000,-2.5],[2000,-6.5],[4000,-12],[8000,-19],[16000,-30]],float) # what an orchestra in a hall measures, per octave
def match(x,k=.7,up_=9.,down=-7.):
    """a gentle correction towards that balance"""
    f,p=sg.welch(x,SR,nperseg=8192,axis=0); p=p.mean(1); c=2**np.arange(np.log2(28),np.log2(17000),1/6); L=np.array([10*np.log10(p[(f>=b/2**.5)&(f<b*2**.5)].sum()+1e-16) for b in c]); W=np.interp(np.log2(c),np.log2(TILT[:,0]),TILT[:,1]); d=W-L; mid=(c>180)&(c<1500); d-=d[mid].mean(); d=np.clip(gaussian_filter1d(d,3)*k,down,up_); g=np.interp(np.log2(np.maximum(f,20)),np.log2(c),d); h=sg.firwin2(2049,np.r_[0,f[1:]/(SR/2)],10**(g/20)); return np.stack([sg.oaconvolve(x[:,i],h)[1024:1024+len(x)] for i in (0,1)],1).astype('f4'),d[[int(np.argmin(abs(c-q))) for q in (63,250,1000,2000,4000,8000)]]
def main(under=-27.5,gap=-18.5,own=.5,fxg=0.,voice_l=-16.,out='mix'):
    t0=time.time(); T=timeline.load(); N=int(round(T['end']*SR)); say=lambda *a:print(*a,round(time.time()-t0,1),'s',flush=True)
    v,act=voice(T,N); V=np.stack([v,v],1)*.7071; V+=verb(V*.5,'room',.10,0.)[:N]; L=lufs(V); V*=db(voice_l-L); say('voice',round(L,1))
    speak=curve_(act,.10,.45); sp=up(speak,N)[:,None]
    M=bus('mus',N,True); t,l=loud(M,1.2,.1); ok=l>-46; idx=np.arange(len(l)); lf=np.interp(idx,idx[ok],l[ok]); w=np.exp((lf-lf.max())/12); slow=gaussian_filter1d(lf*w,110)/gaussian_filter1d(w,110); sk=np.interp(t,np.arange(len(speak))*.01,gaussian_filter1d(speak,12)); gp=np.interp(t,[0,60.5,61.5,66.5,67.5,857,858,861,862,959,960],[gap,gap,-16.5,-16.5,gap,gap,-17,-17,gap,gap,-15.2]); want=gp+(under-gp)*sk+own*(lf-slow); g=np.clip(gaussian_filter1d(want-lf,5),-22,8); G=db(np.interp(np.arange(N)/SR,t,g)).astype('f4')
    nb=bp(M,1100,4600,1); M=(M-nb*.34*sp)*G[:,None]; say('music')
    F=bus('fx',N)*db(fxg); t,l=loud(F,.25,.025); a=np.interp(t,np.arange(len(speak))*.01,speak); over=np.maximum(0,l-(-31.)); r=over*.62*a+np.maximum(0,l-(-15.))*.45*(1-a); r=follow(r,.03,.25,.025); F*=db(-np.interp(np.arange(N)/SR,t,r)).astype('f4')[:,None]; say('effects')
    os.makedirs(S_+'/mix',exist_ok=True); [np.save(f'{S_}/mix/{k}.npy',x) for k,x in (('v',V),('m',M),('f',F))]
    X=V+M+F; m=lufs(X); X*=db(-14.-m); X=limiter(X,-1.3); m2=lufs(X); X=limiter(X*db(-14.-m2),-1.3); fd=int(.02*SR); X[:fd]*=np.linspace(0,1,fd)[:,None]; sf.write(f'{S_}/{out}.wav',X,SR,subtype='PCM_24'); say('mix',round(m,2),'->',round(m2,2),'->',round(lufs(X),2),'LUFS  peak',round(20*np.log10(np.abs(X).max()),2)); print('gains: voice',round(lufs(V),1),'music',round(lufs(M),1),'fx',round(lufs(F),1))
if __name__=='__main__': main(**{k:float(v) if v.lstrip('-').replace('.','',1).isdigit() else v for k,v in (a.split('=') for a in sys.argv[1:])})
