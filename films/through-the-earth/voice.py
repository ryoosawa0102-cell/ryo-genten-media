"""Speak every line of script.py with Kokoro-82M (Apache 2.0). usage: voice.py OUT part/of [ids...]"""
import sys,os,json,numpy as np,soundfile as sf
import script
S=os.environ.get('FILM_SCRATCH','/tmp/claude-0/s/442179176133/scratchpad'); VOICE='af_heart'; SPEED=.87
def model():
    import onnxruntime as ort; from kokoro_onnx import Kokoro
    so=ort.SessionOptions(); so.intra_op_num_threads=1; so.inter_op_num_threads=1
    return Kokoro.from_session(ort.InferenceSession(S+'/tts/kokoro-v1.0.onnx',so,providers=['CPUExecutionProvider']),S+'/tts/voices-v1.0.bin')
FIX={'h4':[('ɪndʒˈɜː','ˈɪŋə')]} # names the phonemiser gets wrong: (what it says, what it should say)
def take(M,l,speed):
    ph=M.tokenizer.phonemize(spoken(l),'en-us')
    for a,b in FIX.get(l['id'],[]): assert a in ph,(l['id'],ph); ph=ph.replace(a,b)
    return M.create(ph,voice=VOICE,speed=speed,lang='en-us',is_phonemes=True) if l['id'] in FIX else M.create(spoken(l),voice=VOICE,speed=speed,lang='en-us')
CUT={'l11':(5.76,5.88,208974)} # a pause made shorter (from, to: seconds), then silence up to this many samples: what follows keeps its place
def spoken(l): return (l['say'] or l['en']).replace('|',' ').replace('  ',' ')
def trim(a,sr,pre=.03,post=.12):
    e=np.sqrt(np.convolve(a*a,np.ones(240)/240,'same')); on=np.flatnonzero(e>.0035*max(1,e.max()/.1)); i=max(0,on[0]-int(pre*sr)); j=min(len(a),on[-1]+int(post*sr)); a=a[i:j].copy(); n=int(.01*sr); a[:n]*=np.linspace(0,1,n); n=int(.06*sr); a[-n:]*=np.linspace(1,0,n)**2; return a
if __name__=='__main__':
    out=sys.argv[1]; k,n=map(int,sys.argv[2].split('/')); ids=sys.argv[3:]; os.makedirs(out,exist_ok=True); M=model(); L=[l for c in script.CH for l in c['lines']]; L=[l for l in L if not ids or l['id'] in ids]
    for l in sorted(L,key=lambda l:-len(l['en']))[k::n]:
        a,sr=take(M,l,l.get('speed',SPEED)); a=trim(np.asarray(a,'f8'),sr)
        if l['id'] in CUT:
            p,q,n=CUT[l['id']]; p,q=int(p*sr),int(q*sr); r=np.linspace(0,1,120); a=np.r_[a[:p],a[p:p+120]*(1-r)+a[q:q+120]*r,a[q+120:]]; a=np.r_[a,np.zeros(n-len(a))]
        sf.write(f"{out}/{l['id']}.wav",a,sr); print(l['id'],round(len(a)/sr,2),flush=True)
