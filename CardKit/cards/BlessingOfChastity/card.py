"""Blessing of Chastity (4093). Loop only: the medallion hangs from the hand and swings slowly across the low sun."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(4093,8.,0); K=1.5; art,bg0=rd('art'),rd('bg_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); V=np.array([567.,250.]); CM=np.array([493.,705.]); DR=.74
MED=[[(440,566),(470,557),(500,560),(535,580),(565,610),(590,650),(605,700),(610,750),(602,800),(582,830),(552,848),(520,851),(490,846),(460,836),(430,811),(405,780),(390,740),(380,700),(378,650),(390,610),(410,585)],[(403,484),(430,525),(440,550),(455,562),(425,574),(414,566),(412,530)],[(319,572),(350,583),(370,600),(400,610),(392,642),(370,642),(355,615)],[(318,738),(345,720),(380,715),(396,725),(404,753),(375,753),(345,743)],[(416,892),(416,860),(430,825),(440,805),(478,835),(445,857)],[(468,855),(478,832),(488,856)],[(508,845),(554,840),(549,880),(546,939),(524,905)],[(580,815),(600,798),(615,830),(620,850),(636,876),(610,857),(594,835)],[(605,703),(625,710),(640,730),(661,744),(635,749),(608,745)],[(570,608),(600,605),(616,599),(613,625),(596,640),(588,650)],[(487,561),(498,540),(501,512),(515,505),(534,512),(534,545),(526,556),(535,580),(500,565)]]
HAND=[(505,238),(512,215),(525,200),(545,188),(570,187),(590,180),(630,165),(700,138),(730,130),(790,122),(860,120),(900,125),(935,142),(1010,150),(1010,470),(985,440),(965,385),(945,345),(905,330),(890,320),(850,335),(800,350),(765,352),(740,355),(720,375),(690,405),(650,430),(620,445),(600,445),(592,430),(600,410),(640,385),(670,365),(690,345),(705,325),(695,318),(680,318),(660,340),(620,360),(580,375),(545,386),(525,385),(510,372),(512,362),(492,350),(490,335),(500,318),(530,290),(555,268),(570,252),(545,260),(520,258),(508,248)]
CH=[((558,252),(511,512)),((574,252),(533,512))]; hand_a,Fh=matte(art,[HAND],6); ma,Fm=matte(art,np.clip(sum(P_(p) for p in MED),0,1),5)
cm=np.zeros(sh,np.float32)
for a_,b_ in CH: cv2.line(cm,tuple(int(v*K*8) for v in a_),tuple(int(v*K*8) for v in b_),1.,int(8*K),cv2.LINE_AA,3)
cd=cv2.dilate(cm,np.ones((9,9))); sm=np.uint8(np.clip(Fh,0,1)*255); b=np.s_[int(235*K):int(400*K),int(480*K):int(620*K)]; Fh[b]=cv2.inpaint(sm[b],np.uint8(cd[b]>.2)*255,5,cv2.INPAINT_TELEA).astype(np.float32)/255
dark=np.clip((G(art,9).max(2)-art.max(2)+.05)/.07,0,1); core=np.zeros(sh,np.float32); [cv2.line(core,tuple(int(v*K*8) for v in a_),tuple(int(v*K*8) for v in b_),1.,int(4.2*K),cv2.LINE_AA,3) for a_,b_ in CH]; ca=np.maximum(core*np.clip(dark+.72,0,1),cm*np.clip(dark*1.3,0,1)); ca=np.clip(G(ca,.7)*1.25,0,1)
# ---- background: pigeon and far birds live in it
mask=np.maximum.reduce([hand_a,P_(HAND),ma,np.clip(sum(P_(p) for p in MED),0,1),cd]); bg=plate(art,bg0,mask,16,7); GL=relief(6.,[(100,300,-3.),(100,900,-3.2),(330,300,-2.4),(230,1100,-2.6),(60,1350,-6.2),(400,1390,-5.8),(850,800,-2.6),(960,500,-3.2),(800,1350,-5.6),(600,60,-1.),(550,700,2.6),(550,1050,1.6),(665,1250,-1.4)],s=.05,lo=-6.6,hi=3.)
peck=lambda t: C.per([(0,0),(1.1,0),(1.35,1),(1.6,.1),(2.9,0),(3.1,-1),(4.4,-1),(4.65,.2),(5.6,0),(5.85,1),(6.1,0),(7.,0)],t,1.)
def back(t,u,P):
    x,y=P.T; o=turn(P,(668,1215),9*peck(t),near(P,(672,1172),(62,52),.6))+shift(3*peck(t),4*np.abs(peck(t)),near(P,(672,1172),(62,52),.6))+swell(P,(665,1285),.018*C.osc(t,3),near(P,(665,1285),(70,80),.6)); s=near(P,(560,640),(150,260),.8); return o+shift(7*C.osc(t,1,.2),4*C.osc(t,1,.45),s)
C.layer('bg',rgba(bg,np.ones(sh)),GL,k=K,net=40,mesh=40,atlas='rear',move=back)
def spot(n,c,rad,tint,trk,z,g,a=(.8,.35),pose=lambda t,u: dict()):
    q=np.zeros((300,300,4),np.float32); yy,xx=np.mgrid[0:300,0:300]; d=np.hypot(xx-149.5,yy-149.5)/150; q[...,:3]=1; q[...,3]=(a[0]*np.exp(-(d/g[0])**2)+a[1]*np.exp(-(d/g[1])**2))*np.clip((1-d)*3,0,1); C.layer(n,q,z,at=(c[0]-rad,c[1]-rad),k=150/rad,mode='add',track=trk,tint=tint,mesh=rad/2,pivot=c,pose=pose)
# ---- pendulum: angle around the finger; the chain pays out in the intro
ang=lambda t,u: 5.6*C.osc(t,3,.02)+.8*C.osc(t,2,.3)
def pay(u): return 0.
grip=lambda t,u: (2.6*C.osc(t,1,.1)+.8*C.osc(t,3,.27))
def swing(t,u,Q):
    s=1-np.atleast_1d(np.asarray(pay(u)))[:,None]; q=V+(Q-V)[None]*np.stack([np.broadcast_to(s,(s.shape[0],len(Q))),np.broadcast_to(s,(s.shape[0],len(Q)))],-1); q=np.broadcast_to(q,(len(t),len(Q),2)); o=q-Q[None]; o=o+turn(Q,V,ang(t,u),at=q); o=o.copy(); o[...,1]+=np.asarray(grip(t,u)*np.ones(len(t)))[:,None]; return o
BAIL=np.array([[522.,508.]])
def medal(t,u):      # hangs from the end of the chain, tips a little further than the chain and twists on it
    b=swing(t,u,BAIL)[:,0]; a=ang(t,u)+1.6*C.osc(t,3,-.06); r=np.radians(a*np.ones(len(t))); d=CM-BAIL[0]; dx=b[:,0]+d[0]*(np.cos(r)-1)-d[1]*np.sin(r); dy=b[:,1]+d[0]*np.sin(r)+d[1]*(np.cos(r)-1); return dict(dx=dx,dy=dy,rz=-a,ry=13*C.osc(t,1,.15)+5*C.osc(t,2,.4))
C.track('sun',lambda t,u: .16+.05*C.osc(t,1,.3)+.09*np.clip(-(ang(t,u))/6.,-1,1)*1.); spot('sun_',(395,775),330,(1.,.72,.42),'sun',7.4,(.22,.55))
# ---- hand; chain in front of the fingers but under the forefinger; medallion
def hnd(t,u,P):
    g=np.asarray(grip(t,u)*np.ones(len(t))); w=ss((1000-P[:,0])/330); o=shift(0*g,g,.25+.75*w); f=C.osc(t,1,.35)*2.2+C.osc(t,2,.1); e=0.
    return o+turn(P,(700,330),1.3*f-1.6*np.asarray(e),near(P,(610,425),(120,75),.7))+turn(P,(640,300),.9*f+1.2*np.asarray(e),near(P,(530,350),(115,65),.7))+turn(P,(650,215),.5*f+.3*np.asarray(e),near(P,(530,225),(110,48),.7))
HZ=relief(-1.6,[(530,220,-1.2),(530,340,-.6),(620,425,-.9),(800,230,-.7),(960,280,-.2)],lo=-1.4,hi=.2); C.layer('hand',rgba(Fh,hand_a),HZ,k=K,net=44,mesh=22,move=hnd)
C.layer('chain',rgba(np.where((cm>.3)[...,None],art,spread(art,cm>.6,(1.5,3))),ca),-3.0,k=K,net=34,mesh=17,move=swing)
FF=[(505,238),(512,215),(525,200),(545,188),(570,187),(620,180),(640,215),(620,240),(590,250),(570,252),(545,260),(520,258),(508,248)]; C.layer('finger',rgba(Fh,hand_a*P_(FF,1.5)*(Y<253)),lambda p: HZ(p)-1.0,k=K,like='hand',mesh=20)
C.layer('medal',rgba(Fm,ma),-3.3,k=K,mesh=60,pivot=CM,pose=medal)
gem=np.clip(1-(((X-497)*np.cos(.33)+(Y-700)*np.sin(.33))/70)**2-((-(X-497)*np.sin(.33)+(Y-700)*np.cos(.33))/100)**2,0,1)
for i,cx in enumerate((-.7,-.1,.5)):
    b=np.exp(-((((X-497)+(Y-700)*.45)/80-cx)/.30)**2)*np.clip(gem*3,0,1); C.track(f'gl{i}',lambda t,u,i=i: .30*np.exp(-((C.osc(t,1,.15)-(-.7+.7*i))/.45)**2)); C.layer(f'glint{i}',np.dstack([np.ones(sh)*.85,np.ones(sh)*.86,np.ones(sh)*1.,b*.8]).astype(np.float32),-3.32,k=K,mode='add',track=f'gl{i}',mesh=60,pivot=CM,pose=medal,res=.5)
warm=np.clip((art[...,2]-art[...,0]-.22)/.2,0,1)*ma; C.track('edge',lambda t,u: .30+.20*C.osc(t,3,.27)); C.layer('edges',rgba(np.clip(art*np.array([.6,.9,1.1]),0,1),warm),-3.33,k=K,mode='add',track='edge',mesh=60,pivot=CM,pose=medal)
# ---- candle wick, smoke, dust, far birds
C.track('wick',lambda t,u: .55+.20*C.osc(t,3,.1)+.16*C.osc(t,7,.3)); spot('ember',(181,897),26,(1.,.45,.16),'wick',2.4,(.22,.6))
C.particles('smoke',tex='smoke',mode='blend',at=(180,888),z=2.2,after='sun_',max=26,rate=5.,life=(2.6,4.2),size=(.16,.32),vx=(-.12,.10),vy=(.55,.95),box=(.05,.05,.05),fade=(.2,.7),color=(.66,.62,.62),alpha=.30,tx=2,ty=2,spin=18.,grow=(.4,2.6),noise=.22)
C.particles('dust',tex='glow',at=(480,760),z=-1.,after='edges',max=70,rate=10.,life=(5,8),size=(.03,.10),vx=(-.18,.18),vy=(-.12,.18),box=(9,13,5),fade=(.3,.6),color=(1.,.78,.50),alpha=.75,noise=.3)
C.particles('haze',tex='fog',at=(480,1010),z=6.,after='sun_',max=14,rate=1.8,life=(6,8),size=(4,7),vx=(.05,.30),vy=(-.03,.06),box=(7,3,.5),fade=(.35,.6),color=(.55,.38,.30),alpha=.14,tx=2,ty=2,spin=5.)
card=C
