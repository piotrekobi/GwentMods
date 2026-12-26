"""Curse of Lust (4092). The moon slides across the low red sun; at the moment of eclipse the corona flares, the town sinks into dusk and its windows light up. Then the ring of light smoulders over the town, mist crawls, birds circle the tower."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(4092,8.,2.4); K=1.5; art,bg0=rd('art'),rd('bg_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); S=(516.,213.); R=166.; EC=.98
SKYL=[(-20,715),(5,722),(20,745),(40,785),(65,770),(98,745),(98,700),(107,660),(107,612),(92,583),(110,575),(150,520),(180,470),(183,410),(175,402),(195,375),(206,350),(207,318),(211,318),(212,350),(222,375),(235,402),(228,410),(230,465),(255,510),(285,560),(306,580),(295,590),(290,640),(277,690),(302,690),(305,655),(318,620),(323,655),(335,660),(380,660),(420,655),(432,595),(445,590),(450,545),(452,480),(450,430),(452,395),(447,385),(443,352),(455,345),(460,320),(470,310),(470,285),(482,270),(488,255),(494,268),(535,278),(550,300),(552,325),(557,350),(574,355),(572,395),(565,402),(567,430),(565,500),(570,548),(600,560),(640,575),(655,570),(658,510),(672,495),(677,490),(700,505),(712,498),(720,505),(735,545),(750,575),(750,610),(800,612),(830,610),(838,598),(846,610),(850,640),(880,640),(905,640),(925,610),(940,570),(955,555),(956,530),(961,532),(962,565),(975,600),(990,640),(1010,690),(1010,1450),(-20,1450)]
FL=[[(206,316),(215,320),(235,329),(255,327),(264,333),(280,341),(294,347),(272,349),(255,345),(235,349),(215,347),(206,338)],[(955,529),(975,533),(1005,534),(1005,552),(975,551),(957,549)]]
ta,Ft=matte(art,[SKYL],7); fm=np.clip(P_(FL[0])+P_(FL[1]),0,1); fa,Ff=matte(art,fm,4)
D=np.hypot(X-S[0],Y-S[1]); low=1-ss((Y-285)/75)      # the painted disc melts into the haze below
kn=(cv2.dilate(np.maximum(P_(SKYL),fm),np.ones((21,21)))<.3); beh=spread(art,kn,(6,12,24,48,96,200)); g_=G(cv2.dilate(np.maximum(np.maximum(ta,P_(SKYL)),fm),np.ones((9,9))),3)[...,None]; sky=art*(1-g_)+beh*g_; moon=spread(art,(D<R-2)&(cv2.dilate(P_(SKYL),np.ones((25,25)))<.5),(3,6,12,24,48,96)); disc=np.clip((R+.5-D)/3.5+.5,0,1)
hole=disc*low; sky=np.dstack([sky,1-hole])      # the sky has a round hole; sun and moon pass behind it
CL=relief(8.6,[(500,200,0.),(100,100,-1),(900,150,-1.5),(500,700,.6)],lo=-2,hi=.8)
def clouds(t,u,P):
    x,y=P.T; T=N(t)[:,None]; r=np.hypot(x-S[0],y-S[1]); q=ss((r-190)/140)*np.minimum(ss((x+40)/160),ss((1032-x)/160))*ss((y+30)/90)*ss((820-y)/150); e=np.asarray(C.key(u,(0,1),(1.2,.35),(2.0,0),(2.4,0)))
    return np.stack([(34*np.sin(2*np.pi*(T/C.T+y*.0021))+13*np.sin(2*np.pi*(2*T/C.T+x*.0024+.4)))*q,(12*np.sin(2*np.pi*(T/C.T+x*.0019+.2))+6*np.sin(2*np.pi*(2*T/C.T-x*.003)))*q],-1)+shift(-26*e,0*N(t),q)
yy_,xx_=np.mgrid[0:400,0:400]; r_=np.hypot(xx_-199.5,yy_-199.5)/200; sd=np.ones((400,400,4),np.float32); sd[...,:3]=np.array([.62,.86,1.])*(1-ss(r_,.2,1.)[...,None])+np.array([.80,.95,1.])*ss(r_,.2,1.)[...,None]; C.layer('sundisc',sd,9.6,at=(S[0]-R-12,S[1]-R-12),k=200/(R+12),mesh=120,atlas='rear')
def off(u): return C.key(u,(0,1.),(.25,.80),(.60,.36),(.85,.06),(EC,.0),(1.2,0),(2.4,0),sm=1.2)
mv=lambda t,u: dict(dx=285*np.asarray(off(u)),dy=-120*np.asarray(off(u))); C.layer('moon',rgba(moon,np.clip((R+3.-D)/2+.5,0,1)),9.3,k=K,mode='std',atlas='rear',mesh=60,pivot=S,pose=mv)
C.layer('sky',sky,CL,k=K,net=66,mesh=33,atlas='rear',move=clouds)
def spot(n,c,rad,tint,trk,z,g,a=(.8,.35),**kw):
    q=np.zeros((300,300,4),np.float32); yy,xx=np.mgrid[0:300,0:300]; d=np.hypot(xx-149.5,yy-149.5)/150; q[...,:3]=1; q[...,3]=(a[0]*np.exp(-(d/g[0])**2)+a[1]*np.exp(-(d/g[1])**2))*np.clip((1-d)*3,0,1); C.layer(n,q,z,at=(c[0]-rad,c[1]-rad),k=150/rad,mode='add',track=trk,tint=tint,mesh=rad/2,pivot=c,pose=kw.get('pose',lambda t,u: dict()))
# ---- moon and corona
rim=np.exp(-((D-R-4)/9)**2)+.45*np.exp(-(np.maximum(D-R,0)/38)**2)*(D>R-4); an=np.arctan2(Y-S[1],X-S[0]); q=np.random.default_rng(2); ray=np.zeros(sh,np.float32)
for i in range(70): a0=q.uniform(-np.pi,np.pi); L=q.uniform(20,85); d_=np.abs(np.angle(np.exp(1j*(an-a0)))); ray+=q.uniform(.2,.6)*np.exp(-(d_*R/q.uniform(3,9))**2)*np.exp(-np.maximum(D-R,0)/L)*(D>R-3)
for i in(0,1):
    C.track(f'cor{i}',lambda t,u,i=i: (.26+(.18 if i else -.18)*C.osc(t,2,.1)+.06*C.osc(t,5,i*.5))*(1 if u is None else ss(u,.7,1.1))+C.key(u,(0,.10),(.7,.05),(EC-.02,.25),(EC+.05,1.5),(EC+.30,.55),(1.8,.05),(2.2,0),(2.4,0),sm=.5)); C.layer(f'corona{i}',np.dstack([np.ones(sh)*.72,np.ones(sh)*.86,np.ones(sh),np.clip((rim*.6+ray*(.9 if i else .6)),0,1)*(.25+.75*low)*(D<R+230)]).astype(np.float32),8.2,k=K,mode='add',track=f'cor{i}',mesh=60,res=.8,pivot=S,pose=lambda t,u,i=i: dict(rz=(9 if i else -9)*C.osc(t,1,i*.3)+(9 if i else 0),sx=1+.012*C.osc(t,3,i*.4),sy=1+.012*C.osc(t,3,i*.4)))
C.track('glare',lambda t,u: .05+.025*C.osc(t,2,.3)+C.key(u,(0,.40),(.45,.32),(.85,.12),(EC,.05),(EC+.06,.34),(EC+.35,.12),(1.8,0),(2.4,0),sm=.6)); spot('glare_',S,560,(1.,.74,.60),'glare',8.,(.30,.6)); C.track('bead',lambda t,u: .30+.10*C.osc(t,2,.15)+.06*C.osc(t,5,.3)+C.key(u,(0,-.3),(EC-.06,-.2),(EC+.04,1.),(EC+.35,.4),(1.9,0),(2.4,0),sm=.5)); spot('bead_',(S[0]+R*.985,S[1]-6),150,(1.,.86,.66),'bead',7.9,(.18,.5))
# ---- birds round the tower
bird=np.zeros((96,96,4),np.float32); bird[...,:3]=[.16,.10,.16]
for sx in(-1,1): cv2.fillPoly(bird[...,3:].copy(),[np.int32([(48,50)])],1.)
m_=np.zeros((96,96),np.float32); cv2.fillPoly(m_,[np.int32([(48,54),(40,47),(28,42),(16,43),(4,50),(14,37),(28,34),(40,40),(48,46),(56,40),(68,34),(82,37),(92,50),(80,43),(68,42),(56,47)])],1.,cv2.LINE_AA); bird[...,3]=G(m_,.8)
for i in range(7):
    ph=i*.137+.02*(i%3); rx,ry=[(150,34),(185,46),(130,26),(205,40),(165,52),(140,40),(215,30)][i]; cy=[318,352,300,336,372,410,290][i]; sz=[23,18,21,15,19,17,14][i]
    def pose(t,u,ph=ph,rx=rx,ry=ry,i=i,cy=cy): a=2*np.pi*(N(t)/C.T*(1 if i%2 else -1)+ph); f=np.sin(2*np.pi*((17+i)*N(t)/C.T+i*.3)); e=np.asarray(C.key(u,(0,1),(EC-.2,1),(1.6,.25),(2.2,0),(2.4,0))); return dict(dx=rx*np.cos(a)*(1-.75*e),dy=ry*np.sin(a)+7*np.sin(3*a)+60*e,dz=-2.2*np.sin(a),sx=1-.18*np.abs(f),sy=.80+.42*f*(.7+.3*np.sin(2*np.pi*(2*N(t)/C.T+i*.4))),rz=(-14*np.cos(a))*(1 if i%2 else -1))
    C.layer(f'bird{i}',bird,3.4,at=(512-sz*1.4,cy-sz*1.4),k=96/(sz*2.8),mesh=sz*3,pivot=(512,cy),pose=pose)
# ---- town
lum=art.max(2); yel=np.clip((art[...,1]-art[...,0]-.10)/.12,0,1)*np.clip((art[...,2]-.52)/.15,0,1)*(Y>315)*P_(SKYL)*(1-P_([(630,640),(780,640),(780,720),(630,720)])); win=np.clip(G(cv2.dilate(yel,np.ones((3,3))),1.2)*1.3,0,1); dim=spread(art,(cv2.dilate(yel,np.ones((9,9)))<.05),(2,4,8,16)); town=Ft*(1-win[...,None]*.85)+dim*win[...,None]*.85
TZ=relief(1.5,[(500,300,2.6),(500,560,2.4),(700,520,2.8),(200,400,1.0),(200,650,1.0),(960,600,.2),(260,800,-1.),(260,1000,-1.3),(540,850,.4),(720,860,.5),(900,850,-.6),(320,680,2.6),(840,640,2.6),(500,1150,-1.8),(100,1300,-2.4),(900,1300,-3.2),(500,1400,-3.4)],s=.05,lo=-3.5,hi=3.)
C.layer('town',rgba(town,ta),TZ,k=K,net=300,mesh=36,atlas='main')
grp=np.int32(X/62+7*np.floor(Y/70))%4; heat=np.clip(art*1.05,0,1)*win[...,None]+G(art*win[...,None],7)*1.2
for i in range(4):
    C.track(f'w{i}',lambda t,u,i=i: np.clip(.80+.13*C.osc(t,2+i,i*.27)+.10*C.osc(t,7+2*i,i*.4)+.06*C.osc(t,13+i,.1*i),0,1.3)*(.0 if False else 1.)*(1 if u is None else ss(u,EC+.08+.16*i,EC+.20+.16*i))+C.key(u,(0,0),(EC+.1+.16*i,0),(EC+.22+.16*i,.5),(EC+.5+.16*i,0),(2.4,0),sm=.4)); C.layer(f'win{i}',rgba(np.clip(heat,0,1),np.float32(grp==i)),lambda p: TZ(p)-.04,k=K,mode='add',track=f'w{i}',mesh=40)
C.track('day',lambda t,u: 0*N(t) if u is None else C.key(u,(0,.40),(.4,.30),(.85,.08),(EC,0),(2.4,0),sm=1)); C.layer('daylight',rgba(np.clip(art*np.array([.75,.95,1.1]),0,1),ta),lambda p: TZ(p)-.06,k=K,mode='add',track='day',mesh=60,res=.5)
for i,(p,c) in enumerate(zip(FL,((208,330),(957,540)))):
    C.layer(f'flag{i}',rgba(Ff,fa*np.clip(P_(p,3)*2,0,1)),[2.4,1.6][i],k=K,net=14,mesh=9,move=lambda t,u,P,c=c,i=i: (lambda q: np.stack([-2.5*q*(1+np.sin(2*np.pi*(5*N(t)[:,None]/C.T+i*.3))),8*q*np.sin(2*np.pi*(9*N(t)[:,None]/C.T-(P[:,0]-c[0])*.016+i*.3))],-1))(ss((P[:,0]-c[0]-2)/70)))
# ---- mist
for n,y,z,sz,r,vx,col_,a in(('haze',690,2.4,(4,7),2.6,(.30,.85),(.74,.50,.55),.30),('mist',930,-.2,(4,7.5),2.6,(-.85,-.3),(.45,.45,.54),.30),('fog',1290,-3.6,(4.5,8),3.,(.45,1.1),(.44,.46,.50),.34)): C.particles(n,tex='fog',mode='blend',at=(480,y),z=z,after='win3' if n!='fog' else 'daylight',max=26,rate=r,life=(6,8),size=sz,vx=vx,vy=(-.03,.08),box=(15,2.2,.8),fade=(.35,.6),color=col_,alpha=a,tx=2,ty=2,spin=5.)
C.particles('ash',tex='glow',at=(500,700),z=-1.5,after='daylight',max=46,rate=6.,life=(5,8),size=(.03,.10),vx=(-.3,.25),vy=(.05,.40),box=(13,16,4),fade=(.3,.6),color=(1.,.42,.36),alpha=.7,noise=.4)
card=C
