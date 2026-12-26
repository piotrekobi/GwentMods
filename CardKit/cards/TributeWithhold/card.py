"""Withhold Tribute (1912). Loop only. The same room, empty: cobwebs tremble in the draught, a small spider lets itself down from the lid and climbs back, the sun fades behind a cloud and returns, dust drifts through the light."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(1912,10.,0); K=1.5; art,nw=rd('art'),rd('noweb_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); O=np.ones(sh); el=lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
BZ=relief(.6,[(150,80,2.4),(500,120,2.8),(880,120,1.6),(930,450,1.4),(950,760,1.),(540,320,1.),(560,440,1.1),(440,520,-.4),(640,650,-.3),(820,640,.3),(640,830,-.4),(120,420,.2),(200,600,-.2),(60,650,.3),(270,520,-.4),(400,780,-1.),(200,880,-1.3),(700,950,-1.2),(300,1080,-1.8),(850,1100,-1.8),(450,1200,-2.4),(720,1140,-2.2),(170,1290,-2.6),(700,1370,-2.7),(950,1380,-2.6)],s=.03,lo=-3.3,hi=3.)
WL=[(-10,120),(130,130),(175,190),(205,295),(150,385),(100,350),(-10,340)]; WC=[(330,330),(440,318),(620,370),(745,440),(742,495),(710,530),(560,520),(420,500),(320,505)]; WB=[(600,225),(735,225),(715,345),(690,365),(600,345)]
dl=np.clip(G(art,.5)-G(nw,.5),0,1).max(2); wa=lambda p: np.clip((dl-.035)/.20,0,1)*P_(p,3); wm=np.clip(wa(WL)+wa(WC)+wa(WB),0,1); bg=plate(art,nw,np.float32(np.clip(P_(WL,2)+P_(WC,2)+P_(WB,2),0,1)>.5),3,3)
def curtain(t,u,P): w=near(P,(800,90),(190,170))+.8*near(P,(930,110),(90,190)); T=N(t)[:,None]; return np.stack([np.sin(2*np.pi*(2*T/C.T-P[:,1]*.003))*5.5+np.sin(2*np.pi*(3*T/C.T+P[:,0]*.004))*2.4,np.sin(2*np.pi*(2*T/C.T+P[:,0]*.003))*1.6],-1)*w[None,:,None]
C.layer('bg',rgba(bg,O),BZ,k=K,net=62,mesh=24,atlas='rear',move=curtain)
webc=np.clip(np.maximum(art,.75*art+.13),0,1)
def web(c,r,a,ph): T=lambda t: 2*np.pi*N(t)[:,None]/C.T; return lambda t,u,P: np.stack([a*np.sin(2*T(t)+ph*6.28+P[:,1]*.012),a*.7*np.sin(3*T(t)+ph*9+P[:,0]*.010)],-1)*ss(1.05-np.hypot((P[:,0]-c[0])/r[0],(P[:,1]-c[1])/r[1]))[None,:,None]      # a (px): extremely small on purpose, the webs only just breathe
for n,p,c,r,a,dz in(('web_b',WB,(660,285),(75,75),.35,-.05),('web_c',WC,(530,425),(215,110),.55,-.30),('web_l',WL,(75,225),(120,120),.55,-.5)): C.layer(n,rgba(webc,wa(p)),lambda q,dz=dz: BZ(q)+dz,k=K,net=30,mesh=14,move=web(c,r,a,c[0]*.0037))
# light runs along the threads
C.track('gleam',lambda t,u: np.clip(.10+.35*np.maximum(C.osc(t,2,.1),0)**2,0,1)); C.layer('gleam',rgba(webc,wa(WC)*np.clip(1-np.abs(X-560)/160,0,1)),lambda q: BZ(q)-.32,k=K,mode='add',track='gleam',like='web_c',mesh=20)
# ---- the spider on its thread: down in three small steps, a rest, up again
A=np.array([575.,372.]); sp=lambda t: C.per([(0,52),(.6,52),(1.1,78),(1.35,78),(1.9,112),(2.2,113),(2.9,160),(5.0,160),(5.5,136),(5.7,137),(6.3,100),(6.6,100),(7.3,62),(7.6,62),(8.2,52)],t,1.2)
busy=lambda t: np.clip(np.abs(np.gradient(sp(np.arange(C.N)/FPS)))*1.4,0,1); bs=lambda t: np.interp(np.mod(N(t),C.T),np.arange(C.N)/FPS,busy(None)); sw=lambda t: 1.5*C.osc(t,4,.1)+.7*C.osc(t,7,.3)      # degrees
th=np.zeros((300,12,4),np.float32); th[...,:3]=(.62,.70,.76); th[4:296,5:7,3]=.75; zS=float(BZ(np.array([[575.,520.]]))[0])-.55
C.layer('thread',th,zS,at=(A[0]-1.5,A[1]),k=4.,pivot=A,pose=lambda t,u: dict(sy=(sp(t)-9)/75.,rz=sw(t)),mesh=8)
b=unkey(cv2.imread('src/spider.png').astype(np.float32)/255); q=.26; b=np.dstack([cv2.resize(b[...,:3]*b[...,3:],None,fx=q,fy=q,interpolation=cv2.INTER_AREA),cv2.resize(b[...,3],None,fx=q,fy=q,interpolation=cv2.INTER_AREA)]); b[...,:3]=b[...,:3]/np.maximum(b[...,3:],1e-3)*.85; KS=3.5; cc=np.array([.522,.36])*b.shape[0]/KS; at=A-cc
def spider(t,u,P):
    r=np.hypot(*(P-A).T); T=N(t)[:,None]; an=np.arctan2(P[:,1]-A[1]-5,P[:,0]-A[0]); leg=ss((r-11)/12); wig=(np.sin(2*np.pi*(20*T/C.T)+np.round(an*1.3)*2.4)*9*bs(t)[:,None]+np.sin(2*np.pi*(3*T/C.T)+an*2)*1.6)*leg; l=sp(t); a=np.radians(sw(t))
    o=turn(P,A,wig,1.) if 0 else np.stack([-(P[:,1]-A[1])*np.radians(wig),(P[:,0]-A[0])*np.radians(wig)],-1); return o+shift(-np.sin(a)*l,np.cos(a)*l,np.ones(len(P)))
C.layer('spider',b,zS-.02,at=at,k=KS,net=8,mesh=5,move=spider)
# ---- light: a cloud passes at 3.5-6.5
sun=lambda t: C.per([(0,1),(2.8,1),(4.6,.15),(5.6,.10),(7.6,.95)],t,8); lum=G(art,1.2); warm=np.clip((lum[...,2]-.36)/.34,0,1)*np.clip((lum[...,2]-lum[...,0]-.12)/.2,0,1)
C.track('sun',lambda t,u: np.clip(.02+.20*sun(t)+.02*C.osc(t,5),0,1)); C.layer('sun',rgba(np.clip(art,0,1),warm),lambda p: BZ(p)-.6,k=K,mode='add',track='sun',mesh=60,net=400,res=.6)
C.track('cloud',lambda t,u: .36*(1-sun(t))); C.layer('cloud',np.dstack([O*.05,O*.04,O*.035,O*.55+.45*warm]).astype(np.float32),-3.2,k=K,mode='blend',track='cloud',mesh=200,res=.25)
beam=np.exp(-(((X-(930-.42*Y))/150))**2)*(1-ss((Y-420)/620))*ss((Y+40)/160); C.track('beam',lambda t,u: .02+.11*sun(t)); C.layer('beam',np.dstack([O*.40,O*.70,O,beam]).astype(np.float32),-1.2,k=K,mode='add',track='beam',mesh=120,res=.4,pivot=(930,0),pose=lambda t,u: dict(rz=1.2*C.osc(t,1,.45)))
C.particles('dust_c',tex='glow',at=(860,150),z=.6,after='beam',max=60,rate=8.,life=(5,7),size=(.04,.11),vx=(-.18,.10),vy=(-.22,.04),box=(5.5,6,1.5),fade=(.3,.6),color=(1.,.80,.45),alpha=.9,noise=.35)
C.particles('motes',tex='glow',at=(560,700),z=-1.8,after='beam',max=110,rate=14.,life=(6,8),size=(.04,.12),vx=(-.16,.10),vy=(-.12,.10),box=(13,15,4),fade=(.3,.6),color=(1.,.80,.52),alpha=.8,noise=.35)
C.particles('haze',tex='fog',at=(560,1000),z=-1.9,after='beam',max=14,rate=1.4,life=(8,10),size=(4,7),vx=(-.25,.2),vy=(0,.12),box=(13,5,1),fade=(.4,.6),color=(.62,.40,.22),alpha=.08,tx=2,ty=2,bright=1.,spin=5.)
card=C
