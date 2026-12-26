"""Frog (4073). A firefly flies past a horned toad's nose; the toad snaps it up. Then the toad sits and digests while the insect still wriggles in the corner of its mouth."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(4073,8.,2.4); K=1.5; art,bg,op,sh_=rd('art'),rd('bg_1'),rd('open_1'),rd('shut_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K
FROG=[(166,470),(165,440),(168,415),(180,388),(200,362),(218,332),(236,302),(252,284),(250,262),(243,235),(250,232),(258,248),(259,205),(263,175),(263,148),(258,115),(272,133),(290,150),(291,166),(312,188),(342,220),(366,236),(388,239),(402,222),(416,204),(434,192),(438,184),(456,186),(474,172),(487,150),(494,142),(501,146),(497,162),(490,184),(489,200),(503,204),(508,230),(508,258),(520,276),(541,298),(562,318),(600,344),(640,364),(664,384),(680,404),(690,432),(712,434),(738,450),(764,468),(782,452),(806,449),(832,470),(872,510),(898,560),(917,602),(932,650),(950,690),(955,722),(940,760),(925,796),(936,836),(915,836),(895,790),(866,808),(830,822),(808,850),(806,985),(700,972),(615,960),(604,935),(600,975),(560,1000),(560,960),(520,905),(480,865),(425,858),(440,845),(470,838),(450,815),(400,765),(345,705),(300,662),(250,632),(218,606),(200,575),(182,530),(176,500)]
JAW=[(164,452),(166,420),(190,412),(213,412),(267,418),(320,430),(367,445),(410,458),(447,472),(480,490),(513,512),(545,540),(560,570),(533,602),(487,642),(420,682),(347,712),(287,719),(233,698),(200,655),(190,587),(193,535),(178,502)]
FLY=[(466,530),(476,527),(488,536),(502,565),(515,595),(521,618),(522,640),(513,650),(500,648),(489,630),(477,598),(468,565)]
f=np.array
lx,ly=f([(160,440),(190,444),(213,447),(267,454),(320,466),(367,480),(410,493),(447,507),(480,526),(513,547),(552,574)],float).T; jx,jy=f([(160,455),(178,520),(192,610),(200,655),(233,698),(287,719),(347,712),(420,682),(487,642),(533,602),(552,575)],float).T
lip=lambda x: np.interp(x,lx,ly); jaw=lambda x: np.interp(x,jx,jy)
# ---- timing
CATCH=1.02; hold=lambda t,u,*k: C.key(u,*k)
def openq(u): return C.key(u,(0,0),(.70,0),(.86,1.06),(1.00,1.),(1.10,.30),(1.17,0),(2.4,0),sm=.45)
def lunge(u): return C.key(u,(0,0),(.35,.0),(.66,-.45),(.90,.95),(1.08,1.),(1.24,.75),(1.5,-.10),(1.8,.05),(2.1,0),(2.4,0),sm=1.1)
def blink(t,u): return C.per([(0,0),(2.55,0),(2.68,1),(2.76,1),(2.98,0),(5.70,0),(5.82,1),(5.88,1),(6.02,0),(6.10,0),(6.21,1),(6.29,1),(6.55,0)],t,.6)*(1 if u is None else 0)+C.key(u,(0,0),(.78,0),(.9,.85),(1.2,1),(1.42,1),(1.62,0),(1.95,0),(2.4,0),sm=.7)
def gulp(t,u): return C.per([(0,0),(2.5,0),(2.72,1),(3.0,.15),(3.2,0),(5.75,0),(6.2,1),(6.5,.1),(6.8,0)],t,1)*(1 if u is None else 0)+C.key(u,(0,0),(1.2,0),(1.38,1.3),(1.62,.1),(1.8,0),(2.4,0),sm=1)
def wrig(t,u):
    e=C.per([(0,0),(1.0,0),(1.2,1),(1.9,.9),(2.2,0),(3.9,0),(4.05,1),(5.2,.8),(5.5,0),(7.0,0),(7.15,.8),(7.6,.5),(7.85,0)],t,1)*(1 if u is None else ss(u,2.3,2.4)*0+0)+C.key(u,(0,0),(1.0,0),(1.2,1.5),(1.8,1.),(2.15,.2),(2.4,0),sm=1); q=np.asarray(t); return e*(np.sin(2*np.pi*4.5*q)+.5*np.sin(2*np.pi*7*q+1))
def flypath(u):
    if u is None: return 0.,0.,0.
    x=C.key(u,(0,-430),(.22,-318),(.45,-286),(.66,-196),(.82,-108),(.95,-46),(1.10,0),(2.4,0),sm=1); y=C.key(u,(0,196),(.22,-20),(.45,-96),(.66,70),(.82,96),(.95,52),(1.10,0),(2.4,0),sm=1); r=C.key(u,(0,-118),(.25,-80),(.45,-30),(.66,20),(.85,-70),(1.0,-60),(1.14,0),(2.4,0),sm=1); return x,y+5*np.sin(u*34)*ss(1.0-u,0,.3),r
def body(t,u,P,chin=True):
    x,y=P.T; o=np.zeros((len(t),len(P),2)); hd=ss((735-x)/330)*ss((905-y)/270); o+=shift(-30*lunge(u),7*lunge(u),hd)+turn(P,(620,560),-3.2*lunge(u),hd)
    th=C.osc(t,8)*C.per([(0,1),(2.4,1),(2.6,.1),(3.1,.1),(3.5,1),(5.6,1),(5.8,.1),(6.6,.1),(7,1)],t,3)      # the quick flutter of a toad's throat stops while it swallows
    low=ss((y-lip(np.clip(x,170,540))-14)/60); o+=swell(P,(400,470),.022*th+.05*gulp(t,u),near(P,(330,600),(190,130))*low)
    o+=swell(P,(700,640),.012*C.osc(t,2),near(P,(690,520),(230,240))); o+=shift(-2.2*C.osc(t,1,.1),1.6*C.osc(t,2,.2),hd)
    e=near(P,(468,258),(75,85)); o+=shift(-1.5*blink(t,u),6*blink(t,u),e)
    if chin: q=np.maximum(openq(u),0)*np.ones(len(t)); d=np.maximum(jaw(x)-lip(x),0); h=y-lip(x); s=h/np.maximum(d,1); w=np.where((x>160)&(x<552),.82*d*ss(h,-32,-4)*np.interp(s,[0,.3,2.4],[1,1,0]),0); o[...,1]+=q[:,None]*w[None]
    return o
def maw(t,u,P):
    q=np.clip(openq(u)*np.ones(len(t)),0,1.1)[:,None]; o=body(t,u,P,False); o[...,1]+=((P[:,1]-lip(P[:,0]))*np.where(P[:,1]>lip(P[:,0]),1,0))[None]*(q-1); return o
def corner(t,u): return body(t,u,f([[474.,535.]]),False)[:,0]*(1 if u is None else ss(u,.9,1.12)[:,None])
def fly(t,u,P):
    x,y,r=flypath(u); c=corner(t,u); w=ss((P[:,1]-530)/40) if u is None else 1.; return turn(P,(474,535),r+7*wrig(t,u))+shift(np.ones(len(t))*x+c[:,0],np.ones(len(t))*y+c[:,1],np.ones(len(P)))
tail=lambda t,u: fly(t,u,f([[505.,630.]]))[:,0]
# ---- layers
reed=lambda t,P: grass(C,t,P,1060,560,8,.2)*(ss((190-P[:,0])/60)*ss((P[:,1]-330)/80)*ss((1080-P[:,1])/60))[None,:,None]+grass(C,t,P,640,250,9,.6,(2,5))*(ss((P[:,0]-880)/60)*ss((660-P[:,1])/60))[None,:,None]
def ground(t,u,P): w=ss((P[:,1]-1075)/110)*ss((P[:,0]-150)/60); T=np.asarray(t)[:,None]; return reed(t,P)+np.stack([(np.sin(2*np.pi*(2*T/C.T+P[:,1]*.012))*4.5+np.sin(2*np.pi*(3*T/C.T-P[:,1]*.021+P[:,0]*.004))*2.5)*w,np.sin(2*np.pi*(3*T/C.T+P[:,0]*.009+P[:,1]*.008))*2.6*w],-1)
FL=[(158,155,62),(60,375,42),(670,200,48),(915,112,58),(100,278,20),(902,206,20),(776,64,34),(832,370,34),(866,422,30),(66,1230,46)]; tw=[]
Mf=np.maximum.reduce([P_(FROG)]+[np.float32(np.hypot(X-x,Y-y)<r*1.2) for x,y,r in FL]); bgp=plate(art,bg,Mf); diff=np.clip(art-bg-.015,0,1)*(1-G(np.float32(P_(FROG)>.5),3))[...,None]
C.layer('bg',rgba(bgp,np.ones(sh)),relief(2.6,[(500,100,3.2),(100,300,2.4),(900,300,2.4),(500,500,2.6),(330,800,-.9),(520,1000,-1.2),(150,900,-.2),(850,950,.6),(500,1250,-1.6),(500,1424,-2.4),(60,1424,-2.4)],lo=-2.6,hi=3.4),k=K,net=95,mesh=34,atlas='rear',move=ground)
for i,(x,y,r) in enumerate(FL):
    m=np.clip(1.6*(1-np.hypot(X-x,Y-y)/(r*1.35)),0,1); t0=i*.137
    C.track(f'tw{i}',lambda t,u,t0=t0,i=i: .82+.28*C.osc(t,2+i%3,t0)+.14*C.osc(t,5+i%2,t0*3))
    C.layer(f'fire{i}',rgba(diff*1.15,m),2.2 if y<1000 else -2.6,k=K,mode='add',track=f'tw{i}',mesh=40,pivot=(x,y),pose=lambda t,u,t0=t0,i=i,r=r: dict(dx=(10+r*.32)*C.osc(t,1+i%2,t0),dy=(8+r*.26)*C.osc(t,2-i%2,t0+.31)+4*C.osc(t,3,t0),rz=8*C.osc(t,1,t0)))
fa,F=matte(art,[FROG],7); mi=G(P_([(444,515),(500,515),(560,560),(566,690),(440,700),(436,600)]),10)[...,None]; skin=F*(1-mi)+sh_*mi
Z=relief(.2,[(230,420,-1.0),(330,430,-1.1),(468,250,-.9),(500,400,-.8),(330,620,-.4),(640,480,.1),(720,740,-.6),(600,900,-.9),(860,650,.5),(800,460,.9),(850,900,.8),(265,140,.2),(495,150,-.4),(420,800,.2)],lo=-1.3,hi=1.)
C.layer('frog',rgba(skin,fa),Z,k=K,net=38,mesh=15,move=body)
C.track('lamp',lambda t,u: (.85+.16*C.osc(t,5,.1)+.11*C.osc(t,12,.4)+.05*np.abs(wrig(t,u)))*(1 if u is None else 1))
near_=lambda t,u: 1. if u is None else ss(u,.95,1.15)
C.track('lampskin',lambda t,u: C.tr['lamp'][0 if u is not None else 1]*near_(t,u))
C.layer('lit',rgba(np.clip(art-sh_,0,1)*(1-G(P_(FLY),1.5))[...,None],mi[...,0]),lambda p:Z(p)-.03,k=K,mode='add',track='lampskin',like='frog',mesh=30)
# eyelids: the painted open eye stays below, two lids meet at the slit
sx,sy=f([(425,259),(436,256),(450,251),(470,249),(490,252),(510,260)],float).T; slit=np.interp(X,sx,sy); EYE=P_([(427,262),(424,240),(432,222),(448,210),(470,205),(492,207),(506,222),(509,250),(508,275),(500,296),(484,309),(462,310),(444,300),(431,283)],1.2)
def lid(up):
    def mv(t,u,P): c=np.clip(blink(t,u),0,1)[:,None]; e=203. if up else 313.; o=body(t,u,P); o[...,1]+=(e-P[:,1])*(1-c)*.985; return o
    return mv
C.track('lidon',lambda t,u: ss(np.clip(blink(t,u),0,1),.03,.15)); C.layer('lidl',rgba(sh_,EYE*ss((Y-slit)/2.)),lambda p:Z(p)-.05,k=K,net=22,mesh=9,move=lid(False),mode='blend',track='lidon'); C.layer('lidu',rgba(sh_,EYE*ss((slit-Y)/2.+1)),lambda p:Z(p)-.05,k=K,net=22,mesh=9,move=lid(True),mode='blend',track='lidon')
ja,J=matte(op,[JAW],4); C.track('mawon',lambda t,u: ss(np.clip(openq(u)*np.ones(len(t)),0,1),.02,.12)); C.layer('maw',rgba(J,ja*ss((Y-lip(X)+30)/16)*ss((560-X)/14)),lambda p:Z(p)-.08,k=K,net=27,mesh=12,move=maw,mode='blend',track='mawon')
ya,YF=matte(art,[FLY],3,scale=1.); C.layer('fly',rgba(YF,ya),lambda p:Z(p)-.25,k=K,net=26,mesh=9,move=fly,res=1.3)
g=np.zeros((300,300,4),np.float32); yy,xx=np.mgrid[0:300,0:300]; d=np.hypot(xx-150,yy-150)/150; g[...,:3]=1; g[...,3]=(.75*np.exp(-(d/.10)**2)+.36*np.exp(-(d/.34)**2)+.10*np.exp(-(d/.6)**2))*np.clip((1-d)*3,0,1)
C.track('fl',lambda t,u: C.tr['lamp'][0 if u is not None else 1]*(1.6 if u is None else 1.6+.9*(1-ss(u,1.0,1.3))))
C.layer('flyglow',g,-1.5,at=(505-150,630-150),mode='add',track='fl',tint=(.10,.27,.55),mesh=100,pivot=(505,630),pose=lambda t,u: dict(dx=tail(t,u)[:,0],dy=tail(t,u)[:,1]))
STEM=[(-20,930),(12,960),(40,1010),(78,1090),(112,1190),(150,1310),(190,1440),(-20,1440)]
C.layer('stem',rgba(art,P_(STEM,1.5)*(1-np.clip(1.5*(1-np.hypot(X-66,Y-1230)/50),0,1)*0)),-2.4,k=K,net=130,mesh=60,atlas='rear',move=lambda t,u,P: shift(5*C.osc(t,1,.4)+2*C.osc(t,3,.1),0,ss((1440-P[:,1])/480)))
# ---- air: mist over the water, small fireflies, sparks shed by the insect
C.particles('mist_far',tex='fog',at=(500,900),z=1.6,after='bg',max=26,rate=2.6,life=(6,8),size=(4,8),vx=(-.35,.3),vy=(0,.18),box=(16,3,1),fade=(.35,.6),color=(.30,.36,.34),alpha=.26,tx=2,ty=2,bright=1.,spin=6.)
C.particles('mist_near',tex='fog',at=(560,1330),z=-2.8,after='stem',max=20,rate=2.,life=(6,8),size=(4,7),vx=(-.4,-.1),vy=(-.05,.12),box=(13,1.4,.5),fade=(.35,.6),color=(.42,.40,.32),alpha=.24,tx=2,ty=2,bright=1.,spin=6.)
C.particles('flies',tex='glow',at=(520,420),z=1.8,after='fire9',max=26,rate=3.2,life=(4,7),size=(.12,.34),vx=(-.4,.4),vy=(-.12,.35),box=(14,11,2),fade=(.35,.6),color=(.35,.62,.80),alpha=.75,noise=.5)
C.track('shed',lambda t,u: .25*np.ones(len(t)) if u is None else .25+2.6*(1-ss(u,1.0,1.25)))
C.particles('shed',tex='glow',at=(505,630),z=-1.6,after='fly',bone='flyglow',world=True,track='shed',max=60,rate=16.,life=(.5,1.1),size=(.05,.16),vx=(-.3,.3),vy=(-.7,.05),shape='ball',radius=.12,fade=(.05,.35),color=(.30,.60,1.),alpha=.9)
card=C
