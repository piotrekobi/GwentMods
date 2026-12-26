"""Operative (2056). A hooded man hauls himself up from behind the roof edge; then he hangs there and scans the town while snow falls and birds pass."""
import sys,os; sys.path.insert(0,'../..'); from kit import *; import parts as Q
C=Card(2056,8.,2.4); K=1.5; art=rd('art'); Z=np.load('layers/m.npz'); a,F,h,Fh,r=[Z[k].astype(np.float32) for k in('a','F','h','Fh','r')]; sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh)
bg=plate(art,rd('bg'),np.maximum(a,h)); birds=np.maximum.reduce([P_([(195,140),(305,140),(305,262),(195,262)],6),P_([(392,148),(458,148),(458,246),(392,246)],6),P_([(230,322),(290,322),(290,376),(230,376)],6),P_([(330,20),(540,20),(540,160),(500,150),(455,95),(330,110)],6)*0]); bg=bg*(1-birds[...,None])+rd('bg')*birds[...,None]
# ---- the climb. D = how far the body still is below its painted place (painting px)
S,E,W_=np.array([470.,455.]),np.array([438.,603.]),np.array([590.,692.]); L1,L2=np.linalg.norm(E-S),np.linalg.norm(W_-E)
def D(u): k=C.key(u,(0,1),(.62,.985),(.85,1.02),(1.55,.12),(1.85,-.045),(2.12,.012),(2.4,0),sm=1.6); return np.stack([62*k,238*k],-1) if u is not None else np.zeros(2)
def late(u,d):                                   # what hangs on the body follows a little later
    if u is None: return np.zeros(2)
    x=D(u); return np.stack([np.interp(u-d,u,x[:,i])*(1-ss(u,2.1,2.4)*0) for i in(0,1)],-1)*(1-ss(u,2.15,2.4))[:,None]+x*ss(u,2.15,2.4)[:,None]
b=lambda t: C.osc(t,2,.1)                        # breathing: two calm breaths per loop
def scan(t,u): x=C.per([(0,0),(1.2,0),(2.0,1.),(3.6,1.05),(4.5,-.75),(6.4,-.8),(7.3,0)],t,3); return x+C.key(u,(0,-.5),(.45,-.6),(.8,.9),(1.1,.8),(1.7,-.2),(2.1,0),(2.4,0),sm=2)
def wind(t,P,k=.012): T=np.asarray(t)[:,None]; return .6*np.sin(2*np.pi*(6*T/C.T-P[:,0]*k-P[:,1]*k*.6))+.4*np.sin(2*np.pi*(10*T/C.T-P[:,0]*k*1.7+.3))
def torso(t,u,P):
    d=np.broadcast_to(D(u),(len(t),2))[:,None]*1.; o=np.zeros((len(t),len(P),2)); x,y=P.T
    leg=ss(-(x-430)/90)*ss((y-560)/60); L=np.broadcast_to(late(u,.10),(len(t),2))[:,None]; o+=d*(1-leg)[None,:,None]+L*leg[None,:,None]
    arm=ss((x-800)/170)*ss((520-y)/40); o*=(1-arm)[None,:,None]; o+=shift(18*C.key(u,(0,1),(.92,1),(1.16,0),(2.4,0)),84*C.key(u,(0,1),(.92,1),(1.16,0),(2.4,0)),arm)                         # the far hand holds the ridge
    br=near(P,(610,440),(260,300)); o+=shift(-1.2*b(t),-4.*b(t),br)
    hd=ss((452-y)/95)*ss((760-x)/60)*ss((x-545)/45); s=scan(t,u); o+=turn(P,(640,425),2.6*s,hd)+shift(5.5*s,1.2*np.abs(s),hd*ss((400-y)/80))
    w=wind(t,P); o+=np.stack([w*3.2,w*1.2],-1)*(near(P,(745,560),(45,110))+.55*near(P,(480,455),(95,60))+.35*near(P,(700,240),(40,90))+.5*near(P,(800,330),(60,60)))[None,:,None]
    o[:,:,0]+=col(C.osc(t,3,.2))*4*near(P,(520,670),(30,30)); return o
def ik(s,w,side=-1):
    v=w-s; d=np.linalg.norm(v,axis=1); d=np.clip(d,abs(L1-L2)+2,L1+L2-1e-3); c=(L1**2+d**2-L2**2)/(2*L1*d); u=v/np.linalg.norm(v,axis=1)[:,None]; n=np.stack([-u[:,1],u[:,0]],1); return s+u*(L1*c)[:,None]+n*(L1*np.sqrt(np.clip(1-c**2,0,1)))[:,None]
def frame(p,q): v=q-p; a=np.arctan2(v[...,1],v[...,0]); return a
def arm(t,u,P):
    s=S+torso(t,u,S[None])[:,0]; w=np.broadcast_to(W_,s.shape); k0=ik(np.array([S]),np.array([W_])); e=ik(s,w); e=e+(E-k0); a1=frame(s,e)-frame(S,E); a2=frame(e,w)-frame(E,W_)
    def rot(p0,p1,g): d=P-p0; c,s_=np.cos(g)[:,None],np.sin(g)[:,None]; return np.stack([p1[:,:1]+d[:,0]*c-d[:,1]*s_,p1[:,1:]+d[:,0]*s_+d[:,1]*c],-1)
    n=(E-S)/L1+(W_-E)/L2; n/=np.linalg.norm(n); k=ss(((P-E)@n)/70,-.5,.5)[None,:,None]; o=rot(S,s,a1)*(1-k)+rot(W_,w.copy(),a2)*k-P
    y=np.asarray(t); o[...,0]+=col(C.osc(y,3))*5*near(P,(447,605),(16,40),.7)+col(C.osc(y,3,.3))*5*near(P,(515,665),(28,40),.7); return o
# ---- painted layers
ARM=[(425,425),(505,470),(516,500),(512,545),(530,580),(560,615),(592,650),(640,660),(665,690),(600,745),(575,742),(560,712),(535,690),(505,668),(480,680),(462,650),(440,640),(405,600),(405,520)]
CAPE=[(425,434),(470,462),(500,488),(530,501),(552,509),(580,480),(600,430),(560,300),(400,300)]
m=P_(ARM,1.2); A=a*m*(1-np.clip(cv2.dilate(h,np.ones((5,5)))*1.2,0,1)); hole=P_(ARM,3); inner=cv2.erode(np.float32(a>.98),np.ones((9,9)))*(1-(hole>.02)); fill=spread(F,inner); T=F*(1-hole[...,None])+fill*hole[...,None]
Ta=a*(1-np.clip(P_([(395,430),(440,440),(470,500),(470,640),(400,640)],2),0,1)*0)
sky=C.layer('town',rgba(bg,np.ones(sh)),relief(6.5),k=K,net=70,mesh=50,atlas='rear',move=lambda t,u,P: shift(9*C.osc(t,1,.1),2.5*C.osc(t,1,.35),ss((330-P[:,1])/200)*np.clip(ss((P[:,0]-560)/200)+ss((70-P[:,1])/40),0,1)))
# birds: cut from the painting, flapping around their own body axis on a straight flight across the card
BIRDS=dict(b1=([(236,147),(250,163),(257,195),(280,195),(274,209),(300,251),(284,256),(255,242),(236,252),(216,242),(220,217),(231,208),(222,170)],(243,226),(272,201),0.,1.,3.0),b2=([(401,157),(425,180),(440,157),(450,160),(446,190),(452,195),(444,203),(418,238),(400,214),(412,205)],(404,218),(447,192),0.,1.25,3.4),b3=([(238,330),(262,338),(282,347),(272,354),(252,370),(243,356)],(242,340),(279,349),.0,.8,3.8))
def bird(tail,beak,v,f,ph):
    tail,beak=np.array(tail,float),np.array(beak,float); x=(beak-tail)/np.linalg.norm(beak-tail); n=np.array([-x[1],x[0]]); c=(tail+beak)/2
    def mv(t,u,P):
        q=(np.mod(np.asarray(t)/C.T+.35,1)-.35); X=v*q*C.T; Y=-26*np.sin(2*np.pi*q*1.5)*np.abs(q)-18*q*C.T*.4; g=np.sin(2*np.pi*(round(f*C.T)*q+.25+0*ph)); d=P-c; al=d@x; pe=d@n; k=.56+.44*(g[:,None]); far=np.abs(pe)[None]; return np.stack([X[:,None]+pe*n[0]*(k-1),Y[:,None]-4*g[:,None]+pe*n[1]*(k-1)],-1)
    return mv
for n,(p,tl,bk,_,sc,f) in BIRDS.items(): ba,bf=matte(art,[p],4,scale=1.); v={'b1':150,'b2':168,'b3':122}[n]; C.layer(n,rgba(bf,ba),4. if n!='b3' else 5.,k=K,net=9,mesh=9,atlas='rear',res=1.3,move=bird(tl,bk,v,f,0))
REL=relief(1.2,[(640,330,-.9),(640,230,-.5),(560,400,-.5),(470,450,-.2),(640,520,-.1),(900,400,.1),(985,460,.2),(250,730,-.5),(400,680,0),(160,960,.2),(760,560,.4)],lo=-1.,hi=.6)
noh=1-np.clip(cv2.dilate(h,np.ones((9,9)))*1.2,0,1); C.layer('man',rgba(T,Ta*noh*(1-P_([(395,452),(500,492),(500,560),(560,640),(560,700),(505,690),(430,650),(395,600)],2)*(1-np.float32(cv2.erode(P_(Q.MAN),np.ones((1,1)))))*1)),REL,k=K,net=42,mesh=20,move=torso)
C.layer('arm',rgba(F,A),relief(.45),k=K,net=26,mesh=13,move=arm)
C.layer('cape',rgba(F,a*P_(CAPE,1.)*(1-G(P_([(545,520),(520,450),(500,300),(700,300),(700,520)]),14))),lambda p:REL(p)-.05,k=K,net=42,mesh=20,like='man')
C.layer('roof',rgba(art,r),relief(-.2,[(100,1050,.2),(600,720,0),(985,460,.3),(500,1200,-.7),(500,1424,-.9),(100,1424,-.6),(950,1424,-.6)]),k=K,net=200,mesh=60,atlas='rear')
C.layer('hand',rgba(Fh,h),relief(-.35),k=K,net=30,mesh=12,move=lambda t,u,P: shift(0*np.asarray(t),1.2*np.asarray(b(t))+C.key(u,(0,0),(.7,0),(1.1,3.),(1.6,3.),(2.0,0),(2.4,0)),ss((P[:,1]-652)/-30+1)*.8)+shift(0*np.asarray(t),C.key(u,(0,0),(.7,0),(1.1,-2.5),(1.6,-2.),(2.,0),(2.4,0)),near(P,(625,665),(45,30))))
# ---- air
wh=(1.,1.,1.)
C.particles('snow_far',tex='flake',mode='add',at=(420,-60),z=5.,after='town',max=170,rate=20.,life=(7,9),size=(.05,.11),vx=(-.9,-.3),vy=(-2.0,-1.5),box=(17,1,3),fade=(.05,.9),color=(.75,.8,.9),alpha=.6,tx=4,ty=4,bright=1.,noise=.25)
C.particles('snow_mid',tex='flake',mode='add',at=(520,-60),z=.2,after='roof',max=110,rate=14.,life=(6,8),size=(.07,.15),vx=(-1.2,-.4),vy=(-2.4,-1.8),box=(14,1,2),fade=(.05,.9),color=(.85,.9,1.),alpha=.8,tx=4,ty=4,bright=1.,noise=.3)
C.particles('snow_near',tex='flake',mode='add',at=(560,-60),z=-4.,after='hand',max=26,rate=3.2,life=(5,7),size=(.13,.24),vx=(-1.5,-.6),vy=(-2.9,-2.2),box=(11,1,1),fade=(.05,.9),color=(.8,.86,1.),alpha=.42,tx=4,ty=4,bright=1.,noise=.3)
C.particles('spindrift',tex='fog',mode='add',at=(560,740),z=-.3,after='roof',max=40,rate=9.,life=(1.8,3.),size=(.7,1.6),vx=(-1.7,-.7),vy=(-.35,.25),box=(12,.15,.2),angle=31.,fade=(.3,.5),color=(.55,.6,.7),alpha=.22,tx=2,ty=2,bright=1.,spin=25.,grow=(.5,1.4))
C.particles('smoke',tex='smoke',mode='blend',at=(985,325),z=6.,after='town',max=40,rate=4.5,life=(5,7),size=(.7,1.3),vx=(-.55,-.25),vy=(.55,.8),shape='ball',radius=.1,fade=(.12,.4),color=(.74,.76,.82),alpha=.35,tx=2,ty=2,spin=18.,grow=(.5,2.2))
C.track('breath',lambda t,u: C.per([(0,0),(.55,0),(.75,1),(1.25,1),(1.6,0),(4.55,0),(4.75,1),(5.25,1),(5.6,0)],t,1)*(1 if u is None else ss(u,.1,.2)*0)+C.key(u,(0,.0),(.1,.5),(.45,.6),(.7,0),(1.85,0),(2.0,.6),(2.3,0),(2.4,0),sm=1))
C.particles('breath',tex='fog',mode='add',at=(645,392),z=.1,after='cape',bone='',track='breath',max=24,rate=13.,life=(.9,1.5),size=(.25,.5),vx=(-.6,-.1),vy=(-.35,.05),shape='ball',radius=.05,fade=(.2,.4),color=(.5,.55,.65),alpha=.35,tx=2,ty=2,bright=1.,spin=40.,grow=(.5,2.2))
card=C
