"""Makes the pictures a card is cut from: src/*.png = the painting from your own copy of the game + our changes to it (changes/).

changes/<name>.webp   what has to be added to the enlarged painting, 128 = nothing. A finer version of it, or one with a part repainted
changes/<name>.png    a picture made for this card, used as it is
"""
import glob,json,os,re
import cv2,numpy as np

SIZE=(1488,2136)      # 1.5 pixels per painting pixel

def gwent():
    """folder of the game: the GWENT variable, Directory.Build.props of this repository, or the usual places"""
    here=os.path.dirname(os.path.abspath(__file__)); props=os.path.join(here,'..','Directory.Build.props'); c=[os.environ.get('GWENT','')]
    if os.path.exists(props): c+=re.findall(r'<GwentRoot>(.*?)</GwentRoot>',open(props,encoding='utf-8-sig').read())
    c+=[d+p for d in ('C:/','D:/','E:/','F:/') for p in ('GOG Galaxy/Games/Gwent','GOG Games/Gwent','Program Files (x86)/GOG Galaxy/Games/Gwent','SteamLibrary/steamapps/common/Gwent','Program Files (x86)/Steam/steamapps/common/Gwent')]
    for d in c:
        if d and os.path.isdir(os.path.join(d,'Gwent_Data')): return d
    raise SystemExit("Gwent wasn't found. Put its folder into the GWENT environment variable.")

def painting(game,art):
    """the picture of the standard card (blue, green, red)"""
    import UnityPy
    for o in UnityPy.load(f'{game}/Gwent_Data/StreamingAssets/bundledassets/cardassets/textures/standard/uber/{art}0000').objects:
        if o.type.name=='Texture2D': return np.asarray(o.read().image.convert('RGB'))[...,::-1].copy()

def enlarge(picture,part): w,h=part; return cv2.resize(picture[:h,:w],SIZE,interpolation=cv2.INTER_CUBIC)

def prepare(card):
    j=json.load(open(f'{card}/changes/painting.json')); base=enlarge(painting(gwent(),j['art']),j['painting']); os.makedirs(f'{card}/src',exist_ok=True)
    cv2.imwrite(f'{card}/src/art.png',base)      # a card without changes/art.webp starts with the plain painting
    for f in glob.glob(f'{card}/changes/*.*'):
        n,e=os.path.splitext(os.path.basename(f))
        if e=='.webp': cv2.imwrite(f'{card}/src/{n}.png',base+cv2.imread(f,cv2.IMREAD_COLOR)-np.uint8(128))
        elif e=='.png': cv2.imwrite(f'{card}/src/{n}.png',cv2.imread(f,-1))

def change(card,name):
    """the other way round: saves a repainted src/<name>.png as changes/<name>.webp"""
    from PIL import Image
    j=json.load(open(f'{card}/changes/painting.json')); base=enlarge(painting(gwent(),j['art']),j['painting']); a=cv2.imread(f'{card}/src/{name}.png'); assert a is not None and a.shape==base.shape,f'src/{name}.png has to be {SIZE[0]}x{SIZE[1]}'
    Image.fromarray((a-base+np.uint8(128))[...,::-1]).save(f'{card}/changes/{name}.webp',lossless=True,quality=100,method=6)
