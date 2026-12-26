"""Explosives (5580). In the dark the end of the fuse catches: sparks strike, light floods the wall; then it burns, spitting sparks, the light never still, smoke curling up."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(5580,8.,2.4); K=1.5; art,un=rd('art'),rd('unlit_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); TIP=(290.,248.); IG=.42
D=np.hypot(X-TIP[0],Y-TIP[1])
# ---- the painting without its embers and without the painted rays of the spark
r8=lambda a: np.uint8(np.clip(a,0,1)*255); emb=np.zeros(sh,np.float32)
for x,y,rx,ry in((848,172,24,20),(798,250,28,24),(872,432,22,18),(846,548,16,12),(143,1042,20,34),(246,1030,26,34),(207,1155,16,16),(113,742,10,16),(170,728,10,16)): cv2.ellipse(emb,(int(x*K),int(y*K)),(int(rx*K),int(ry*K)),0,0,360,1.,-1)
s_=.5; sm=cv2.resize(r8(art),None,fx=s_,fy=s_,interpolation=cv2.INTER_AREA); ip=cv2.inpaint(sm,np.uint8(cv2.resize(emb,(sm.shape[1],sm.shape[0]))>.3)*255,6,cv2.INPAINT_TELEA); ip=cv2.resize(ip,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255; e=G(emb,4)[...,None]; clean=art*(1-e)+(ip+(un-G(un,6))*.6)*e
op=cv2.morphologyEx(cv2.resize(clean,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))); op=G(cv2.resize(op,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC),7); rays=np.clip(clean-op,0,1)*np.array([.9,1.,1.]); near_=G(P_([(300,262),(285,205),(200,170),(110,200),(70,290),(90,420),(190,450),(290,400),(318,330),(312,290)]),16); yel=np.clip((clean[...,2]-clean[...,0]-.30)/.25,0,1); w=(near_*G(yel,1.5))[...,None]; lit=clean*(1-w)+np.minimum(clean,op+np.clip(un-G(un,8),-.06,.06))*w; rays=np.clip(clean-lit,0,1)
# ---- wall and bomb, unlit and lit, on one relief: the bomb leans out of the wall
Z=relief(.6,[(500,560,-2.0),(420,700,-1.4),(620,700,-1.3),(540,1000,-1.5),(540,420,-1.7),(440,330,-1.3),(320,280,-1.2),(330,560,0),(700,600,.6),(700,950,.6),(400,1000,.2),(150,500,.8),(850,300,.5),(860,800,1.),(100,1000,-1.),(60,1300,-1.9),(500,1350,-1.6),(900,1300,-1.4),(150,100,1.2),(650,150,1.4)],s=.05,lo=-2.2,hi=1.6)
def wall(t,u,P): return grass(C,t,P,1130,770,7,.1,(2,3))*(near(P,(40,930),(130,230),.6)[None,:,None])+grass(C,t,P,1240,1090,4,.4,(3,4))*(near(P,(230,1130),(130,130),.6)[None,:,None])+shift(1.6*C.osc(t,2,.2),.8*C.osc(t,3),near(P,(355,430),(70,70),.7))
B=un*np.array([.62,.58,.60]); C.layer('dark',rgba(np.clip(B,0,1),np.ones(sh)),Z,k=K,net=62,mesh=31,atlas='main',move=wall)
fl=lambda t: .5+.5*(.42*np.sin(2*np.pi*13*N(t)/8)+.30*np.sin(2*np.pi*29*N(t)/8+1.3)+.28*np.sin(2*np.pi*47*N(t)/8+2.1))      # restless firelight 0..1
C.track('lit',lambda t,u: (.86+.14*fl(t))*(1. if u is None else C.key(u,(0,.0),(IG-.02,0),(IG+.03,.55),(IG+.08,.15),(IG+.16,.8),(IG+.24,.40),(IG+.42,1.),(2.4,1.),sm=.4)))
C.layer('lit',rgba(lit,np.ones(sh)),Z,k=K,mode='blend',track='lit',atlas='light',like='dark',mesh=31)
warm=np.exp(-(D/330)**2); C.track('glow',lambda t,u: (.10+.20*fl(N(t)+.13))*(1. if u is None else ss(u,IG,IG+.1))+(0 if u is None else C.key(u,(0,0),(IG-.03,0),(IG+.04,.55),(IG+.13,.12),(IG+.22,.42),(IG+.6,.10),(1.6,0),(2.4,0),sm=.4)))
C.layer('relight',rgba(np.clip(lit*np.array([.35,.75,1.])*1.2,0,1),warm),Z,k=K,mode='add',track='glow',like='dark',mesh=31,res=.6)
# ---- the spark: painted rays, shivering and turning, in two alternating copies; hot heart
for i in(0,1):
    C.track(f'ray{i}',lambda t,u,i=i: np.clip(.55+(.45 if i else -.45)*np.sin(2*np.pi*(27+4*i)*N(t)/8+i*2),0,1)*(1. if u is None else ss(u,IG,IG+.06))+(0 if u is None else C.key(u,(0,0),(IG-.02,0),(IG+.05,.35),(IG+.3,.1),(1.2,0),(2.4,0),sm=.4)))
    C.layer(f'rays{i}',rgba(np.clip(rays*1.25,0,1),np.ones(sh)),-.9-.05*i,k=K,mode='add',track=f'ray{i}',mesh=40,pivot=TIP,pose=lambda t,u,i=i: dict(rz=(9*np.sin(2*np.pi*(11+6*i)*N(t)/8+i)+7*np.sin(2*np.pi*(23-4*i)*N(t)/8)),sx=1+.12*np.sin(2*np.pi*(17+6*i)*N(t)/8+2*i)+C.key(u,(0,0),(IG,-.4),(IG+.08,.35),(IG+.5,0),(2.4,0),sm=.5),sy=1+.12*np.sin(2*np.pi*(19+5*i)*N(t)/8+i)+C.key(u,(0,0),(IG,-.4),(IG+.08,.35),(IG+.5,0),(2.4,0),sm=.5)))
def spot(n,rad,tint,trk,z,g):
    q=np.zeros((300,300,4),np.float32); yy,xx=np.mgrid[0:300,0:300]; d=np.hypot(xx-150,yy-150)/150; q[...,:3]=1; q[...,3]=(.8*np.exp(-(d/g[0])**2)+.35*np.exp(-(d/g[1])**2))*np.clip((1-d)*3,0,1); C.layer(n,q,z,at=(TIP[0]-rad,TIP[1]-rad),k=150/rad,mode='add',track=trk,tint=tint,mesh=rad,pivot=TIP,pose=lambda t,u: dict(dx=2.2*np.sin(2*np.pi*31*N(t)/8)+C.key(u,(0,-24),(IG,-24),(IG+.25,0),(2.4,0)),dy=2.2*np.sin(2*np.pi*37*N(t)/8+1)+C.key(u,(0,20),(IG,20),(IG+.25,0),(2.4,0))))
C.track('core',lambda t,u: (.46+.38*fl(N(t)*1.))*(1. if u is None else ss(u,IG,IG+.04))+(0 if u is None else C.key(u,(0,.10),(IG-.06,.2),(IG+.03,.45),(IG+.12,.05),(IG+.2,.3),(IG+.6,.05),(1.5,0),(2.4,0),sm=.3)))
spot('heart',88,(1.,.90,.62),'core',-1.05,(.20,.5)); spot('halo',400,(.75,.42,.16),'glow',-1.1,(.45,.6))
# ---- sparks, embers, smoke
C.track('on',lambda t,u: np.ones(len(t)) if u is None else ss(u,IG,IG+.05)); C.track('strike',lambda t,u: 0*N(t) if u is None else C.key(u,(0,0),(IG-.02,0),(IG+.02,1),(IG+.14,.7),(IG+.24,0),(2.4,0),sm=.3))
for n,trk,mx,rt,vx,vy,sz,lf in(('spit','on',170,85.,(-3.6,2.0),(-1.9,3.2),(.05,.15),(.25,.75)),('strike_','strike',160,420.,(-5.5,5.),(-3.5,5.5),(.06,.19),(.3,1.1))): C.particles(n,tex='glow',at=(TIP[0]-6,TIP[1]),z=-1.15,after='halo',track=trk,max=mx,rate=rt,life=lf,size=sz,vx=vx,vy=vy,shape='ball',radius=.08,fade=(.02,.5),color=(1.,.72,.28),alpha=1.,gravity=.5,noise=.5)
C.particles('flash_',tex='spark',at=TIP,z=-1.12,after='halo',track='on',max=16,rate=16.,life=(.06,.16),size=(.5,1.5),vx=(0,0),vy=(0,0),shape='ball',radius=.10,fade=(.2,.6),color=(1.,.86,.5),alpha=.85,spin=60.)
C.particles('embers',tex='glow',at=(480,900),z=-1.6,after='halo',track='on',max=40,rate=7.,life=(3,5.5),size=(.07,.22),vx=(-.25,.35),vy=(.15,.75),box=(13,12,2),fade=(.15,.5),color=(1.,.36,.12),alpha=.95,noise=.6)
C.particles('smoke',tex='smoke',mode='blend',at=(235,215),z=-.8,after='rays0',track='on',max=30,rate=5.5,life=(3,5),size=(.7,1.4),vx=(-.75,-.1),vy=(.7,1.4),shape='ball',radius=.2,fade=(.2,.7),color=(.62,.58,.50),alpha=.32,tx=2,ty=2,spin=22.,grow=(.5,2.6),noise=.25)
C.particles('low',tex='fog',mode='blend',at=(800,1290),z=-2.1,after='halo',max=22,rate=2.8,life=(5,8),size=(3,5.5),vx=(-.3,.1),vy=(.05,.4),box=(6,2.5,.5),fade=(.35,.6),color=(.48,.42,.34),alpha=.22,tx=2,ty=2,spin=8.)
C.particles('dust',tex='glow',at=(430,650),z=-1.8,after='halo',track='on',max=40,rate=5.,life=(5,8),size=(.03,.07),vx=(-.15,.15),vy=(-.08,.2),box=(12,14,3),fade=(.3,.6),color=(1.,.80,.45),alpha=.55,noise=.3)
card=C
