"""Lake Guardian: Dawn Aspect (4033). She stands with folded wings, then throws them open and the lake's magic swirls up around her; afterwards the feathers ripple, crest and reeds stir, streaks of light rise."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(4033,8.,2.4); K=1.5; art,bg0,nw,shut=rd('art'),rd('bg_1'),rd('nowings_1'),rd('shut_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); S0=np.array([480.,640.]); S1=np.array([462.,560.])
BODY=[(345,352),(340,335),(362,338),(385,335),(420,305),(460,280),(520,272),(602,276),(604,312),(590,346),(612,350),(606,380),(590,425),(568,475),(535,532),(498,508),(470,492),(432,498),(420,530),(424,575),(450,598),(485,622),(530,700),(560,800),(575,868),(640,868),(700,874),(737,882),(737,930),(722,962),(660,985),(600,985),(540,975),(495,1010),(480,1070),(482,1110),(492,1150),(490,1272),(478,1272),(474,1160),(470,1275),(460,1275),(464,1150),(458,1100),(450,1070),(430,1040),(395,990),(370,940),(345,880),(310,840),(270,790),(240,740),(230,680),(238,640),(258,600),(288,560),(312,520),(325,480),(324,452),(311,428),(322,405),(336,384)]
WN=[(452,612),(478,590),(488,540),(498,480),(518,430),(543,385),(572,338),(600,345),(640,310),(690,283),(740,254),(790,218),(850,193),(920,158),(1000,118),(1000,425),(940,428),(942,452),(918,502),(902,560),(893,620),(868,690),(853,742),(832,780),(802,835),(762,868),(720,872),(660,868),(610,852),(560,838),(520,832),(480,802),(440,792),(408,762),(420,738),(448,720),(440,680),(448,640)]
WF=[(476,276),(500,232),(550,182),(610,138),(680,93),(738,68),(728,96),(765,118),(706,166),(738,180),(692,206),(745,222),(700,256),(742,252),(690,286),(620,330),(560,360),(510,470),(492,560),(455,606),(425,585),(418,525),(440,470),(470,380)]
# ---- folding a wing: every feather turns towards the folded direction, the fan closes, the whole wing gets shorter
def fold(P,S,f,aim,close,short,lag=.0):
    d=P-S; r=np.hypot(*d.T); a=np.degrees(np.arctan2(d[:,1],d[:,0])); f=np.atleast_1d(np.asarray(f,float))[:,None]; w=ss(r/70); a2=a+(aim+(a-aim)*close-a)*f*w; r2=r*(1-(1-short)*f*w); return np.stack([S[0]+r2*np.cos(np.radians(a2)),S[1]+r2*np.sin(np.radians(a2))],-1)-P[None]
def openw(u,d=0.): return C.key(u,(0,1.),(.22+d,1.),(.40+d,1.08),(.66+d,.52),(.86+d,-.07),(1.10+d,.045),(1.42+d,-.012),(1.8+d,0),(2.4,0),sm=.9)
beat=lambda t: .022*C.osc(t,2,.05)+.012*C.osc(t,1,.3)
up=lambda t,u: 5*C.osc(t,2,.12)+C.key(u,(0,10),(.40,20),(.86,-13),(1.2,4),(1.6,0),(2.4,0),sm=1.2)
def stand(t,u,P): x,y=P.T; w=ss((1190-y)/330); return shift(0*N(t),up(t,u),w)+turn(P,(478,1080),.55*C.osc(t,1,.2),w)+swell(P,(330,700),.014*C.osc(t,2,.1),near(P,(340,720),(150,170)))
def ripple(t,P,S,a,n=6):
    d=P-S; r=np.hypot(*d.T); th=np.arctan2(d[:,1],d[:,0]); T=N(t)[:,None]; q=ss((r-90)/330)*a*(np.sin(2*np.pi*(n*T/C.T-r*.0048+th*.35))+.55*np.sin(2*np.pi*((n+3)*T/C.T-r*.0085+th*1.1+.3))); return np.stack([-np.sin(th)*q,np.cos(th)*q],-1)
anch=lambda t,u,S: stand(t,u,np.array([S]))
def nwing(t,u,P): return fold(P,S0,np.asarray(openw(u))+beat(t),64,.27,.66)+ripple(t,P,S0,3.4)+anch(t,u,S0)
def fwing(t,u,P): return shift(-10*np.maximum(np.asarray(openw(u,.04)),0),95*np.maximum(np.asarray(openw(u,.04)),0),np.ones(len(P)))+fold(P,S1,np.maximum(np.asarray(openw(u,.04)),-.012)+beat(t)*1.2,100,.18,.40)+ripple(t,P,S1,3.2)+anch(t,u,S1)
def crest(t,P,a): x,y=P.T; T=N(t)[:,None]; q=ss((x-435)/150)*ss((520-y)/40)*a; return np.stack([q*2.*np.sin(2*np.pi*(5*T/C.T-x*.008)),q*(4.2*np.sin(2*np.pi*(5*T/C.T-x*.0085+y*.004))+2.2*np.sin(2*np.pi*(8*T/C.T-x*.013+y*.006)))],-1)
def body(t,u,P):
    x,y=P.T; o=stand(t,u,P); hw=ss((640-y)/130); h=C.per([(0,0),(1.8,0),(2.6,1.7),(4.4,1.7),(5.4,-1.2),(6.8,-1.),(7.6,0)],t,4)+C.key(u,(0,-13),(.40,-15),(.90,2.),(1.3,-.6),(1.7,0),(2.4,0),sm=1.6); o=o+turn(P,(395,575),h,hw)+crest(t,P,1.)+turn(P,(520,380),C.key(u,(0,14),(.4,16),(.9,-2),(1.3,1),(1.7,0),(2.4,0),sm=1.4),ss((x-430)/120)*ss((520-y)/40)*.8)
    tail=ss((x-560)/160)*ss((y-840)/40)*ss((1010-y)/40); return o+turn(P,(545,920),2.2*C.osc(t,2,.4)+C.key(u,(0,5),(.5,6),(.9,-5),(1.4,1),(1.8,0),(2.4,0),sm=1.5),tail)+turn(P,(404,462),5*C.osc(t,3,.2),near(P,(404,495),(16,30),.6))
# ---- backdrop
bird=np.maximum.reduce([P_(BODY,2),P_(WN,2),P_(WF,2)]); cy=np.clip((np.minimum(art[...,1],art[...,0])-art[...,2]*1.0-.06)*3.5,0,1)*(1-np.clip(G(np.float32(bird>.05),4)*1.6,0,1)); dif=np.clip(art-bg0-.02,0,1); streak=np.clip(G(np.float32(cy*(dif.max(2)>.07)>.25),2)*2,0,1); pale=np.clip((dif.min(2)-.02)*7,0,1)*P_([(130,780),(260,860),(420,1120),(560,1000),(700,1040),(992,1100),(992,1424),(200,1400)],30)*(1-np.clip(G(np.float32(bird>.05),4)*1.6,0,1))
bg0=match(bg0,art,1-np.clip(G(cv2.dilate(np.maximum(bird,streak),np.ones((19,19))),4),0,1),16.); bg=plate(art,bg0,np.maximum(bird,np.maximum(streak,np.float32(pale>.2))),10,6)
REED=[((40,1240),(60,700),(150,560)),((960,1150),(940,760),(80,330))]
def reeds(t,u,P):
    x,y=P.T; T=N(t)[:,None]; a=np.interp(y,[480,600,900,1180,1230],[1.,1.,.55,.05,0])*ss((y-440)/60); l=ss((250-x)/90); r=ss((x-760)/90)*ss((y-560)/60); g=(1.+(0 if u is None else np.atleast_1d(C.key(u,(0,0),(.7,.2),(1.0,2.6),(1.5,1.),(2.2,0),(2.4,0),sm=1.4))[:,None])); o=np.zeros((len(t),len(P),2))
    o[...,0]=(a*l+a*r)*(6.5*np.sin(2*np.pi*(2*T/C.T-x*.0035-y*.0006))+3.*np.sin(2*np.pi*(5*T/C.T-x*.011)))*g; w=np.interp(y,[1100,1150,1300,1424],[0,.5,1,.6])*ss((y-1100)/40); o[...,0]+=w*4.*np.sin(2*np.pi*(3*T/C.T+y*.013+x*.003)); o[...,1]+=w*2.6*np.sin(2*np.pi*(4*T/C.T-y*.016+x*.006)); e=np.minimum(ss(x/75),ss((992-x)/75)); o*=e[None,:,None]; o[...,1]*=ss((1440-y)/50); return o
C.layer('bg',rgba(bg,np.ones(sh)),relief(3.2,[(100,150,7.),(700,150,7.),(500,500,5.),(80,700,2.),(950,800,2.),(480,1180,2.),(480,1320,.2),(100,1180,-.8),(220,1250,-1.),(480,1424,-1.4),(900,1400,-1.2)],lo=-1.6,hi=7.),k=K,net=62,mesh=30,atlas='rear',move=reeds)
# ---- far wing, body, near wing
fw,Ff=matte(art,[WF],7); cov=np.clip(G(cv2.dilate(np.maximum(P_(BODY)*(Y<540),P_(WN)),np.ones((31,31))),4)*1.2,0,1); Ff=np.where((cov>.03)[...,None],spread(Ff,(fw>.97)&(cov<.01),(3,6,12,24,48,96,200)),Ff); fa=np.maximum(fw*(1-cov),P_(WF,2)*np.float32(cov>.0)*np.clip(cov*4,0,1))
good=np.float32((fw>.97)&(cov<.01)); c0=(470.,305.); src=None; got=np.zeros(sh,bool); Rf=Ff.copy()      # behind the crest the feathers simply run on towards their root (picked up further out along the same ray)
for k_ in np.arange(1.03,3.2,.03):
    mx,my=np.float32((c0[0]+(X-c0[0])*k_)*K),np.float32((c0[1]+(Y-c0[1])*k_)*K); g_=(cv2.remap(good,mx,my,cv2.INTER_LINEAR)>.99)&~got&(cov>.004)
    if g_.any(): Rf[g_]=cv2.remap(art,mx,my,cv2.INTER_CUBIC)[g_]; got|=g_
q_=np.clip(G(np.float32(got),1.5),0,1)[...,None]*np.clip(cov*6,0,1)[...,None]; Ff=Ff*np.where(cov>.03,.55,1.)[...,None]*(1-q_)+Rf*(1-.22*np.clip(cov,0,1)[...,None])*q_
C.layer('fwing',rgba(Ff,fa),relief(1.0,[(720,90,1.9),(480,500,.7),(620,280,1.3)],lo=.5,hi=2.),k=K,net=48,mesh=24,atlas='main',move=fwing)
inw=np.clip(G(np.maximum(P_(WN),cv2.dilate(P_(WN),np.ones((35,35)))*(Y<560)*(X>495)),4)*1.15,0,1)[...,None]; tex=art*(1-inw)+nw*inw; ba,Fb=matte(tex,[BODY],6)
nd=np.abs(nw-bg0).max(2); own=np.clip((nd-.10)/.14,0,1); cz=inw[...,0]*(Y<545)*(X>470); ba=ba*(1-cz)+np.minimum(ba,own)*cz      # gaps between the crest feathers show the sky behind them, not a painted-in patch
C.layer('body',rgba(np.where((cz>.5)[...,None],nw,Fb),ba),relief(0.,[(330,700,-.8),(370,400,-.4),(470,340,0),(580,300,.3),(700,930,.7),(476,1200,0)],lo=-.9,hi=.9),k=K,net=48,mesh=20,move=body)
C.track('lid',lambda t,u: np.clip(C.per([(0,0),(3.0,0),(3.09,1),(3.16,1),(3.32,0),(6.55,0),(6.63,1),(6.69,1),(6.84,0)],t,.3)+C.key(u,(0,1),(.35,1),(.62,0),(2.4,0),sm=.5),0,1)); C.layer('lid',rgba(shut,near(np.stack([X.ravel(),Y.ravel()],1),(389,392),(19,15),.6).reshape(sh)),-.45,k=K,mode='blend',atlas='fx',track='lid',net=30,mesh=14,move=body)
# the painting ends at the right edge, the feathers must not: mirror them past the edge along their own direction and let them end in points
EX=300; ka=np.zeros((sh[0],sh[1]+int(EX*K),4),np.float32); wa,Fw=matte(art,[WN],7); ka[:,:sh[1],:3]=Fw; ka[:,:sh[1],3]=wa; yy,xx=np.mgrid[0:ka.shape[0],0:ka.shape[1]].astype(np.float32)/K; dx,dy=xx-S0[0],yy-S0[1]; r_=np.hypot(dx,dy); th=np.arctan2(dy,dx); re=(985-S0[0])/np.maximum(np.cos(th),.2); q=2*re-r_; sx,sy=S0[0]+q*np.cos(th),S0[1]+q*np.sin(th); m=cv2.remap(ka[:,:sh[1]].copy(),np.float32(sx*K),np.float32(sy*K),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
y9=S0[1]+(985-S0[0])*np.tan(np.clip(th,-1.2,1.2)); tip=np.interp(y9,[105,150,200,215,255,268,300,320,345,360,378,398,425,430],[10,170,150,30,190,40,170,40,160,30,120,100,10,0]); over=xx>985; m[...,3]*=np.clip((tip-(r_-re))/14,0,1); b=np.clip((xx-983)/3,0,1)[...,None]; ka=ka*(1-b)+m*b
C.layer('nwing',ka,relief(-.7,[(480,640,-.7),(600,400,-1.),(760,250,-1.1),(960,200,-.4),(900,500,-.6),(800,800,-1.2),(600,820,-1.4)],lo=-1.5,hi=-.3),k=K,net=48,mesh=22,move=nwing)
# ---- magic
C.track('mag',lambda t,u: (.80+.18*C.osc(t,2,.1)+.08*C.osc(t,5,.4))*(1. if u is None else ss(u,.66,.95))+C.key(u,(0,0),(.66,0),(.92,.7),(1.3,.35),(1.9,0),(2.4,0),sm=.8))
mg=np.maximum(streak,pale*.8); D=np.clip(art-bg,0,1)*mg[...,None]
def lift(t,u,P): x,y=P.T; T=N(t)[:,None]; o=np.stack([5*np.sin(2*np.pi*(T/C.T+y*.0022)),7*np.sin(2*np.pi*(2*T/C.T+x*.0028+y*.001))],-1); return o+swell(P,(478,1290),C.key(u,(0,-.45),(.66,-.45),(.95,.10),(1.35,-.02),(1.8,0),(2.4,0),sm=.9),np.ones(len(P)))
C.layer('magic',rgba(D*1.1,np.clip(mg,0,1)),-1.0,k=K,mode='add',track='mag',net=80,mesh=40,move=lift)
cc=(.16,.88,.95)
C.particles('rise',tex='spark',at=(470,1120),z=-1.2,after='magic',track='mag',max=90,rate=13.,life=(1.2,2.6),size=(.08,.24),vx=(-.9,1.2),vy=(.5,2.),box=(9,4.5,2.5),fade=(.15,.6),color=cc,alpha=.9,noise=.7)
C.particles('glow',tex='glow',at=(480,1240),z=-.8,after='magic',track='mag',max=50,rate=8.,life=(1.5,3.),size=(.05,.13),vx=(-.6,.6),vy=(.3,1.4),box=(11,2.4,2.),fade=(.2,.6),color=(.35,.95,.95),alpha=.9,noise=.8)
C.track('gust',lambda t,u: 0*N(t) if u is None else C.key(u,(0,0),(.70,0),(.82,1),(1.0,.6),(1.15,0),(2.4,0),sm=.4))
C.particles('burst',tex='spark',at=(480,1000),z=-1.4,after='magic',track='gust',max=90,rate=230.,life=(.6,1.6),size=(.10,.34),vx=(-5,5),vy=(-1.5,6),shape='ball',radius=2.5,fade=(.05,.45),color=cc,alpha=1.,noise=.6)
C.particles('down',tex='flake',mode='blend',at=(620,520),z=-1.6,after='magic',max=20,rate=1.7,life=(4,6),size=(.10,.22),vx=(-.6,.2),vy=(-.75,-.3),box=(9,8,2),fade=(.1,.7),color=(.93,.88,.74),alpha=.85,tx=4,ty=4,tumble=True,noise=.5)
C.particles('mist',tex='fog',mode='blend',at=(520,1110),z=1.6,after='bg',max=20,rate=2.4,life=(6,8),size=(4,7),vx=(-.25,.35),vy=(0,.1),box=(13,1.6,1),fade=(.35,.6),color=(.50,.66,.64),alpha=.20,tx=2,ty=2,spin=6.)
card=C
