"""Pay Tribute (1911). Loop only. The treasure lies still; light wanders over the coins, gems flash, a coin drops from the chest, a few more slip down the heap, the necklace sways a little and golden dust hangs in the sun."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(1911,10.,0); K=1.5; art,nn=rd('art'),rd('noneck_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); O=np.ones(sh); el=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
BZ=relief(.6,[(100,100,2.),(450,150,2.8),(620,60,2.4),(880,150,1.6),(930,500,1.4),(950,760,1.),(540,330,1.),(600,440,.5),(440,520,-.45),(640,650,-.35),(830,640,.3),(640,850,-.4),(190,430,-.2),(200,580,-.75),(60,350,.6),(150,720,-1.05),(330,860,-1.45),(500,980,-1.6),(60,950,-1.7),(870,940,-1.0),(640,1050,-1.6),(830,1170,-2.0),(170,1220,-2.5),(420,1290,-2.4),(700,1350,-2.6),(950,1380,-2.7)],s=.03,lo=-3.3,hi=3.)
# ---- the necklace and the pendant are cut out (what differs from the picture without them)
NK=[(715,515),(745,515),(765,545),(790,575),(800,615),(800,672),(755,672),(748,615),(728,585),(718,550)]; PD=[(520,495),(560,495),(560,560),(520,560)]
df=np.abs(G(art,.8)-G(nn,.8)).max(2); cut=lambda p: G(cv2.morphologyEx(np.float32((df>.055)&(P_(p)>.5)),cv2.MORPH_CLOSE,el(4)),.9); nk,pd=cut(NK),cut(PD); bg=plate(art,nn,np.maximum(nk,pd),4,2)
def curtain(t,u,P): w=near(P,(800,90),(190,170))+.8*near(P,(935,110),(90,190)); T=N(t)[:,None]; return np.stack([np.sin(2*np.pi*(2*T/C.T-P[:,1]*.003))*5+np.sin(2*np.pi*(3*T/C.T+P[:,0]*.004))*2.2,np.sin(2*np.pi*(2*T/C.T+P[:,0]*.003))*1.5],-1)*w[None,:,None]
C.layer('bg',rgba(bg,O),BZ,k=K,net=62,mesh=24,atlas='rear',move=curtain)
def swing(c,l,a,ph): return lambda t,u,P: turn(P,c,a*C.osc(t,3,ph)+a*.4*C.osc(t,5,ph*2),1.)+shift(1.6*C.osc(t,5,ph+.2),0*N(t),ss((P[:,1]-c[1]-l*.4)/l))
C.layer('necklace',rgba(art,nk),lambda p: BZ(p)-.06,k=K,net=30,mesh=12,move=swing((732,522),130,1.7,.1)); C.layer('pendant',rgba(art,pd),lambda p: BZ(p)-.06,k=K,net=30,mesh=12,move=swing((539,502),50,2.6,.5))
# ---- coins: one drops from the chest onto the heap below, four slip down the big heap; all of them end behind the green cloth
c=np.zeros((120,120,4),np.float32); yy,xx=np.mgrid[0:120,0:120].astype(np.float32); d=np.hypot(xx-60,yy-60)/54; ang=np.arctan2(yy-60,xx-60); face=.62+.30*np.cos(ang+2.3)*d+.25*np.exp(-((d-.86)/.06)**2)-.28*np.exp(-((d-.74)/.04)**2)+.12*np.sin(ang*3+1)*np.exp(-((d-.4)/.18)**2); c[...,:3]=np.clip(np.array([.26,.62,.88])*face[...,None]*1.12,0,1); c[...,3]=1-ss((d-.95)/.05)
def coin(n,keys,t0,w,flat,spin,share=None):
    """keys: (time after t0, x, y) on the way down; appears lying among the others and ends hidden"""
    q=[(0,keys[0][1],keys[0][2])]+[(t0+a,x,y) for a,x,y in keys]+[(C.T,keys[0][1],keys[0][2])]; end=t0+keys[-1][0]; hop=[(end+.15,keys[0][1],keys[0][2])]
    cx=lambda t: C.per([(a,x) for a,x,_ in sorted(q[1:-1]+hop)],t,.35); cy=lambda t: C.per([(a,y) for a,_,y in sorted(q[1:-1]+hop)],t,.35); trk=C.track('c_'+n,lambda t,u: C.per([(0,0),(t0-.35,0),(t0-.1,1),(end-.02,1),(end+.04,0),(C.T-.01,0)],t,.3)); p0=np.array(keys[0][1:],float)
    def pose(t,u): s=np.clip((N(t)-t0)/(end-t0),0,1); return dict(dx=cx(t)-p0[0],dy=cy(t)-p0[1],rz=spin*s,sy=flat+(1-flat)*.8*np.abs(np.sin(2*np.pi*s*abs(spin)/200.))*np.sin(np.pi*s))
    C.layer('coin_'+n,c,float(BZ(np.array([keys[-1][1:]]))[0])-.10,at=p0-w/2,k=120/w,mode='blend',track=trk,pivot=p0,pose=pose,mesh=20,share=share)
coin('a',[(0,452,489),(.16,440,494),(.30,436,520),(.62,446,838),(.76,455,818),(.92,463,852),(1.15,474,880),(1.45,488,925)],3.0,25,.55,720)
for n,x0,y0,x1,y1,t0,l in(('b',214,664,288,800,6.35,1.2),('c',240,652,316,802,6.55,1.05),('d',262,690,338,812,6.80,.95),('e',196,690,262,806,6.72,1.25)): coin(n,[(0,x0,y0),(l*.3,x0+(x1-x0)*.16,y0+(y1-y0)*.15),(l*.62,x0+(x1-x0)*.55,y0+(y1-y0)*.52),(l,x1,y1)],t0,25,.62,360,'coin_a')
CL=[(262,775),(285,762),(310,770),(325,785),(345,790),(375,805),(390,830),(395,860),(420,880),(445,905),(470,908),(520,902),(590,905),(585,930),(570,960),(572,1000),(570,1040),(500,1055),(440,1055),(390,1045),(340,1025),(280,1000),(200,990),(140,955),(135,920),(145,880),(110,850),(105,820),(150,815),(205,810),(235,790)]
ca,Fc=matte(art,[CL],5); C.layer('cloth',rgba(Fc,ca),lambda p: BZ(p)-.16,k=K,net=300,mesh=26)
# ---- light wandering over gold and gems: every coin belongs to one of six groups that light up one after another
GOLD=[[(310,505),(330,480),(400,470),(400,370),(500,370),(500,430),(600,405),(720,430),(780,480),(835,545),(700,528),(560,508),(430,490)],[(-10,680),(100,640),(200,625),(290,680),(400,800),(540,890),(440,905),(380,800),(260,760),(200,800),(-10,860)],[(-10,850),(90,890),(175,985),(130,1060),(-10,1105)],[(130,1010),(300,1020),(560,1060),(570,960),(600,910),(740,960),(720,1090),(560,1110),(130,1100)],[(755,870),(985,900),(985,1015),(755,980)]]
GEM=[[(75,400),(180,400),(280,460),(270,485),(150,460),(80,440)],[(310,1215),(405,1220),(405,1280),(545,1310),(545,1365),(350,1340),(295,1310),(295,1260)]]
lum=G(art.max(2),.8); m=np.clip((lum-.42)/.30,0,1)*np.clip(sum(P_(p,4) for p in GOLD),0,1)+np.clip((lum-.30)/.30,0,1)*np.clip(sum(P_(p,4) for p in GEM),0,1); m=np.clip(m,0,1); nz=cv2.resize(noise(1024,3,96,3),(sh[0],sh[0]))[:,:sh[1]]; ph=np.mod(X*.0011+Y*.0006+nz*.10,1.); n_=6
for i in range(n_):
    a=m*np.clip(1-np.abs(np.mod(ph*n_-i+n_/2,n_)-n_/2)*1.15,0,1); C.track(f'sh{i}',lambda t,u,i=i: np.clip(.05+.75*np.maximum(np.cos(2*np.pi*(2*N(t)/C.T-i/n_)),0)**5+.12*C.osc(t,7,i*.37),0,1)); C.layer(f'sh{i}',rgba(np.clip(art*1.05,0,1),a),lambda p: BZ(p)-.20,k=K,mode='add',track=f'sh{i}',mesh=60,net=400,res=.8)
g=np.zeros((240,240,4),np.float32); yy,xx=np.mgrid[0:240,0:240].astype(np.float32); dx,dy=(xx-120)/120,(yy-120)/120; dd=np.hypot(dx,dy); st=lambda a,w,l: np.exp(-((-dx*np.sin(a)+dy*np.cos(a))/w)**2)*np.exp(-np.abs(dx*np.cos(a)+dy*np.sin(a))/l); g[...,:3]=1; g[...,3]=np.clip(np.exp(-(dd/.08)**2)+.8*st(.35,.014,.2)+.8*st(.35+np.pi/2,.014,.2)+.18*np.exp(-(dd/.3)**2),0,1)*np.clip((1-dd)*3,0,1)
SP=[[(612,438),(388,1303),(238,668)],[(470,386),(946,934),(62,905)],[(655,487),(366,1240),(176,428)],[(520,462),(640,1062),(502,1332)]]
for j,ps in enumerate(SP):
    ts=[.55+j*.78+3.33*i for i in range(len(ps))]; p0=np.array(ps[0],float)
    C.track(f'st{j}',lambda t,u,ts=ts: np.clip(sum(np.exp(-(np.mod(N(t)-a+5,10.)-5)**2/(2*.13**2)) for a in ts),0,1))
    def pose(t,u,ps=ps,ts=ts,p0=p0):
        tt=np.mod(N(t),10.); k=np.argmin([np.abs(np.mod(tt-a+5,10.)-5) for a in ts],0); q=np.array(ps,float)[k]; z=np.array([float(BZ(np.array([p],float))[0]) for p in ps])[k]; return dict(dx=q[:,0]-p0[0],dy=q[:,1]-p0[1],dz=z-z.max()*0-float(BZ(p0[None])[0]),rz=14*np.sin(2*np.pi*tt/3.33))
    C.layer(f'st{j}',g,float(BZ(p0[None])[0])-.3,at=p0-42,k=240/84,mode='add',track=f'st{j}',tint=(1.,.95,.80),mesh=42,pivot=p0,pose=pose,share=None if j==0 else 'st0')
# ---- sun and golden dust
beam=np.exp(-(((X-(930-.42*Y))/150))**2)*(1-ss((Y-420)/620))*ss((Y+40)/160); C.track('beam',lambda t,u: .17+.06*C.osc(t,1,.2)+.03*C.osc(t,3,.6)); C.layer('beam',np.dstack([O*.42,O*.74,O,beam]).astype(np.float32),-1.2,k=K,mode='add',track='beam',mesh=120,res=.4,pivot=(930,0),pose=lambda t,u: dict(rz=1.2*C.osc(t,1,.45)))
C.particles('dust_c',tex='glow',at=(860,150),z=.6,after='beam',max=70,rate=9.,life=(5,7),size=(.05,.13),vx=(-.18,.10),vy=(-.22,.04),box=(5.5,6,1.5),fade=(.3,.6),color=(1.,.82,.45),alpha=1.,noise=.35)
C.particles('motes',tex='glow',at=(560,640),z=-1.6,after='beam',max=80,rate=10.,life=(6,8),size=(.04,.12),vx=(-.12,.12),vy=(-.08,.12),box=(13,15,4),fade=(.3,.6),color=(1.,.86,.55),alpha=.9,noise=.3)
card=C
