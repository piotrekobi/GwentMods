"""Thing from the Box (4019). A face presses against the mirror from the inside, the glass cracks and bursts, and the thing thrusts itself out; then it hangs there snarling among floating shards and lightning."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(4019,8.,2.4); K=1.5; art,bg,ns,em=rd('art'),rd('bg_1'),rd('noshards_1'),rd('empty_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); BU=.86
MIR=[(45,300),(55,230),(90,175),(130,145),(180,130),(240,140),(310,165),(380,215),(450,280),(520,350),(590,430),(650,510),(700,590),(750,690),(790,780),(815,870),(828,960),(828,1050),(815,1130),(790,1190),(750,1230),(700,1245),(640,1235),(560,1200),(480,1150),(400,1090),(330,1020),(260,930),(200,840),(150,750),(110,650),(80,560),(58,460),(47,380)]
GLASS=[(252,430),(270,380),(300,352),(335,345),(380,365),(440,420),(500,490),(560,570),(610,650),(650,730),(680,820),(697,900),(690,960),(660,990),(620,990),(560,960),(500,910),(440,840),(380,760),(330,680),(285,590),(258,500)]
FACE=[(300,420),(345,362),(400,338),(460,336),(530,350),(580,378),(612,420),(626,460),(660,478),(690,515),(706,550),(735,580),(733,620),(750,650),(765,690),(776,740),(792,782),(828,836),(834,880),(806,908),(745,925),(690,940),(600,932),(540,905),(470,855),(420,800),(380,740),(340,670),(310,600),(292,500)]
SH={'a':[(400,150),(455,112),(510,95),(560,110),(562,122),(520,142),(440,158)],'b':[(565,202),(605,155),(650,145),(805,140),(795,155),(700,178)],'c':[(648,208),(680,185),(740,175),(800,200),(865,290),(850,292),(760,260)],'d':[(578,278),(615,283),(660,338),(650,342),(600,305)],'e':[(142,228),(190,190),(280,168),(302,164),(320,120),(335,65),(341,85),(328,158),(355,155),(330,175),(210,215)],
'f':[(345,290),(388,280),(350,360),(318,432),(295,395),(310,330)],'g':[(75,570),(120,532),(250,524),(215,592),(120,605)],'h':[(335,468),(343,490),(335,530),(315,545),(318,510)],'i':[(285,650),(305,632),(335,622),(312,645)],'j':[(430,790),(475,748),(487,800),(465,915),(432,850)],'k':[(232,1040),(270,960),(310,870),(345,855),(345,890),(300,980)],'l':[(540,985),(600,935),(650,908),(645,930),(575,985),(545,1000)],
'm':[(865,470),(880,490),(900,560),(895,578),(875,530)],'n':[(933,572),(947,620),(945,690),(905,775),(910,700),(920,620)],'o':[(905,882),(928,940),(915,985),(885,1020),(890,960)],'p':[(752,1285),(800,1250),(872,1225),(855,1250),(780,1293)],'q':[(515,1295),(540,1285),(592,1275),(570,1292),(525,1303)],'r':[(635,415),(700,365),(742,355),(735,375),(665,420),(650,440)],'s':[(680,470),(730,445),(770,425),(755,450),(700,472)]}
r=np.random.default_rng(5)
# ---- timing
def burst(u,*k): return C.key(u,*k)
def growl(t,u): return C.per([(0,0),(1.3,0),(1.7,1),(2.6,.8),(3.0,0),(4.8,0),(5.1,.9),(5.6,.3),(5.9,1),(6.5,0)],t,2)+C.key(u,(0,0),(.4,.3),(BU,.2),(BU+.12,2.2),(1.5,1.7),(1.9,.3),(2.2,0),(2.4,0),sm=1)
shk=lambda t,u: growl(t,u)*(np.sin(2*np.pi*11*N(t))+.6*np.sin(2*np.pi*17*N(t)+1))
def out(u): return C.key(u,(0,-.50),(.30,-.36),(.50,-.40),(BU-.06,-.30),(BU+.09,.17),(BU+.22,.10),(1.6,-.03),(2.0,0),(2.4,0),sm=.6)      # size of the face: pushes from inside the glass, overshoots, settles
def face(t,u,P):
    x,y=P.T; o=swell(P,(440,650),out(u)+.012*C.osc(t,2)); o+=shift(26*out(u)*4,-10*out(u)*4,np.ones(len(P)))
    o+=turn(P,(420,700),1.5*C.osc(t,1,.1)+1.*C.osc(t,2,.4)-2.2*growl(t,u),ss((x-330)/300)); o+=shift(1.3*shk(t,u),1.1*shk(t,u),np.ones(len(P)))
    jaw=near(P,(735,845),(210,150),.8)*ss((y-735)/60); g=growl(t,u)+.25*C.osc(t,2,.3); o+=shift(5*g,17*g,jaw)+shift(3*g,-6*g,near(P,(700,690),(130,60)))+shift(-3*g,4*g,near(P,(575,520),(110,45))); return o
frame_=lambda t,u,P: turn(P,(450,700),.5*C.osc(t,1,.2)+.35*(shk(t,u)*(0 if u is None else (u>BU)*1.) if u is not None else 0*N(t)))+shift(0*N(t),2.5*C.osc(t,1,.3),np.ones(len(P)))
# ---- background and the unbroken mirror
C.track('on',lambda t,u: np.ones(len(t)) if u is None else ss(u,BU-.02,BU+.03)); C.track('glass',lambda t,u: np.zeros(len(t)) if u is None else 1-ss(u,BU-.02,BU+.03))
C.track('flash',lambda t,u: (0*N(t) if u is None else C.key(u,(0,0),(BU-.05,.05),(BU,1.15),(BU+.08,.45),(BU+.35,.12),(1.7,0),(2.4,0),sm=.4)))
mm=G(P_(MIR),2.); bgp=plate(art,bg,np.maximum(P_(MIR),0),200,20)*0+bg; C.layer('bg',rgba(bgp,np.ones(sh)),relief(4.),k=K,net=170,mesh=70,atlas='rear',move=lambda t,u,P: np.stack([10*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,1]/900)),8*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,0]/800+.3))],-1)*(np.minimum(np.minimum(P[:,0]+60,1050-P[:,0])/200,np.minimum(P[:,1]+60,1480-P[:,1])/200).clip(0,1))[None,:,None])
MZ=lambda p: 1.0-.0016*(p[:,0]-440)+.0006*(p[:,1]-700)       # the mirror stands at an angle: its right side is nearer
ma,Mf=matte(em,[MIR],9); C.layer('mirror',rgba(Mf,ma),MZ,k=K,net=180,mesh=60,atlas='rear',move=frame_)
fm=P_(FACE); hollow=G(np.float32(cv2.erode(fm,np.ones((121,121)))>.5),14)[...,None]; glow=spread(ns,(fm<.02)&(ns.max(2)>.5)&(mm>.9)&(X<560),(12,24,48,96)); crust=ns*(1-hollow)+glow*hollow*np.array([.75,.6,.35]); cm,_=matte(ns,[MIR],9)
C.layer('crust',rgba(crust,cm),lambda p:MZ(p)-.02,k=K,net=180,mesh=50,atlas='fx',mode='blend',track='on',move=frame_)
# ---- the face
fa,Ff=matte(ns,[FACE],6); edge=G(np.float32(P_([(p[0]+(26 if p[0]<560 else -40),p[1]) for p in FACE])),16); right=ss((X-560)/70)*ss((Y-430)/40); fa=fa*np.clip(np.maximum(right,ss(edge,.15,.75)),0,1); FZ=relief(.3,[(520,585,-.7),(730,600,-1.5),(780,860,-1.2),(700,760,-.9),(400,450,-.2),(330,600,.4),(560,900,-.2),(620,420,-.5)],lo=-1.7,hi=.5)
C.track('ghost',lambda t,u: 0*N(t) if u is None else C.key(u,(0,.30),(.25,.5),(.45,.35),(.7,.75),(BU,1.),(BU+.04,0),(2.4,0),sm=.5))
gout=lambda u: C.key(u,(0,-.56),(.30,-.47),(.50,-.50),(BU-.06,-.44),(BU,-.40),(BU+.05,-.40),(BU+.3,0),(2.4,0),sm=.6)
gh=G(np.float32(cv2.erode(fm,np.ones((31,31)))>.5),12); C.layer('ghost',rgba(np.clip(Ff*1.1-.18,0,1)*np.array([1.,.8,.5]),gh),FZ,k=K,mode='add',track='ghost',net=60,mesh=34,move=lambda t,u,P: swell(P,(440,650),gout(u))+shift(1.3*shk(t,u)-14,1.1*shk(t,u),np.ones(len(P))),res=.6)
C.layer('face',rgba(Ff,fa),FZ,k=K,mode='blend',track='on',atlas='fx',net=46,mesh=20,move=face)
# ---- cracks in the glass
cr=np.zeros(sh,np.float32); c0=np.array([505.,640.]); an=(np.arange(15)+r.uniform(-.32,.32,15))/15*2*np.pi; pts=[]
for a in an:
    q=[c0]; L=0
    while L<620: L+=r.uniform(35,75); a+=r.normal(0,.12); q.append(c0+np.array([np.cos(a),np.sin(a)])*L)
    pts.append(np.array(q)); cv2.polylines(cr,[np.int32(np.array(q)*K*8)],False,1.,2,cv2.LINE_AA,3)
for i in range(len(pts)):
    for k in range(1,9):
        if r.random()<.34 and ((an[(i+1)%len(an)]-an[i])%(2*np.pi))<.75: a,b=pts[i],pts[(i+1)%len(pts)]; cv2.line(cr,tuple(int(v) for v in a[min(k,len(a)-1)]*K),tuple(int(v) for v in b[min(k,len(b)-1)]*K),1.,1,cv2.LINE_AA)
cr=np.clip(cr+G(cr,5)*1.6,0,1)*G(P_(GLASS),1.5); D=np.hypot(X-505,Y-640)
for n,(d0,t0) in enumerate([(130,.34),(260,.55),(620,.74)]):
    C.track(f'cr{n}',lambda t,u,t0=t0: 0*N(t) if u is None else ss(u,t0,t0+.05)*(1-ss(u,BU-.01,BU+.04))*(.8+.2*np.sin(u*70))); lo=[0,130,260][n]
    C.layer(f'crack{n}',np.dstack([np.ones(sh),np.ones(sh)*.95,np.ones(sh)*.75,cr*(D<d0)*(D>=lo)]).astype(np.float32),lambda p:MZ(p)-.05,k=K,mode='add',track=f'cr{n}',mesh=80,res=.8,move=frame_,net=300)
# ---- eyes, light, lightning
def eyepos(t,u,P): return face(t,u,P) if u is None else np.where((u<BU)[:,None,None],swell(P,(440,650),gout(u))+shift(1.3*shk(t,u)-14,1.1*shk(t,u),np.ones(len(P))),face(t,u,P))
def spot(n,x,y,rad,tint,trk,z,follow=True,g=(.2,.5)):
    q=np.zeros((300,300,4),np.float32); yy,xx=np.mgrid[0:300,0:300]; d=np.hypot(xx-150,yy-150)/150; q[...,:3]=1; q[...,3]=(.7*np.exp(-(d/g[0])**2)+.35*np.exp(-(d/g[1])**2))*np.clip((1-d)*3,0,1); at=np.array([[float(x),float(y)]])
    C.layer(n,q,z,at=(x-rad,y-rad),k=150/rad,mode='add',track=trk,tint=tint,mesh=rad,pivot=(x,y),pose=(lambda t,u: (lambda o: dict(dx=o[:,0],dy=o[:,1]))(eyepos(t,u,at)[:,0])) if follow else (lambda t,u: dict()))
C.track('eyes',lambda t,u: (1. if u is None else .45+.55*ss(u,BU-.02,BU+.02))*(.55+.16*C.osc(t,3)+.10*C.osc(t,7,.2)+.45*growl(t,u))); spot('eyel',516,586,120,(.45,.85,1.),'eyes',-.9); spot('eyer',668,524,75,(.45,.85,1.),'eyes',-1.2); spot('flash',480,640,560,(.75,.95,1.),'flash',-1.6,False,(.35,.6))
SM=np.maximum.reduce([cv2.dilate(P_(p),np.ones((13,13))) for p in SH.values()]); bolt=np.clip(art-ns-.03,0,1)*(1-G(np.float32(SM>.1),3))[...,None]*(1-.85*G(np.float32(fm>.5),12))[...,None]; bolt=np.clip(bolt*1.5,0,1)
REG={'b0':[(-20,-20),(470,-20),(470,330),(-20,470)],'b1':[(-20,470),(330,520),(400,1000),(300,1130),(-20,1130)],'b2':[(470,-20),(1010,-20),(1010,430),(620,430),(470,330)],'b3':[(700,430),(1010,430),(1010,1130),(780,1130)],'b4':[(300,1130),(700,1000),(1010,1130),(1010,1440),(200,1440)]}
for i,(n,p) in enumerate(REG.items()):
    q=np.random.default_rng(30+i); hits=np.sort(q.uniform(.15,7.4,7)); hits=hits[np.r_[True,np.diff(hits)>.4]]; keys=[(0,.35)]
    for h_ in hits: keys+=[(h_-.05,.25),(h_,1.5),(h_+.07,.5),(h_+.12,1.15),(h_+.38,.3)]
    keys=sorted({round(a,3):b for a,b in keys if a<7.9}.items()); C.track(n,lambda t,u,keys=keys,i=i: C.per(keys,t,.3)*(1 if u is None else ss(u,BU,BU+.05))+C.key(u,(0,0),(BU-.03,0),(BU+.04+i*.03,1.8),(1.3,.5),(1.45+i*.05,1.3),(1.8,0),(2.4,0),sm=.3))
    C.layer(n,rgba(bolt,G(P_(p),14)),-.4 if i in(2,3,4) else .8,k=K,mode='add',track=n,net=120,mesh=60,res=.8,move=lambda t,u,P,i=i: np.stack([3.5*np.sin(2*np.pi*(5*N(t)[:,None]/C.T*2+P[:,1]*.02+i)),3.5*np.sin(2*np.pi*(6*N(t)[:,None]/C.T*2+P[:,0]*.02+i*2))],-1))
# ---- shards: they start as pieces of the glass and end where they are painted
for i,(n,p) in enumerate(SH.items()):
    c=np.mean(p,0); a_,f_=matte(art,[p],4 if n not in 'ack' else 7,scale=1.); g=np.array([470,650])+(c-[470,650])*np.array([.33,.45])*r.uniform(.6,1.); w=r.uniform(-1,1,6); d0=g-c; near_z=-1.2-1.9*(n in 'ackeg')-.5*r.random()
    def pose(t,u,w=w,d0=d0,i=i):
        q=C.key(u,(0,1),(BU-.02,1),(BU+.10,.42),(BU+.28,.10),(1.6,.015),(2.1,0),(2.4,0),sm=.5); e=C.key(u,(0,1),(BU-.02,1),(BU+.35,.35),(1.7,.05),(2.3,0),(2.4,0),sm=.5); s=1. if u is None else ss(u,BU-.02,BU+.02)*.999+.001; ph=i*.37
        return dict(dx=d0[0]*q+(5+5*abs(w[0]))*C.osc(t,1,ph),dy=d0[1]*q+(6+6*abs(w[1]))*C.osc(t,1,ph+.27)+3*C.osc(t,2,ph),dz=1.6*q,rx=(9+8*abs(w[2]))*C.osc(t,1+(i%3==0),ph+.1)+420*w[3]*e,ry=(10+9*abs(w[4]))*C.osc(t,1+(i%4==0),ph+.6)+420*w[5]*e,rz=(4+4*abs(w[0]))*C.osc(t,1,ph+.4)+260*w[1]*e,sx=s,sy=s)
    C.layer('sh_'+n,rgba(f_,a_),near_z,k=K,mesh=60,pivot=c,pose=pose,res=1.)
BIG=[(-20,1188),(60,1172),(140,1148),(240,1125),(345,1100),(330,1135),(300,1165),(292,1250),(255,1440),(-20,1440)]
C.layer('big',rgba(art,P_(BIG,6)),-3.2,k=K,mesh=100,pivot=(100,1300),pose=lambda t,u: dict(dx=-420*C.key(u,(0,1),(BU,1),(BU+.2,.25),(1.5,0),(2.4,0)) if u is not None else 0*N(t),dy=6*C.osc(t,1,.3),rz=1.5*C.osc(t,1,.1)))
# ---- glass dust, sparks, smoke
C.track('spray',lambda t,u: 0*N(t) if u is None else C.key(u,(0,0),(BU-.03,0),(BU,1),(BU+.09,.8),(BU+.16,0),(2.4,0),sm=.3))
C.particles('chips',tex='chip',mode='blend',at=(480,650),z=-.6,after='flash',track='spray',max=130,rate=620.,life=(.8,2.2),size=(.12,.55),vx=(-7,9),vy=(-8,8.5),vz=(-5,1),shape='ball',radius=1.8,fade=(.02,.6),color=(.16,.20,.27),alpha=1.,tx=4,ty=4,tumble=True,gravity=.35)
C.particles('glint',tex='spark',at=(480,650),z=-1.,after='flash',track='spray',max=60,rate=260.,life=(.5,1.5),size=(.2,.7),vx=(-6,8),vy=(-6,7),shape='ball',radius=1.8,fade=(.02,.3),color=(.6,.9,1.),alpha=1.,spin=200.)
C.particles('dust',tex='chip',mode='blend',at=(520,700),z=-1.5,after='b4',max=46,rate=6.5,life=(4,7),size=(.03,.11),vx=(-.25,.35),vy=(-.2,.3),box=(13,16,3),fade=(.2,.7),color=(.50,.62,.72),alpha=.9,tx=4,ty=4,tumble=True)
C.particles('smoke',tex='fog',at=(500,760),z=3.,after='bg',max=26,rate=3.2,life=(6,8),size=(5,9),vx=(-.3,.5),vy=(-.1,.35),box=(15,18,1),fade=(.35,.6),color=(.30,.30,.38),alpha=.24,tx=2,ty=2,bright=1.,spin=8.)
C.track('sp',lambda t,u: np.ones(len(t)) if u is None else ss(u,BU,BU+.1)); C.particles('sparks',tex='glow',at=(430,720),z=.1,after='crust',track='sp',max=60,rate=11.,life=(.5,1.4),size=(.04,.15),vx=(-.9,1.1),vy=(-.7,1.2),box=(4.6,7.5,.3),angle=28.,fade=(.05,.4),color=(.45,.85,1.),alpha=1.,noise=.8)
C.shake=(C.track('shx',lambda t,u: 0*N(t) if u is None else C.key(u,(0,0),(BU-.02,0),(BU+.03,.058),(BU+.09,-.047),(BU+.16,.029),(BU+.26,-.014),(BU+.4,0),(2.4,0),sm=.2)),C.track('shy',lambda t,u: 0*N(t) if u is None else C.key(u,(0,0),(BU-.02,0),(BU+.04,-.047),(BU+.11,.036),(BU+.19,-.018),(BU+.32,0),(2.4,0),sm=.2)))
card=C
