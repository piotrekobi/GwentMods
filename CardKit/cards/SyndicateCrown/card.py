"""Syndicate Crown (3378). A scarred fist rises and lifts a gold coin into the shaft of light; the coin lights up. Then hand and coin turn slowly together, as one piece, and the light slides over the gold."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(3378,8.,2.4); K=1.5; art,bg0=rd('art'),rd('bg_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); CC=(533.,440.); CR=156.
HAND=[(400,497),(412,478),(432,467),(462,466),(500,477),(545,491),(590,508),(630,530),(665,552),(688,578),(693,610),(691,650),(688,680),(712,690),(735,725),(750,770),(765,825),(785,860),(797,890),(799,930),(805,975),(825,1000),(836,1035),(836,1100),(834,1160),(825,1200),(790,1250),(740,1288),(700,1299),(668,1298),(666,1350),(660,1450),(285,1450),(272,1400),(255,1300),(240,1220),(218,1120),(205,1020),(195,940),(182,860),(178,800),(195,770),(222,740),(250,695),(290,640),(325,585),(360,545)]
q0=cv2.imread('src/coin.png').astype(np.float32)/255 if os.path.exists('src/coin.png') else rd('coin')
a,Fh=matte(art,[HAND],6); hm=P_(HAND)
# ---- coin: the painted face, the part behind the finger from a second painting of it
S=700; m=S/2/170.; F=np.array([[1/m*K,0,(CC[0]-S/2/m)*K],[0,1/m*K,(CC[1]-S/2/m)*K]]); pc=cv2.warpAffine(art,F,(S,S),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP); hc=cv2.warpAffine(cv2.dilate(np.maximum(hm,P_(HAND,0)),np.ones((9,9))),F,(S,S),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
sc=(246./2048*700)/1; ac=np.float32(q0[...,0]-np.maximum(q0[...,1],q0[...,2])<.25); ys,xs=np.where(ac>.5); c=((xs.min()+xs.max())/2,(ys.min()+ys.max())/2); R=(xs.max()-xs.min()+ys.max()-ys.min())/4; g=R/(CR*m); M=np.array([[g,0,c[0]-g*S/2],[0,g,c[1]-g*S/2]]); ai=cv2.warpAffine(G(q0,1.2),M,(S,S),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP)
yy,xx=np.mgrid[0:S,0:S].astype(np.float32); rr=np.hypot(xx-S/2,yy-S/2)/(CR*m); vis=(rr<.97)*(1-np.clip(hc,0,1)); ai=match(ai,pc,cv2.erode(np.float32(vis>.5),np.ones((9,9))),60); sd=lambda a:(a-G(a,25)); k_=np.std(sd(pc)[vis>.5])/np.std(sd(ai)[vis>.5]); ai=np.clip(G(ai,25)+sd(ai)*min(k_,1.3),0,1); w=G(cv2.erode(np.float32(hc<.02),np.ones((19,19))),6)[...,None]; ct=pc*w+ai*(1-w); ct=np.where((rr>.985)[...,None],spread(ct,rr<.98,(1.5,3,6)),ct); ca=np.clip((1.0-rr)*CR*m/1.6+.5,0,1)
# ---- movement: the fist comes up from below; then a slow breath, and the coin turns between finger and thumb
def low(u): return C.key(u,(0,1.),(.18,.93),(.50,.52),(.85,.13),(1.1,-.010),(1.4,.004),(1.7,0),(2.4,0),sm=1.6)
def lift(t,u): l=np.asarray(low(u)); return dict(dy=430*l+4.*C.osc(t,1,.1)+1.2*C.osc(t,3,.3),dx=-70*l+2.6*C.osc(t,1,.4),r=-15*l+.7*C.osc(t,1,.25)+.25*C.osc(t,3))
roll=lambda t,u: C.per([(0,0),(1.0,0),(2.3,1.),(3.6,.9),(5.0,-.9),(6.4,-.8),(7.6,0)],t,4)+C.key(u,(0,.9),(.8,.7),(1.4,-.45),(1.9,0),(2.4,0),sm=2)
HZ=relief(-.2,[(450,470,.0),(600,560,-.5),(690,620,-.1),(470,690,.3),(650,740,-.9),(760,820,-.3),(660,880,-1.1),(650,1040,-1.3),(820,1080,-.3),(330,780,-.7),(220,800,.5),(210,1000,.5),(380,1250,-.9),(740,1230,.5),(260,1420,0),(640,1400,-.3)],lo=-1.4,hi=.7)
TURN=8.5; AX=500.      # the whole forearm turns around its own axis
def arm(t,u,P): q=lift(t,u); return turn(P,(470,1500),q['r']-.9*roll(t,u))+shift(q['dx'],q['dy'],np.ones(len(P)))
def hand(t,u,P):
    x,y=P.T; o=arm(t,u,P); f=roll(t,u); b=C.osc(t,2,.15); return sum3(yaw(P,HZ(P),AX,TURN*f,ss((1500-y)/500),z0=.55),o,shift(1.6*b,-1.4*b,near(P,(620,760),(200,90),.7))+shift(1.2*b,1.6*C.osc(t,2,.35),near(P,(660,1060),(200,130),.7)))
def coin(t,u):
    o=arm(t,u,np.array([CC]))[:,0]; f=roll(t,u); y_=yaw(np.array([CC]),np.array([.55]),AX,TURN*f,z0=.55)[:,0]; return dict(dx=o[:,0]+y_[:,0],dy=o[:,1],dz=y_[:,2],ry=-TURN*f,rz=lift(t,u)['r']-.9*f)
bgc=plate(art,bg0,np.maximum(a,P_([(CC[0]+165*np.cos(i/20*np.pi),CC[1]+165*np.sin(i/20*np.pi)) for i in range(40)])),70,28); row=G(np.repeat(bgc[int(1060*K):int(1120*K)].mean(0,keepdims=True),sh[0],0),30)*(1-.35*ss((Y-1120)/300))[...,None]; q_=ss((Y-1060)/90)[...,None]; bgc=bgc*(1-q_)+(row+(bgc-G(bgc,12))*.4)*q_; C.layer('bg',rgba(bgc,np.ones(sh)),relief(5.),k=K,net=300,mesh=100,atlas='rear')
beam=np.exp(-((X-560)/(150+.16*Y))**2)*(1-ss((Y-150)/900)); C.track('beam',lambda t,u: .20+.10*C.osc(t,1,.2)+.05*C.osc(t,3,.5)+.35*(1-0 if False else 0)+C.key(u,(0,-.12),(.8,0),(1.15,.5),(1.7,.1),(2.3,0),(2.4,0))); C.layer('beam',np.dstack([np.ones(sh)*.62,np.ones(sh)*.60,np.ones(sh)*.45,beam*.8]).astype(np.float32),4.,k=K,mode='add',track='beam',mesh=120,net=300,res=.4,move=lambda t,u,P: shift(14*C.osc(t,1,.3),0*N(t),np.ones(len(P))))
def disc(n,rad,tint,trk,z,f,off=(0,0),col=(1,1,1)):
    q=np.zeros((300,300,4),np.float32); y_,x_=np.mgrid[0:300,0:300]; d=np.hypot(x_-150,y_-150)/150; q[...,:3]=col; q[...,3]=f(d)*np.clip((1-d)*3,0,1); C.layer(n,q,z,at=(CC[0]-rad,CC[1]-rad),k=150/rad,mode='add',track=trk,tint=tint,mesh=rad/2,pivot=CC,pose=lambda t,u: (lambda c_: dict(dx=c_['dx']+off[0],dy=c_['dy']+off[1]))(coin(t,u)))
light=lambda u: 1. if u is None else .12+.88*ss(1-np.asarray(low(u)),.55,1.)
C.track('halo',lambda t,u: (.80+.14*C.osc(t,2,.1)+.06*C.osc(t,5,.3))*light(u)+C.key(u,(0,0),(.9,0),(1.12,.75),(1.7,.1),(2.3,0),(2.4,0))); disc('halo',330,(.80,.95,.92),'halo',.9,lambda d: .62*np.exp(-(np.maximum(d-.44,0)/.13)**2)*(1.)+.20*np.exp(-(np.maximum(d-.44,0)/.34)**2),(0,-14))
C.layer('coin',rgba(ct,ca),.55,at=(CC[0]-S/2/m,CC[1]-S/2/m),k=m,mesh=34,pivot=CC,pose=coin)
# coin in the shade before it reaches the light; bright relief when it does; a sweep of light when it turns
C.track('shade',lambda t,u: np.clip(1-light(u)*np.ones(len(t)),0,1)*.75); C.layer('cshade',rgba(np.ones((S,S,3))*np.array([.10,.08,.05]),ca),.53,at=(CC[0]-S/2/m,CC[1]-S/2/m),k=m,mode='blend',track='shade',mesh=80,pivot=CC,pose=coin,res=.4)
hot=np.clip((ct.max(2)-.52)/.35,0,1)
for i,(cx) in enumerate((-.55,-.05,.5)):
    b=np.exp(-(((xx-S/2)/(CR*m)*.92+(yy-S/2)/(CR*m)*.38-cx)/.26)**2); C.track(f'gl{i}',lambda t,u,i=i: np.exp(-((roll(t,u)+(.75-.75*i))/.32)**2)*.62*light(u)+C.key(u,(0,0),(.95+.12*i,0),(1.08+.12*i,.8),(1.3+.12*i,0),(2.4,0),sm=.6)); C.layer(f'glint{i}',np.dstack([np.ones((S,S))*.62,np.ones((S,S))*.90,np.ones((S,S)),b*(.25+.75*hot)*ca]).astype(np.float32),.5,at=(CC[0]-S/2/m,CC[1]-S/2/m),k=m,mode='add',track=f'gl{i}',mesh=80,pivot=CC,pose=coin,res=.7)
C.layer('hand',rgba(Fh,a),HZ,k=K,net=52,mesh=24,move=hand)
C.track('hsh',lambda t,u: np.clip(1-light(u)*np.ones(len(t)),0,1)*.42); C.layer('hshade',rgba(np.ones(sh+(3,))*np.array([.09,.07,.04]),a),lambda p: HZ(p)-.02,k=K,mode='blend',track='hsh',like='hand',mesh=60,res=.4)
rim=np.clip(a-G(np.roll(a,int(9*K),0),5),0,1)*ss((900-Y)/500); C.track('rim',lambda t,u: (.25+.12*C.osc(t,2,.1))*light(u)+C.key(u,(0,0),(.9,0),(1.15,.35),(1.8,0),(2.4,0))); C.layer('rim',np.dstack([np.ones(sh)*.9,np.ones(sh),np.ones(sh)*.86,rim*.6]).astype(np.float32),lambda p: HZ(p)-.03,k=K,mode='add',track='rim',like='hand',mesh=40,res=.7)
# ---- dust in the light
C.particles('dust',tex='glow',at=(560,330),z=1.5,after='halo',max=80,rate=12.,life=(5,8),size=(.03,.11),vx=(-.16,.16),vy=(-.22,.10),box=(5.5,8,3),fade=(.3,.6),color=(.72,.95,.95),alpha=.8,noise=.25)
C.particles('near',tex='glow',at=(520,650),z=-2.4,after='rim',max=26,rate=3.6,life=(5,8),size=(.05,.13),vx=(-.2,.2),vy=(-.2,.12),box=(12,13,2),fade=(.3,.6),color=(.65,.85,.88),alpha=.45,noise=.3)
C.particles('haze',tex='fog',at=(560,300),z=3.,after='beam',max=14,rate=1.7,life=(6,8),size=(5,8),vx=(-.25,.25),vy=(-.12,.1),box=(8,9,1),fade=(.35,.6),color=(.20,.32,.33),alpha=.16,tx=2,ty=2,spin=6.)
C.track('star',lambda t,u: np.exp(-((roll(t,u)-.35)/.10)**2)*0+C.key(u,(0,0),(1.0,0),(1.14,1),(1.35,.3),(1.6,0),(2.4,0),sm=.5))
C.track('twk',lambda t,u: C.key(u,(0,-1),(.95,-1),(1.1,0),(2.4,0),sm=.5)+1.+0*N(t)); C.particles('twinkle',tex='spark',at=(500,330),z=.3,after='glint2',track='twk',max=8,rate=1.5,life=(.4,.8),size=(.6,1.5),vx=(0,0),vy=(0,0),box=(2.2,1.2,.1),fade=(.35,.6),color=(1.,.95,.70),alpha=.8,spin=40.)
card=C
