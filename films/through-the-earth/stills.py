"""Pictures of the film that appear inside the film (the strip of film in c10b, the screen in l12*): taken from finished shots -> $S/stills.
Run it when the shots below exist, then render c10b and l12, l12b, l12c, l12d."""
import os,subprocess,film
AT=dict(a1=.75,a7=.6,b6b=.6,b10=.6,c1=.5,c3b=.45,c4=.5,c8=.6,l8c=3.5) # part of the shot, or seconds
def main():
    S=film.S; os.makedirs(S+'/stills',exist_ok=True)
    for s in film.load():
        if s['name'] in AT:
            x=AT[s['name']]; t=x if x>1 else x*(s['f1']-s['f0'])/film.FPS; n='screen' if s['name']=='l8c' else s['name']; subprocess.run(['ffmpeg','-y','-loglevel','error','-ss',f'{t:.3f}','-i',f"{S}/shots/{s['name']}.mp4",'-frames:v','1',f'{S}/stills/{n}.png'],check=True); print(n,round(t,2))
if __name__=='__main__': main()
