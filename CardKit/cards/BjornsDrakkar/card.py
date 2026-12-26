"""Bjorn's Drakkar (4032). The longship climbs a wave out of the fjord, hangs for a moment with its bow in the air and crashes down in front of us; the sail snaps full. Then it fights the swell: waves roll past in front and behind, the hull pitches, spray bursts over the bow."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
T_=10.; TI=2.6; C=Card(4032,T_,TI); K=1.5; art,bg0=rd('art'),rd('bg_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); rda=lambda n: cv2.imread('src/'+n+'.png',-1).astype(np.float32)/255
SAIL=[(238,398),(300,374),(400,336),(514,297),(518,262),(526,250),(534,270),(540,288),(650,246),(780,196),(880,146),(960,97),(966,103),(948,128),(905,240),(880,330),(862,420),(853,520),(850,600),(855,700),(865,800),(880,900),(895,980),(913,1040),(955,1086),(950,1091),(910,1064),(870,1047),(820,1024),(770,1002),(735,987),(705,974),(680,957),(640,940),(600,920),(545,904),(500,887),(450,874),(400,864),(365,850),(338,822),(300,800),(250,760),(222,690),(212,600),(212,520),(222,460),(240,424),(262,407)]
HEAD=[(197,700),(210,680),(235,662),(262,656),(290,668),(306,690),(311,730),(312,752),(327,775),(334,800),(330,825),(310,845),(275,858),(240,862),(200,879),(215,862),(245,845),(262,835),(255,820),(235,815),(215,812),(190,842),(149,889),(165,850),(190,815),(208,800),(212,770),(207,745),(193,733)]
HULL=[(245,850),(232,900),(218,960),(205,1000),(197,1050),(191,1115),(189,1180),(160,1212),(110,1262),(42,1338),(60,1345),(120,1340),(250,1340),(400,1335),(560,1325),(700,1315),(780,1292),(812,1250),(832,1200),(833,1150),(829,1110),(818,1095),(815,1040),(800,1032),(795,1045),(770,1040),(765,1010),(740,985),(718,976),(700,1000),(680,1030),(650,1062),(630,1078),(642,1058),(637,1040),(622,1030),(608,1022),(600,1025),(598,1000),(592,986),(575,985),(566,1000),(572,1025),(562,1035),(565,1053),(545,1056),(538,1090),(532,1098),(532,880),(516,880),(514,1095),(500,1110),(484,1108),(470,1095),(485,1060),(480,1020),(470,1000),(445,995),(443,960),(430,945),(410,948),(402,965),(400,990),(385,1010),(378,1040),(365,1045),(340,1010),(312,965),(312,915),(304,899),(296,908),(300,950),(270,920),(275,880),(285,845)]
ROPES=[((608,915),(630,1080)),((627,925),(640,1060)),((646,935),(674,1075)),((612,915),(604,1030)),((394,862),(512,1070)),((828,1124),(950,1086)),((322,850),(305,912)),((765,985),(772,1040))]
# ---- the ship as a whole. SLAM: the bow comes down
SLAM=1.08; V=(600.,1215.); PIV=(520.,1290.)
def far(u): return C.key(u,(0,1.),(.35,.80),(.75,.36),(SLAM,.02),(1.3,-.015),(1.7,0),(2.6,0),sm=1.6)
def pitch(t,u): return 3.0*C.osc(t,2,.09)+.9*C.osc(t,3,.3)+C.key(u,(0,2),(.30,8.5),(.62,11.),(.84,6.),(SLAM,-6.),(1.34,2.6),(1.72,-1.2),(2.1,.2),(2.4,0),(2.6,0),sm=1.3)      # + = bow up
def heave(t,u): return 13*C.osc(t,2,.30)+5*C.osc(t,1,.4)+C.key(u,(0,14),(.35,-26),(.68,-58),(SLAM,30),(1.36,-12),(1.75,5),(2.2,0),(2.6,0),sm=1.3)
def ride(t,u,P):
    c=np.asarray(far(u)); o=turn(P,PIV,pitch(t,u))+shift(0*N(t),heave(t,u),np.ones(len(P))); s=1-.42*c; Q=P[None]+o; return (Q-np.array(V))*s[...,None,None]+np.array(V)-P[None]+shift(74*c,-14*c,np.ones(len(P)))
def fill(t,u): return .30*C.osc(t,2,.32)+.16*C.osc(t,3,.6)+C.key(u,(0,-.55),(.5,-.75),(.95,-.5),(1.22,1.1),(1.42,.10),(1.66,.55),(1.95,-.06),(2.3,0),(2.6,0),sm=.9)
def slack(u): return C.key(u,(0,1),(.9,1),(1.2,.5),(1.6,.12),(2.2,0),(2.6,0),sm=1)
def sail(t,u,P):
    x,y=P.T; d=y-(400-.42*(x-240)); hold=1-.88*near(P,(262,760),(150,170),.45); w=ss(d/330)*ss(np.hypot(x-950,y-1085)/420)*hold; foot=ss((d-350)/260)*ss(np.hypot(x-950,y-1085)/300)*hold; A=np.asarray(fill(t,u)); o=shift(-36*A,11*A,w*(.55+.45*ss((700-x)/400)))+shift(-9*A,18*A,foot*.6)
    T=N(t)[:,None]; a=(1+.9*np.atleast_1d(slack(u))[:,None]) if u is not None else 1.; ph=x*.0052+y*.0016; r=np.sin(2*np.pi*(6*T/C.T-ph*1.6))*4.2+np.sin(2*np.pi*(11*T/C.T-ph*3.1+.3))*2.2; edge=np.maximum(foot,ss((330-x)/140)*w); g=(w*.55+edge*.9)[None]*r*a; o=o.copy(); o[...,0]+=-g; o[...,1]+=.55*g; return o+ride(t,u,P)
def crew(t,u,P):
    o=ride(t,u,P); a=pitch(t,u)      # the men lean against the pitch of the deck and haul the ropes
    o=o+turn(P,(430,1090),-.9*a,near(P,(430,1010),(62,95),.5))+turn(P,(425,985),C.per([(0,0),(1.5,0),(2.2,-5),(4.6,-5),(5.6,3),(8.2,3),(9.2,0)],t,3),near(P,(424,962),(32,34),.5))
    pull=C.per([(0,0),(1.1,0),(1.8,1),(2.5,.1),(4.6,0),(5.3,1),(6.0,.1),(7.8,0),(8.4,1),(9.1,.1)],t,2)+C.key(u,(0,.3),(.8,.4),(1.25,1.6),(1.7,.3),(2.2,0),(2.6,0),sm=1); return o+turn(P,(585,1100),-4.6*pull,near(P,(590,1030),(52,72),.5))+turn(P,(710,1120),-.8*a,near(P,(712,1070),(52,62),.5))
# ---- fjord
hu,Fh=matte(art,[HULL,HEAD],5); sa,Fs=matte(art,[SAIL],5); rp=np.zeros(sh,np.float32)
for a,b in ROPES: cv2.line(rp,(int(a[0]*K),int(a[1]*K)),(int(b[0]*K),int(b[1]*K)),1.,4,cv2.LINE_AA)
rp=G(rp,.7); allm=np.maximum.reduce([hu,sa,rp,P_(SAIL),P_([(20,1270),(880,1225),(900,1345),(20,1360)],8)]); bg=plate(art,bg0,allm,24,8);
sky=lambda P: ss((P[:,1]+20)/60)*(1-ss((P[:,1]-250)/160))*ss((P[:,0]-400-.25*P[:,1])/110)*ss((960-.1*P[:,1]-P[:,0])/90)
def air(t,u,P): T=N(t)[:,None]; return np.stack([20*np.sin(2*np.pi*(T/C.T+P[:,1]*.0016))+8*np.sin(2*np.pi*(2*T/C.T+P[:,0]*.002)),7*np.sin(2*np.pi*(T/C.T+P[:,0]*.0022+.3))],-1)*sky(P)[None,:,None]
C.layer('bg',rgba(bg,np.ones(sh)),relief(6.,[(100,300,1.5),(380,300,4.),(700,300,8.),(950,700,3.),(860,500,6.),(500,1150,4.),(60,1100,.5),(960,1150,1.5)],lo=.5,hi=8.),k=K,net=110,mesh=55,atlas='rear',move=air)
gl=np.exp(-((X-(640+.16*Y))/(120+.10*Y))**2)*ss((Y+80)/260)*(1-ss((Y-900)/320)); C.track('shaft',lambda t,u: .13+.09*C.osc(t,1,.15)+.03*C.osc(t,3,.4)); C.layer('shaft',np.dstack([np.ones(sh)*.86,np.ones(sh)*.93,np.ones(sh)*.94,gl]).astype(np.float32),3.4,k=K,mode='add',track='shaft',mesh=90,res=.35,pivot=(640,-200),pose=lambda t,u: dict(rz=3.2*C.osc(t,1,.4)))
def bolt(t,u,a): return C.per([(0,0),(6.05,0),(6.12,1),(6.22,.25),(6.32,.85),(6.75,.0),(8,0)],t,0)*a
C.track('flash',lambda t,u: np.clip(bolt(t,u,.42),0,1)); C.layer('flash',np.dstack([np.ones(sh),np.ones(sh)*.93,np.ones(sh)*.86,(1-ss((Y-430)/330))*ss((X-330-.2*Y)/160)*G(np.clip(1.4-np.abs(G(bg,5).mean(2)-.55)*2,0,1),4)]).astype(np.float32),4.4,k=K,mode='add',track='flash',mesh=90,res=.35)
# ---- sea behind the ship: the fjord's own water, then a rolling swell
wa,wb=rda('wave_1'),rda('wave_2'); WK=wa.shape[1]/1130.
def tone(a,g,s=1.): q=a.copy(); q[...,:3]=np.clip((q[...,:3]*np.array(g)-.2)*s+.2,0,1); return q
def water(t,u,P): x,y=P.T; T=N(t)[:,None]; q=np.interp(y,[1165,1215,1300],[0,.6,1.]); return np.stack([9*np.sin(2*np.pi*(2*T/C.T-x*.0042+y*.013))*q,(7*np.sin(2*np.pi*(3*T/C.T-y*.016-x*.0031)))*q],-1)
storm=match(rd('storm'),bg,np.float32((Y>1185)&(Y<1300)),50); C.layer('sea',rgba(storm*.55+bg*.45,ss((Y-1168)/26)*(1-ss((Y-1330)/20))),lambda p: np.interp(p[:,1],[1160,1200,1300,1440],[4.4,3.6,2.6,2.]),k=K,net=100,mesh=50,atlas='rear',move=water)
tiles(C,'far',tone(wb[:330,::-1],(.86,.88,.84)),1130.,WK,1172.,2.1,n=1,amp=9,wave=2,tw=3,net=150,mesh=50,atlas='sea',res=.62)
# ---- ship: underside from a second painting (seen only when a wave lifts it), hull and crew, sail, figurehead
kl=rda('keel'); Yk,Xk=np.mgrid[0:kl.shape[0],0:kl.shape[1]].astype(np.float32)/K; ka=kl[...,3]*ss((Yk-1215)/40)*np.where(Xk<300,ss((Xk-200)/60),1); ko=kl.copy(); ko[...,:3]*=(1-.45*ss((Yk-1270)/60))[...,None]; ko[...,3]=ka; HZ=relief(.3,[(250,1000,-.8),(60,1330,-1.6),(430,1020,.1),(590,1040,.6),(715,1070,.9),(800,1100,1.3),(520,950,.4),(400,1250,-.5)],lo=-1.7,hi=1.6); C.layer('keel',ko,lambda p: HZ(p)+.05,k=K,net=200,mesh=50,move=ride)
low=1-ss((Y-(1296+10*np.sin(X/37)+6*np.sin(X/13)))/16); ram=P_([(191,1170),(230,1190),(300,1290),(200,1300),(40,1345),(60,1322),(110,1262)],2)      # the painted foam at the waterline stays behind: the ship now moves up and down in real waves
hl=np.where((rp>hu)[...,None],art,Fh); C.layer('hull',rgba(hl,np.maximum(np.maximum(hu*(1-P_(HEAD,1.5)*(Y<835)),0),rp*.95)*np.maximum(low,ram*(1-ss((Y-1322)/14)))),HZ,k=K,net=60,mesh=24,move=crew)
ms=art[int(965*K):int(1060*K),int(505*K):int(560*K)]; mt=np.zeros(art.shape,np.float32); hh=ms.shape[0]; ty=int(965*K); 
for j in range(3): a_=ty-(j+1)*hh; mt[a_:a_+hh,int(505*K):int(560*K)]=ms[::-1] if j%2==0 else ms
C.layer('mast',rgba(mt,P_([(523,970),(544,970),(541,720),(526,720)],1.)),HZ,k=K,net=200,mesh=60,move=ride)      # the part of the mast hidden by the sail
hd=P_(HEAD,3); Fs2=np.where((hd>.03)[...,None],spread(Fs,(sa>.98)&(hd<.01)),Fs); SZ=relief(-.2,[(300,560,-1.0),(500,600,-1.2),(700,600,-.8),(900,300,.3),(945,1080,.5),(250,400,0),(520,300,.1)],lo=-1.4,hi=.7); C.layer('sail',rgba(Fs2,np.maximum(sa,P_(SAIL,1.2)*(hd>.03))),SZ,k=K,net=62,mesh=28,move=sail)
C.track('sun',lambda t,u: np.clip(.10+.13*C.osc(t,1,.15)+.05*C.osc(t,3,.4),0,1)+bolt(t,u,.16)); C.layer('sunlit',rgba(np.clip(Fs2*1.1,0,1),sa*np.exp(-((X-(600+.1*Y))/260)**2)),lambda p: SZ(p)-.03,k=K,mode='add',track='sun',like='sail',mesh=48,res=.5)
C.layer('head',rgba(Fh,np.minimum(hu,P_(HEAD,1.2))),-1.1,k=K,net=170,mesh=40,move=ride)
# ---- spray thrown up by the bow: painted bursts that shoot up, spread and fall
sp=cv2.imread('../../tex/splash.png',-1).astype(np.float32)/255
def burst(n,i,x,y,z,size,t0,lift=1.,intro=False,flip=False,a_=1.):
    q=sp[(i//2)*512:(i//2)*512+512,(i%2)*512:(i%2)*512+512]; q=q[:,::-1] if flip else q; age=lambda t,u: (N(u)-t0 if u is not None else N(t)*0-9.) if intro else np.mod(N(t)-t0+1.,C.T)-1.
    C.track(n,lambda t,u: a_*ss(age(t,u)/.07)*(1-ss((age(t,u)-.34)/.72)))
    def pose(t,u): a=age(t,u); a=np.where(a>1.2,0,np.clip(a,0,1.2)); g=1-np.exp(-a/.17); return dict(sx=.42+.72*g+.22*a,sy=(.22+.98*g)*(1-.42*ss((a-.35)/.8)),dy=lift*size*(-.30*g+.55*a*a),dx=size*.12*a)
    C.layer(n,q,z,at=(x-size/2,y-size*.80),k=512/size,mode='blend',track=n,pivot=(x,y),pose=pose,mesh=size/3,atlas='spray')
for n,i,x,y,s,t0,f in(('b0',0,215,1334,330,3.42,0),('b1',3,330,1349,300,3.62,1),('b2',2,205,1334,380,8.42,0),('b3',1,390,1354,280,8.66,1),('b4',3,250,1339,230,5.9,0),('b5',0,300,1344,220,.9,1)): burst(n,i,x,y,-1.35,s,t0,flip=bool(f))
# ---- swell in front of the ship
tiles(C,'mid',tone(wb[:520],(.98,1.,.96)),1130.,WK,1256.,-1.5,n=1,x0=-430.,amp=13,wave=2,tw=3,net=150,mesh=50,atlas='sea',res=.8,lift=lambda t,u: C.key(u,(0,-16),(.45,16),(.8,8),(SLAM+.1,12),(1.6,8),(2.1,0),(2.6,0),sm=2))
for n,i,x,y,s,t0,f,li in(('s0',2,170,1330,620,SLAM-.03,0,1.),('s1',0,430,1350,560,SLAM+.03,1,.9),('s2',3,690,1330,420,SLAM+.10,0,.8)): burst(n,i,x,y,-1.9,s,t0,lift=li,intro=True,flip=bool(f))
C.track('fall',lambda t,u: C.per([(0,.1),(3.3,.1),(3.5,1),(3.9,.5),(4.4,.1),(8.3,.1),(8.5,1),(8.9,.5),(9.4,.1)],t,1)+C.key(u,(0,-.0),(SLAM-.04,0),(SLAM+.04,3.2),(SLAM+.3,1.2),(1.7,0),(2.6,0),sm=.5))
C.particles('drops',tex='drop',mode='blend',at=(260,1290),z=-2.1,after='s2',track='fall',max=220,rate=105.,life=(.6,1.3),size=(.05,.17),vx=(-2.6,3.0),vy=(2.2,6.6),box=(3.8,.3,.6),fade=(.04,.5),color=(.88,.94,.92),alpha=.9,gravity=1.05)
C.particles('mist_bow',tex='fog',mode='blend',at=(290,1285),z=-1.8,after='mid1',track='fall',max=60,rate=24.,life=(.9,1.8),size=(1.4,3.),vx=(-.4,1.7),vy=(.4,2.0),box=(4.2,.4,.3),fade=(.15,.4),color=(.84,.91,.89),alpha=.34,tx=2,ty=2,spin=24.,grow=(.6,1.6),gravity=.12)
C.particles('wash',tex='splash',mode='blend',at=(480,1300),z=-1.5,after='mid0',max=40,rate=9.,life=(.6,1.1),size=(.7,1.5),vx=(.5,1.8),vy=(.2,.7),box=(6.4,.25,.2),fade=(.18,.4),color=(1.,1.,1.),alpha=.75,tx=2,ty=2,spin=8.,grow=(.5,1.3),gravity=.10)
tiles(C,'near',tone(wa[:470],(.92,.95,.92)),1130.,WK,1326.,-2.9,n=2,x0=-90.,amp=15,wave=1,tw=3,net=150,mesh=50,atlas='sea',res=.8,lift=lambda t,u: 8*C.osc(t,2,.55)+C.key(u,(0,-34),(.6,-8),(SLAM+.16,34),(1.5,-14),(2.0,0),(2.6,0),sm=2))
# ---- weather
C.particles('fjord',tex='fog',mode='blend',at=(620,1080),z=3.0,after='far1',max=26,rate=3.,life=(6,8),size=(3.5,7),vx=(-.1,.7),vy=(-.05,.14),box=(13,3.6,1),fade=(.35,.6),color=(.62,.70,.74),alpha=.26,tx=2,ty=2,spin=6.)
C.particles('low_cloud',tex='fog',mode='blend',at=(560,120),z=5.,after='flash',max=20,rate=2.2,life=(7,8),size=(5,9),vx=(.15,.6),vy=(-.05,.05),box=(13,3,1),fade=(.35,.6),color=(.52,.54,.58),alpha=.30,tx=2,ty=2,spin=5.)
C.particles('rain',tex='drop',at=(470,300),z=-3.2,after='near2',max=150,rate=120.,life=(.7,1.),size=(.025,.05),vx=(2.0,2.8),vy=(-15.,-12.),box=(15,10,2),fade=(.1,.5),color=(.62,.68,.70),alpha=.42,stretch=(5.,.05))
C.track('shx',lambda t,u: C.key(u,(0,0),(SLAM,0),(SLAM+.06,.05),(SLAM+.14,-.04),(SLAM+.24,.02),(SLAM+.4,0),(2.6,0),sm=.2) if u is not None else 0*N(t)); C.track('shy',lambda t,u: C.key(u,(0,0),(SLAM,0),(SLAM+.05,-.06),(SLAM+.13,.045),(SLAM+.23,-.02),(SLAM+.4,0),(2.6,0),sm=.2) if u is not None else 0*N(t)); C.shake=('shx','shy')
card=C
