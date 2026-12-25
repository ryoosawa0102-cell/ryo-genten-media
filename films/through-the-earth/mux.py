"""mux.py [LIMIT_MIB=22]: the encoded shots ($S/f1080) + the sound ($S/mix.wav) -> $S/out   (with FILM_LIGHT=1: $S/f1080-light -> $S/out-light)
  parts/NN.mp4   short pieces, cut only at picture cuts. Each is an ordinary MP4 (index in front) whose data box holds a fragmented MP4:
                 a browser can play the piece as a file, or take the inside (from byte `skip`) and pour it into one long stream without gaps.
  parts/head.mp4 the index of the whole film. head + the insides of all pieces, one after another = the complete film as an ordinary MP4.
  film.mp4       that complete film.   parts.json: names, starts, sizes.
  FILM_RATE      the average sound rate written into every piece (bit/s): give the old one after a small change, and the pieces before it stay the same"""
import os,sys,struct,json,mmap,subprocess,itertools,math,film,timeline
S=film.S; LIGHT='-light' if os.environ.get('FILM_LIGHT') else ''; SRC,OUT=S+'/f1080'+LIGHT,S+'/out'+LIGHT; TS=48000; FD=2000; W,H=1920,1080; P=struct.pack
def box(t,*b): b=b''.join(b); return P('>I4s',8+len(b),t)+b
def full(t,v,f,*b): return box(t,P('>I',v<<24|f),*b)
def kids(b,a,e):
    while a<e:
        n,t=struct.unpack_from('>I4s',b,a); h=8
        if n==1: n=struct.unpack_from('>Q',b,a+8)[0]; h=16
        yield t,a+h,a+(n or e-a); a+=n or e-a
def find(b,path,a,e):
    for t in path: a,e=next((x,y) for k,x,y in kids(b,a,e) if k==t)
    return a,e
def runs(it): return [(len(list(g)),k) for k,g in itertools.groupby(it)]
# ---------- in ----------
def shot(path):
    """samples in the order of decoding: (offset, size, place in the order of showing, key)"""
    f=open(path,'rb'); b=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ); a,e=find(b,[b'moov',b'trak',b'mdia',b'minf',b'stbl'],0,len(b)); T={t:(x,y) for t,x,y in kids(b,a,e)}; u=lambda t,o=0: struct.unpack_from('>I',b,T[t][0]+o)[0]
    n=u(b'stsz',8); one=u(b'stsz',4); size=[one]*n if one else list(struct.unpack_from(f'>{n}I',b,T[b'stsz'][0]+12)); dur=u(b'stts',12); assert u(b'stts',4)==1
    ck=b'co64' if b'co64' in T else b'stco'; m=u(ck,4); co=struct.unpack_from(f">{m}{'Q' if ck==b'co64' else 'I'}",b,T[ck][0]+8); sc=[struct.unpack_from('>3I',b,T[b'stsc'][0]+8+12*i) for i in range(u(b'stsc',4))]; off=[]; i=0
    for c in range(m):
        k=next(x[1] for x in reversed(sc) if x[0]<=c+1); o=co[c]
        for _ in range(k): off.append(o); o+=size[i]; i+=1
    ct=[0]*n
    if b'ctts' in T: ct=[v for j in range(u(b'ctts',4)) for c,v in [struct.unpack_from('>Ii',b,T[b'ctts'][0]+8+8*j)] for _ in range(c)]
    keys=set(struct.unpack_from(f">{u(b'stss',4)}I",b,T[b'stss'][0]+8)) if b'stss' in T else set(range(1,n+1)); d=[(j*dur+c)//dur for j,c in enumerate(ct)]; lo=min(d); d=[x-lo for x in d]; assert sorted(d)==list(range(n)),path
    x,y=T[b'stsd']; ea,ee=next((p,q) for t,p,q in kids(b,x+8,y) if t==b'avc1'); avcc=next(b[p:q] for t,p,q in kids(b,ea+78,ee) if t==b'avcC'); return b,[(off[j],size[j],d[j],j+1 in keys) for j in range(n)],bytes(avcc)
def aac(wav,rate='256k'):
    """the packets of the whole sound; the first one is only the coder's run-up and is left out, so packet k starts at k*1024 samples"""
    os.makedirs(OUT,exist_ok=True); o=OUT+'/sound.aac'; subprocess.run(['ffmpeg','-y','-loglevel','error','-i',wav,'-c:a','aac','-b:a',rate,'-aac_coder','twoloop','-f','adts',o],check=True); b=open(o,'rb').read(); i=0; L=[]
    while i<len(b): assert b[i]==255 and b[i+1]>>4==15; h=7 if b[i+1]&1 else 9; n=(b[i+3]&3)<<11|b[i+4]<<3|b[i+5]>>5; L.append(b[i+h:i+n]); i+=n
    return L[1:]
# ---------- out ----------
MAT=P('>9I',0x10000,0,0,0,0x10000,0,0,0,0x40000000)
def stsd_v(avcc): return full(b'stsd',0,0,P('>I',1),box(b'avc1',bytes(6),P('>H',1),bytes(16),P('>HH',W,H),P('>II',0x480000,0x480000),bytes(4),P('>H',1),bytes(32),P('>Hh',24,-1),box(b'avcC',avcc),box(b'colr',b'nclx',P('>HHHB',1,1,1,0)),box(b'pasp',P('>II',1,1))))
def stsd_a(top,mean):
    d=lambda t,*b:(lambda c:bytes([t,128,128,128,len(c)])+c)(b''.join(b)); return full(b'stsd',0,0,P('>I',1),box(b'mp4a',bytes(6),P('>H',1),bytes(8),P('>HH',2,16),bytes(4),P('>I',TS<<16),full(b'esds',0,0,d(3,P('>HB',2,0),d(4,bytes([0x40,0x15]),bytes(3),P('>II',top,mean),d(5,bytes([0x11,0x90]))),d(6,b'\2')))))
def moov(vd,ad,tv,ta,elv=b'',ela=b'',dur=0,dv=0,da=0,extra=b''):
    def trak(i,kind,name,head,stbl,el,md): v=kind==b'vide'; return box(b'trak',full(b'tkhd',0,3,P('>IIIII',0,0,i,0,dur),bytes(8),P('>HHHH',0,0,0 if v else 0x100,0),MAT,P('>II',W<<16 if v else 0,H<<16 if v else 0)),el,box(b'mdia',full(b'mdhd',0,0,P('>IIIIHH',0,0,TS,md,0x55c4,0)),full(b'hdlr',0,0,bytes(4),kind,bytes(12),name+b'\0'),box(b'minf',head,box(b'dinf',full(b'dref',0,0,P('>I',1),full(b'url ',0,1))),box(b'stbl',stbl))))
    return box(b'moov',full(b'mvhd',0,0,P('>IIII',0,0,TS,dur),P('>IH',0x10000,0x100),bytes(10),MAT,bytes(24),P('>I',3)),trak(1,b'vide',b'VideoHandler',full(b'vmhd',0,1,bytes(8)),vd+tv,elv,dv),trak(2,b'soun',b'SoundHandler',full(b'smhd',0,0,bytes(4)),ad+ta,ela,da),extra)
EMPTY=full(b'stts',0,0,bytes(4))+full(b'stsc',0,0,bytes(4))+full(b'stsz',0,0,bytes(8))+full(b'stco',0,0,bytes(4))
def init(vd,ad): return box(b'ftyp',b'iso5',P('>I',512),b'iso5iso6mp41')+moov(vd,ad,EMPTY,EMPTY,extra=box(b'mvex',full(b'trex',0,0,P('>5I',1,1,0,0,0)),full(b'trex',0,0,P('>5I',2,1,0,0,0))))
def moof(seq,v,a,tv,ta):
    """v: (size, showing minus decoding) of every picture; a: sizes of the sound packets; tv, ta: where they start in the piece"""
    def make(o): return box(b'moof',full(b'mfhd',0,0,P('>I',seq)),box(b'traf',full(b'tfhd',0,0x20028,P('>III',1,FD,0x1010000)),full(b'tfdt',1,0,P('>Q',tv)),full(b'trun',1,0xa05,P('>IiI',len(v),o,0x2000000),b''.join(P('>Ii',s,c*FD) for s,c in v))),
        box(b'traf',full(b'tfhd',0,0x20028,P('>III',2,1024,0x2000000)),full(b'tfdt',1,0,P('>Q',ta)),full(b'trun',0,0x201,P('>Ii',len(a),o+sum(s for s,_ in v)),P(f'>{len(a)}I',*a))))
    return make(len(make(0))+8)
def index(vd,ad,F,lead,n0,a0):
    """ordinary header for the fragments F = [(offset of the pictures, [(size,shown,key)], offset of the sound, [sizes])]; n0, a0: first picture, first sound packet"""
    V=[s for f in F for s in f[1]]; A=[s for f in F for s in f[3]]; n=len(V); dl=max(i+n0-s[1] for i,s in enumerate(V)); T0=n0*FD; dur=n*FD; gap=a0*1024-T0; da=len(A)*1024
    def table(cnt,c,sizes,off,more=b''): r=[]; [r.append((i+1,k)) for i,k in enumerate(c) if not r or r[-1][1]!=k]; return full(b'stts',0,0,P('>III',1,len(sizes),cnt))+more+full(b'stsc',0,0,P('>I',len(r)),b''.join(P('>III',i,k,1) for i,k in r))+full(b'stsz',0,0,P('>II',0,len(sizes)),P(f'>{len(sizes)}I',*sizes))+full(b'stco',0,0,P('>I',len(off)),P(f'>{len(off)}I',*off))
    ct=runs((s[1]-i-n0+dl)*FD for i,s in enumerate(V)); ks=[i+1 for i,s in enumerate(V) if s[2]]; more=full(b'ctts',0,0,P('>I',len(ct)),b''.join(P('>II',c,v) for c,v in ct))+full(b'stss',0,0,P('>I',len(ks)),P(f'>{len(ks)}I',*ks))
    edit=lambda *e: box(b'edts',full(b'elst',0,0,P('>I',len(e)),b''.join(P('>IiI',d,m,0x10000) for d,m in e))); el=edit((dur,dl*FD)); ea=edit((gap,-1),(min(da,dur-gap),0)) if gap else edit((min(da,dur),0))
    def make(b): return box(b'ftyp',b'isom',P('>I',512),b'isomiso2avc1mp41')+moov(vd,ad,table(FD,[len(f[1]) for f in F],[s[0] for s in V],[b+f[0] for f in F],more),table(1024,[len(f[3]) for f in F],A,[b+f[2] for f in F]),el,ea,dur,n*FD,da)
    b=len(make(0))+16; return make(b)
def main():
    lim=float(sys.argv[1] if len(sys.argv)>1 else 22)*2**20; os.makedirs(OUT+'/parts',exist_ok=True); [os.remove(f'{OUT}/parts/{f}') for f in os.listdir(OUT+'/parts')]
    SH=film.load(); T=timeline.load(); snd=aac(S+'/mix.wav'); G=[]; AV=set(); n=0
    for s in SH:
        b,L,av=shot(f"{SRC}/{s['name']}.mp4"); AV.add(av); assert len(L)==s['f1']-s['f0'] and n==s['f0'],(s['name'],len(L),n); ks=[i for i,x in enumerate(L) if x[3]]+[len(L)]
        for a,e in zip(ks[:-1],ks[1:]): assert sorted(x[2] for x in L[a:e])==list(range(a,e)); G.append(dict(b=b,v=[(o,z,d+n,k) for o,z,d,k in L[a:e]],n0=n+a,n1=n+e,cut=a==0,name=s['name']))
        n+=len(L)
    assert len(AV)==1,'the shots do not share one decoder setting'; end=n*FD; ce=lambda t:-(-t//1024)
    for g in G: g['a0'],g['a1']=ce(g['n0']*FD),min(len(snd),ce(g['n1']*FD)); g['size']=sum(x[1] for x in g['v'])+sum(map(len,snd[g['a0']:g['a1']]))+8*len(g['v'])+4*(g['a1']-g['a0'])+260
    bits=sum(map(len,snd))*8/(len(snd)*1024/TS); vd,ad=stsd_v(AV.pop()),stsd_a(int(max(map(len,snd))*8*TS/1024),int(os.environ.get('FILM_RATE',bits))); INIT=init(vd,ad)
    # pieces: a chapter is shared out evenly; a new piece starts where the picture cuts
    parts=[]
    for c in T['chapters']:
        a,e=round(c['start']*24),round(c['end']*24); g=[x for x in G if a<=x['n0']<e]; tot=sum(x['size'] for x in g); k=math.ceil(tot/lim)
        while True:
            out=[[]]; run=0
            for x in g:
                if x['cut'] and out[-1] and len(out)<k and run+sum(y['size'] for y in itertools.takewhile(lambda y:y is x or not y['cut'],g[g.index(x):]))/2>tot*len(out)/k: out.append([])
                out[-1].append(x); run+=x['size']
            if max(sum(x['size'] for x in o) for o in out)<=lim*1.25 or k>12: break
            k+=1
        parts+=[dict(ch=c['id'],g=o) for o in out]
    H0=[]; base=0; J=[]; ins=[]
    for i,p in enumerate(parts):
        n0=p['g'][0]['n0']; body=[INIT]; at=len(INIT); F=[]
        for q,g in enumerate(p['g']):
            v=[(z,d-n0-(g['n0']-n0+j)) for j,(o,z,d,k) in enumerate(g['v'])]; a=snd[g['a0']:g['a1']]; m=moof(q+1,v,[len(x) for x in a],(g['n0']-n0)*FD,g['a0']*1024-n0*FD); vb=[g['b'][o:o+z] for o,z,_,_ in g['v']]; nv=sum(map(len,vb)); na=sum(map(len,a)); body+=[m,P('>I4s',8+nv+na,b'mdat'),*vb,*a]; at+=len(m)+8; F.append((at,[(z,d,k) for o,z,d,k in g['v']],at+nv,[len(x) for x in a])); at+=nv+na
        body=b''.join(body); assert len(body)==at; h=index(vd,ad,F,0,n0,p['g'][0]['a0']); h+=P('>I4sQ',1,b'mdat',16+at); name=f'{i+1:02d}'; open(f'{OUT}/parts/{name}.mp4','wb').write(h+body); J.append(dict(name=name,ch=p['ch'],start=n0/24,skip=len(h),size=len(h)+at,shots=[g['name'] for g in p['g'] if g['cut']])); H0+=[(base+a,b,base+c,d) for a,b,c,d in F]; base+=at
    h=index(vd,ad,H0,0,0,0)+P('>I4sQ',1,b'mdat',16+base); open(OUT+'/parts/head.mp4','wb').write(h)
    with open(OUT+'/film.mp4','wb') as f:
        f.write(h)
        for p in J: f.write(open(f"{OUT}/parts/{p['name']}.mp4",'rb').read()[p['skip']:])
    json.dump(dict(parts=J,head=len(h),total=len(h)+base,end=n/24),open(OUT+'/parts.json','w')); print(len(J),'pieces',[round(p['size']/2**20,1) for p in J],'film',round((len(h)+base)/1e6),'MB, sound',round(bits/1e3),'kbps, head',len(h))
if __name__=='__main__': main()
