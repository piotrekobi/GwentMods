"""Makes a card from its card.py. Run it from this folder:

    python make.py Cargo                    the finished card -> UnityProject/Assets/Cards/5579_native
    python make.py Cargo look l 0,2,4,6     quick pictures of it at these seconds, without Blender and Unity (i = intro, l = loop) -> preview/look.jpg
    python make.py Cargo video              the same as a video, needs ffmpeg -> preview/video.mp4
    python make.py Cargo changed bg_1       after repainting src/bg_1.png: saves your change, so it can go into a pull request
"""
import glob,json,os,shutil,subprocess,sys
HERE=os.path.dirname(os.path.abspath(__file__)); PY=sys.executable

def run(*a,**k):
    if subprocess.run(a,**k).returncode: raise SystemExit('Stopped, see the message above.')

def blender():
    for b in [os.environ.get('BLENDER',''),shutil.which('blender') or '',*sorted(glob.glob('C:/Program Files/Blender Foundation/*/blender.exe'),reverse=True)]:
        if b and os.path.exists(b): return b
    raise SystemExit("Blender wasn't found. Install it from blender.org, or put the path of blender.exe into the BLENDER environment variable.")

def main():
    if len(sys.argv)<2: raise SystemExit(__doc__+'\nCards: '+', '.join(sorted(os.listdir(HERE+'/cards'))))
    name,*what=sys.argv[1:]; card=f'{HERE}/cards/{name}'
    if not os.path.exists(card+'/card.py'): raise SystemExit(f'There is no cards/{name}/card.py. Cards: '+', '.join(sorted(os.listdir(HERE+'/cards'))))
    import prepare
    if what[:1]==['changed']: prepare.change(card,what[1]); return print('Saved changes/'+what[1]+'.webp')
    for d in ('src','layers','out','preview'): os.makedirs(f'{card}/{d}',exist_ok=True)
    if not os.listdir(card+'/src'): prepare.prepare(card)
    if os.path.exists(card+'/parts.py'): run(PY,'parts.py',cwd=card)
    if what[:1]==['look']: run(PY,'render.py',card,'sheet','look.jpg',*what[1:3],'800','4',cwd=HERE); return print(card+'/preview/look.jpg')
    if what[:1]==['video']: run(PY,'render.py',card,'video','video.mp4','900',cwd=HERE); return print(card+'/preview/video.mp4')
    run(PY,'export.py',card,cwd=HERE)
    log=subprocess.run([blender(),'--background','--factory-startup','--python','build_fbx.py','--',card],cwd=HERE,capture_output=True,text=True,errors='replace').stdout
    if 'DONE' not in log: raise SystemExit(log[-3000:]+'\nBlender could not make the model.')
    j=json.load(open(card+'/out/card.json')); to=f"{HERE}/../UnityProject/Assets/Cards/{j['id']}_native"; os.makedirs(to+'/Textures',exist_ok=True)
    for f in ('card.json','card.fbx','rest.txt'): shutil.copy(f'{card}/out/{f}',to)
    fbx=open(to+'/card.fbx','rb').read(); here=os.path.realpath(HERE).replace('/','\\').encode(errors='replace')      # Blender writes the path of your folder into the model
    open(to+'/card.fbx','wb').write(fbx.replace(here,b'_'*len(here)).replace(here.replace(b'\\',b'/'),b'_'*len(here)))
    for a in j['atlases']: shutil.copy(f'{card}/out/{a}.png',to+'/Textures/')
    for t in {p['tex'] for p in j['particles']}-set(j['atlases']): shutil.copy(next(p for p in (f'{card}/tex/{t}.png',f'{HERE}/tex/{t}.png') if os.path.exists(p)),to+'/Textures/')
    print(f"\nNow in Unity: Premium Cards > Make Again > Card From CardKit, choose {j['id']}_native. Then Premium Cards > Build This Card.")

if __name__=='__main__': main()
