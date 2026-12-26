"""Savolla's Frightener (1970). A closed eye in the dark mist snaps open; the creature charges in, stabs its leg down and roars. Then it breathes, blinks and looks around, clacks its jaws, rears back and strikes again."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
T_=10.; TI=2.6; C=Card(1970,T_,TI); K=1.5; art,bg,lid=rd('art'),rd('bg_1'),rd('lid'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); O=np.ones(sh)
BODY=[(-20,-20),(522,-20),(535,30),(556,22),(576,52),(590,95),(602,72),(620,105),(634,136),(690,142),(718,110),(736,50),(766,80),(786,130),(796,200),(801,280),(815,265),(826,204),(841,240),(859,310),(863,360),(857,400),(867,440),(882,500),(893,560),(895,640),(891,700),(881,745),(877,800),(866,860),(852,882),(842,915),(826,955),(790,990),(756,1003),(785,965),(799,930),(795,905),(770,935),(728,950),(760,915),(783,890),(750,880),(700,884),(652,900),(632,922),(660,944),(674,970),(640,966),(570,936),(535,900),(525,870),(540,830),(535,790),(524,760),(500,722),(460,684),(430,640),(402,600),(380,560),(345,540),(300,512),(210,500),(100,405),(50,395),(-20,412)]
HORN=[(470,430),(410,440),(352,518),(316,570),(287,630),(269,700),(263,765),(270,825),(293,866),(340,895),(400,917),(460,920),(512,905),(460,895),(400,872),(362,838),(342,800),(336,755),(343,705),(364,652),(400,592),(480,520),(500,470)]
FTUSK=[(462,684),(436,740),(424,800),(424,862),(436,905),(460,935),(510,965),(560,982),(602,985),(560,962),(510,930),(482,890),(478,830),(498,755),(505,725)]
NLEG=[(-20,400),(8,415),(30,460),(48,520),(50,570),(38,628),(100,605),(170,560),(220,542),(270,545),(310,580),(322,640),(338,690),(331,740),(322,772),(290,830),(270,890),(246,980),(232,1050),(223,1110),(221,1190),(206,1250),(170,1310),(132,1370),(105,1440),(-20,1440)]
FLEG=[(180,1008),(300,1010),(400,1015),(480,1008),(545,1002),(610,1020),(640,1060),(651,1110),(646,1170),(626,1210),(613,1290),(597,1350),(586,1440),(465,1440),(490,1370),(505,1290),(500,1190),(480,1165),(440,1165),(380,1190),(300,1215),(235,1225),(180,1228)]
MR=[(776,884),(800,868),(850,862),(872,880),(862,925),(832,965),(792,1000),(742,1016),(772,968),(790,936)]; MI=[(712,962),(722,938),(756,908),(778,884),(797,890),(796,908),(772,945),(730,962)]      # the three jaw hooks
ML=[(560,880),(640,888),(664,896),(648,918),(676,940),(692,975),(640,978),(585,950),(556,926)]
# ---- timing: in the loop it rears back at 3.6-4.8, strikes at 5.05, roars until 6.3
HIT=1.04; EV=5.05
def come(u): return C.key(u,(0,1),(.40,.95),(.66,.60),(HIT-.04,.03),(1.2,0),(2.6,0),sm=1.3)      # how far it is still back in the mist
def lunge(t,u): return C.per([(0,0),(3.3,0),(4.45,-1),(4.82,-1.08),(5.08,1.18),(5.4,.98),(6.2,.86),(7.3,0)],t,1.2)+C.key(u,(0,-.2),(.45,-.35),(.84,-1.05),(HIT+.06,1.3),(1.4,1.0),(1.72,.85),(2.3,0),(2.6,0),sm=1.2)
def roar(t,u): return C.per([(0,0),(4.92,0),(5.1,1),(5.95,.85),(6.4,0)],t,1.)+C.key(u,(0,0),(HIT-.1,0),(HIT+.08,1.),(1.62,.85),(2.0,0),(2.6,0),sm=1.)
def clack(t,u): return C.per([(0,0),(2.1,0),(2.36,.55),(2.48,-.28),(2.62,.35),(2.8,.40),(2.90,-.25),(3.1,0),(4.0,.12),(4.8,.25),(5.08,0),(6.5,0),(6.62,-.3),(6.9,0),(8.5,0),(8.78,.5),(8.90,-.28),(9.15,0)],t,.6)
def jaw(t,u): r=roar(t,u); return clack(t,u)+r*(1+.10*C.osc(t,110,0.)+.07*C.osc(t,70,.3))      # how wide the jaws are open; they tremble while it roars
def lift(t,u): return C.per([(0,0),(3.5,0),(4.4,.85),(4.82,1.),(5.02,0)],t,.8)+C.key(u,(0,0),(.35,.2),(.72,1.),(HIT-.16,.8),(HIT,0),(2.6,0),sm=.8)
def flift(t,u): return C.per([(0,0),(7.3,0),(7.7,1),(7.95,.6),(8.05,0)],t,.8)+C.key(u,(0,0),(.35,0),(.6,1),(.80,.1),(.86,0),(2.6,0),sm=.8)
def shut(t,u): return np.clip(C.per([(0,0),(1.42,0),(1.52,1),(1.58,1),(1.76,0),(4.0,0),(4.5,.38),(4.85,.42),(5.0,0),(7.92,0),(8.02,1),(8.08,1),(8.28,0)],t,.5)+C.key(u,(0,1),(.20,1),(.27,.86),(.40,0),(2.6,0),sm=.5),0,1)      # eyelids
look=lambda t,u: (C.per([(0,0),(.75,0),(.85,1),(1.9,1),(2.0,-1),(3.2,-1),(3.32,.3),(4.9,.3),(5.05,.1),(6.8,.1),(6.9,-.9),(8.4,-.9),(8.5,.5),(9.4,.5),(9.5,0)],t,.9)+C.key(u,(0,-.6),(.6,-.5),(.7,0),(2.6,0),sm=.8), C.per([(0,0),(.75,0),(.85,-.5),(1.9,-.5),(2.0,.4),(3.2,.4),(3.32,0),(6.8,0),(6.9,.6),(8.4,.6),(8.5,-.3),(9.4,-.3),(9.5,0)],t,.9))
br=lambda t: C.osc(t,3,.05); sway=lambda t,u: C.per([(0,0),(1.2,.7),(2.3,-.5),(3.4,-.6),(5.0,0),(7.4,0),(8.4,.9),(9.4,.3)],t,8)
# ---- how it moves. The head turns in real depth; everything on it follows headmove()
HZ=relief(.2,[(708,470,-1.1),(840,600,-.5),(620,900,-.6),(800,960,-.7),(300,250,.4),(0,200,.9),(500,300,-.2),(745,60,-.4),(480,600,-.1)],lo=-1.2,hi=1.); HP=np.array([360.,260.])
hdw=lambda P: ss((P[:,0]-330)/260)*ss((P[:,1]+260)/420)
def headang(t,u): return 1.9*sway(t,u)-.7*br(t)-(5.*np.maximum(lunge(t,u),0)+6.5*np.minimum(lunge(t,u),0))+roar(t,u)*(.5*C.osc(t,90,.2)+.4*C.osc(t,130,.5))
def headmove(t,u,P,Q=None):
    """full movement of the head for points P (or for their moved places Q), with depth"""
    Q=np.broadcast_to(P,(len(N(t)),)+P.shape) if Q is None else Q; L=np.atleast_1d(np.asarray(lunge(t,u),float)); a=np.radians(headang(t,u))[:,None]; s=(1+.055*np.maximum(L,0)+.02*np.minimum(L,0))[:,None]; d=(Q-HP)*s[...,None]; x=d[...,0]*np.cos(a)-d[...,1]*np.sin(a); y=d[...,0]*np.sin(a)+d[...,1]*np.cos(a)
    o=np.stack([x,y],-1)+HP-P[None]+shift(np.where(L>0,-10*L,24*L)+2.5*sway(t,u),14*L+4.*br(t),np.ones(len(P))); return sum3(yaw(P,HZ(P),640,4.2*sway(t,u)+3.*look(t,u)[0]*.5-3.5*L),o)
def base(t,u,P): c=come(u); return shift(-330*c,-40*c,np.ones(len(P)))
def body(t,u,P):
    x,y=P.T; o=sum3(headmove(t,u,P)*hdw(P)[None,:,None],base(t,u,P)); L=np.atleast_1d(np.asarray(lunge(t,u),float)); r=np.atleast_1d(np.asarray(roar(t,u),float)); g=shift(9*L,-10*L-3*br(t),(1-hdw(P))*ss((x+30)/200)*ss((y+30)/160))+swell(P,(170,210),.020*br(t)-.02*np.minimum(L,0),near(P,(180,220),(420,420)))
    T=N(t)[:,None]; w=near(P,(280,440),(300,110))*.9+near(P,(600,70),(140,130))*.7+near(P,(80,330),(170,150))*.6; am=(1+1.6*r)[:,None]; q=g.copy(); q[...,1]+=(np.sin(2*np.pi*(6*T/C.T-x*.01))*3.2+np.sin(2*np.pi*(11*T/C.T-x*.017))*1.8)*w*am; q[...,0]+=np.sin(2*np.pi*(7*T/C.T-y*.012))*2.2*w*am
    q+=turn(P,(690,150),-7*np.maximum(r,0)-1.2*br(t),near(P,(745,70),(110,110),.6))+turn(P,(835,300),6*np.maximum(r,0),near(P,(832,215),(70,90),.6)); return sum3(o,q)
def part(piv,deg,w=None):
    """something hinged on the head: turns by deg around piv and goes with the head"""
    piv=np.array([piv],float); hw=float(hdw(piv)[0])
    def mv(t,u,P):
        g=np.ones(len(P)) if w is None else w(P); Q=P[None]+turn(P,piv[0],deg(t,u),g); return sum3(headmove(t,u,P,Q),base(t,u,P)) if hw>.97 else sum3(turn(P,piv[0],hw*headang(t,u)),Q-P[None],np.repeat(body(t,u,piv),len(P),1))
    return mv
horn=part((450,470),lambda t,u: -7.*jaw(t,u)-1.*lunge(t,u)); ftusk=part((485,690),lambda t,u: 9.*jaw(t,u)+1.5*lunge(t,u))
mr=part((822,884),lambda t,u: -25*jaw(t,u),lambda P: ss((P[:,1]-868)/50)); mi=part((788,888),lambda t,u: -13*jaw(t,u),lambda P: ss((800-P[:,0])/40)); ml=part((585,898),lambda t,u: 21*jaw(t,u),lambda P: ss((P[:,0]-572)/62))
def nleg(t,u,P):
    c=come(u); l=lift(t,u); L=lunge(t,u); w=ss((1424-P[:,1])/900)*.55+.45; up=ss((1430-P[:,1])/330); r=ss(P[:,0]/150); return shift(-330*c-20*l,0,np.ones(len(P)))+shift(7*L+2*sway(t,u),-3*br(t),w*r)+shift(0,-40*c-62*l+7*np.maximum(L,0),up)+turn(P,(250,600),6.5*l-1.5*L+.6*br(t),r)
def fleg(t,u,P):
    c=come(u); s=flift(t,u); up=ss((1430-P[:,1])/330); return shift(-290*c,0,np.ones(len(P)))+shift(0,-22*c-44*s-3*br(t),up)+turn(P,(100,1100),-3.4*s-1.2*lunge(t,u)+.5*C.osc(t,2,.3),up)
# ---- light: the glowing mist, rays behind the head, strands of magic that flare when it strikes
def flare(t,u): return C.per([(0,0),(4.98,0),(5.06,1),(5.3,.55),(6.2,.35),(6.9,0)],t,.6)+C.key(u,(0,0),(.22,0),(.34,.35),(.6,.05),(HIT-.03,.05),(HIT+.04,1.),(HIT+.3,.5),(1.7,.3),(2.2,0),(2.6,0),sm=.6)
def dark(u): return C.key(u,(0,1),(.25,.95),(HIT-.1,.45),(HIT+.06,0),(2.6,0),sm=1.5)
spot=G(P_([(845,1255),(1010,1255),(1010,1440),(845,1440)]),14)[...,None]; bg=bg*(1-spot)+G(spread(bg,spot[...,0]<.02,(12,24,48,96,200)),26)*spot; soft=G(bg,60); st=np.clip(G(bg,1.2)-G(bg,24)-.02,0,1); st=st.max(2)*(1-np.clip(P_([(860,1280),(1000,1280),(1000,1440),(860,1440)],20),0,1))

C.layer('bg',rgba(bg*(1-.25*np.clip(st*6,0,1)[...,None]),np.ones(sh)),relief(5.),k=K,net=170,mesh=60,atlas='rear',move=lambda t,u,P: np.stack([20*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,1]/900)),17*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,0]/800+.3))],-1)*(np.minimum(np.minimum(P[:,0]+60,1050-P[:,0])/160,np.minimum(P[:,1]+60,1480-P[:,1])/160).clip(0,1))[None,:,None])
yr,xr=np.mgrid[0:700,0:700].astype(np.float32); ar=np.arctan2(yr-350,xr-350); rr=np.hypot(xr-350,yr-350)/350; ry=sum(a*np.cos(k_*ar+p) for k_,a,p in((5,.5,.3),(9,.6,1.9),(14,.5,4.),(23,.4,.7),(37,.25,2.6))); ry=np.clip(ry*.55+.25,0,1)*np.clip(1-rr,0,1)**1.3*ss((rr-.05)/.25)
for i,(k_,ph,a_) in enumerate(((1,.1,1.),(2,.55,.7))): C.track(f'ray{i}',lambda t,u,ph=ph,a_=a_,k_=k_: a_*np.clip((.34+.12*C.osc(t,3,ph)+.32*flare(t,u))*(1-.8*dark(u)),0,1.2)); C.layer(f'ray{i}',np.dstack([np.ones((700,700))]*3+[ry[:, ::-1] if i else ry]).astype(np.float32),3.6-.3*i,at=(740-980,900-980),k=700/1960,mode='add',track=f'ray{i}',tint=(.28,.74,.92),mesh=160,pivot=(740,900),pose=lambda t,u,k_=k_,ph=ph: dict(rz=(9 if k_==1 else -7)*C.osc(t,k_,ph)))
web=np.dstack([np.ones(sh)*1.,np.ones(sh)*.92,np.ones(sh)*.45,np.clip(st*3.2,0,1)]).astype(np.float32)
wflow=lambda a,ph: lambda t,u,P: np.stack([a*np.sin(2*np.pi*(N(t)[:,None]/C.T+ph+P[:,1]/700))+a*.35*np.sin(2*np.pi*(4*N(t)[:,None]/C.T+P[:,1]/330)),a*.8*np.sin(2*np.pi*(2*N(t)[:,None]/C.T+ph*2+P[:,0]/600))],-1)
C.track('weba',lambda t,u: np.clip((.46+.30*C.osc(t,3,.1)+.12*C.osc(t,7,.3)+.45*flare(t,u))*(1-.7*dark(u)),0,1.4)); C.track('webb',lambda t,u: np.clip((.34-.22*C.osc(t,3,.1)+.10*C.osc(t,8,.2)+.8*flare(t,u))*(1-.7*dark(u)),0,1.4))
C.layer('weba',web,4.4,k=K,mode='add',track='weba',net=130,mesh=60,move=wflow(38,0.),res=.6)
# ---- the creature
fl,Fl=matte(art,[FLEG],7); xm=int(250*K); Fl=np.where((fl>.9)[...,None],Fl,spread(Fl,fl>.9,(2,6,18,60))); src=(2*xm-1-np.arange(xm)); f2=Fl.copy(); f2[:,:xm]=Fl[:,src]*.94; a2=fl.copy(); a2[:,:xm]=fl[:,src]*(np.arange(sh[0])[:,None]/K<1262); C.layer('fleg',rgba(f2,a2),1.4,k=K,net=95,mesh=40,move=fleg)      # the thigh behind the near leg is its own mirror image: seen only while the near leg is lifted
ft,Ft=matte(art,[FTUSK],5); C.layer('ftusk',rgba(Ft,ft*ss((Y-672)/14)),1.0,k=K,net=60,mesh=25,move=ftusk)
bd,Fb=matte(art,[BODY],7); core=G(cv2.erode(P_(BODY),np.ones((11,11))),2.5); bd=np.maximum(bd,core); Fb=Fb*(1-core[...,None])+art*core[...,None]; bd=bd*(1-np.clip(P_([(300,500),(345,498),(420,505),(420,640),(290,640)],5)*P_(HORN,3)*1.3,0,1)); jaws=bd.copy(); cr=P_(MR,1.5)*ss((Y-893)/14); ci=P_(MI,1.5)*ss((786-X)/12); cl=P_(ML,1.5)*ss((X-598)/22)
C.layer('body',rgba(Fb,bd*(1-np.maximum(np.maximum(cr,ci),cl))),HZ,k=K,net=56,mesh=24,move=body)
C.layer('jaw_l',rgba(Fb,jaws*P_(ML,2)*ss((X-566)/22)*ss((Y-884)/12)),lambda p: HZ(p)-.03,k=K,net=34,mesh=14,move=ml); C.layer('jaw_i',rgba(Fb,jaws*P_(MI,1.5)),lambda p: HZ(p)-.02,k=K,net=34,mesh=14,move=mi); C.layer('jaw_r',rgba(Fb,jaws*P_(MR,2)*ss((Y-872)/12)),lambda p: HZ(p)-.04,k=K,net=34,mesh=14,move=mr)
# the eye: the ball rolls in its socket, two lids slide over it
EC=np.array([704.,472.]); ER=np.array([74.,92.]); EZ=lambda p: HZ(p)-.05; ed=np.hypot((X-EC[0])/ER[0],(Y-EC[1])/ER[1])
def ball(t,u,P): a,b_=look(t,u); w=near(P,EC,(78,96),.55); return sum3(headmove(t,u,P),base(t,u,P),shift(19*a+1.1*C.osc(t,17),13*b_+.8*C.osc(t,23,.4),w))
C.layer('ball',rgba(art,1-ss((ed-.90)/.09)),EZ,k=K,net=26,mesh=13,move=ball)
gl=np.zeros((400,400,4),np.float32); yy,xx=np.mgrid[0:400,0:400]; d=np.hypot(xx-200,yy-200)/200; gl[...,:3]=1; gl[...,3]=(.5*np.exp(-(d/.26)**4)+.35*np.exp(-(d/.50)**2))*np.clip((1-d)*3,0,1)
C.track('eye',lambda t,u: np.clip((.36+.12*C.osc(t,4,.2)+.05*C.osc(t,11)+.75*flare(t,u)+C.key(u,(0,0),(.24,.2),(.36,.9),(.7,.3),(1.,.1),(2.6,0),sm=.8))*(1-.97*shut(t,u)),0,1.5))
def epose(t,u): o=ball(t,u,np.array([[708.,470.]]))[:,0]; return dict(dx=o[:,0],dy=o[:,1],dz=o[:,2])
C.layer('eyeglow',gl,-1.3,at=(508,270),mode='add',track='eye',tint=(.18,.66,.90),mesh=100,pivot=(708,470),pose=epose)
nv=np.array([.73,-.68]); tv=np.array([.68,.73]); LC=np.array([700.,480.]); LR=np.array([88.,100.])
def lidmove(sg):
    def mv(t,u,P):
        d=P-LC; s_=(d@nv)*sg; q=d@tv; A_=(nv[0]/79)**2+(nv[1]/97)**2; e=(LC-EC)+q[:,None]*tv; B_=(e[:,0]*nv[0]/79**2+e[:,1]*nv[1]/97**2)*sg; C_=(e[:,0]/79)**2+(e[:,1]/97)**2-1; R=np.maximum((-B_+np.sqrt(np.maximum(B_**2-A_*C_,0)))/A_,2.); c=np.clip(N(shut(t,u)),0,1)[:,None]*np.ones((len(N(t)),1)); new=np.where(s_<R,R-(R-s_)*np.maximum(c,.03),s_); return sum3(headmove(t,u,P),base(t,u,P),((new-s_)*sg)[...,None]*nv)
    return mv
C.track('lids',lambda t,u: ss(shut(t,u)/.10)); crease=[(622,398),(652,424),(668,470),(692,506),(726,532),(752,556),(776,566)]; up_=P_(crease+[(900,566),(900,250),(560,250),(560,398)],1.2); ld=np.hypot((X-LC[0])/LR[0],(Y-LC[1])/LR[1]); la=1-ss((ld-.86)/.14)
C.layer('lid_l',rgba(lid,la*np.clip(1-up_+.0,0,1)),lambda p: HZ(p)-.09,k=K,net=24,mesh=12,move=lidmove(-1),mode='blend',track='lids'); C.layer('lid_u',rgba(lid,la*np.clip(G(up_,1.5)*1.6,0,1)),lambda p: HZ(p)-.11,k=K,net=24,mesh=12,move=lidmove(1),mode='blend',track='lids')
hr,Fh=matte(art,[HORN],5); cov=np.clip(G(cv2.dilate(P_(NLEG),np.ones((27,27))),4),0,1); Fh=np.where((cov>.05)[...,None],spread(Fh,(hr>.98)&(cov<.02)),Fh); C.layer('horn',rgba(Fh,np.maximum(hr*(1-cov),P_(HORN,1.2)*cov)*(1-ss((X-430)/60)*ss((500-Y)/40))),-.5,k=K,net=60,mesh=22,move=horn)
# light running over its outline
lum=art.max(2); rim=np.clip((G(lum,1.)-.42)/.4,0,1)*jaws*(1-np.maximum(np.maximum(cr,ci),cl))*(ed>1.15); C.track('rim',lambda t,u: np.clip((.16+.16*C.osc(t,3,.1)+.9*flare(t,u))*(1-dark(u)),0,1.3)); C.layer('rim',rgba(np.clip(Fb*1.15,0,1),rim),lambda p: HZ(p)-.02,k=K,mode='add',track='rim',like='body',mesh=48,res=.6)
th=np.zeros((300,300,4),np.float32); yy,xx=np.mgrid[0:300,0:300]; d=np.hypot((xx-150)/150,(yy-150)/150); th[...,:3]=1; th[...,3]=np.exp(-(d/.42)**2)*np.clip((1-d)*3,0,1); C.track('throat',lambda t,u: np.clip(roar(t,u)*(.50+.15*C.osc(t,60)),0,1.2)); C.layer('throat',th,-.2,at=(560,765),mode='add',track='throat',tint=(.35,.85,1.),mesh=100,pivot=(710,915),pose=epose,k=1.)
nl,Fn=matte(art,[NLEG],7); C.layer('nleg',rgba(Fn,nl),relief(-1.4),k=K,net=95,mesh=32,move=nleg)
wf=web[:, ::-1].copy(); wf[...,3]*=.12+.88*ss((Y-840)/200); C.layer('webb',wf,-2.2,k=K,mode='add',track='webb',net=130,mesh=60,move=wflow(46,.4),res=.6,tint=(.5,.80,1.))
C.track('gloom',lambda t,u: np.clip(.72*dark(u)+0*N(t),0,1)); C.layer('gloom',np.dstack([O*.09,O*.045,O*.02,O*(1-.75*np.exp(-(np.hypot(X-395,Y-430)/260)**2))]).astype(np.float32),-2.6,k=K,mode='blend',track='gloom',mesh=160,res=.3)
# ---- mist, sparks and slime
cy=(.30,.62,.80)
C.particles('mist_back',tex='fog',at=(500,800),z=3.,after='weba',max=36,rate=4.,life=(6,8),size=(5,9),vx=(-.7,.8),vy=(-.1,.6),box=(15,16,1),fade=(.35,.6),color=cy,alpha=.24,tx=2,ty=2,bright=1.,spin=10.)
C.particles('mist_front',tex='fog',at=(500,1300),z=-2.4,after='nleg',max=30,rate=3.6,life=(5,8),size=(4,7),vx=(-.8,.5),vy=(.05,.6),box=(13,3,.5),fade=(.35,.6),color=cy,alpha=.32,tx=2,ty=2,bright=1.,spin=10.)
C.particles('motes',tex='glow',at=(560,900),z=-1.8,after='webb',max=70,rate=10.,life=(4,7),size=(.05,.17),vx=(-.5,.4),vy=(.1,.9),box=(13,14,3),fade=(.3,.6),color=(.5,.85,1.),alpha=.8,noise=.7)
C.track('stab',lambda t,u: C.per([(0,0),(4.98,0),(5.03,1),(5.2,.4),(5.4,0),(7.98,0),(8.05,.45),(8.2,0)],t,.4)+C.key(u,(0,.0),(.78,0),(.84,.6),(.95,.1),(HIT-.02,.2),(HIT+.02,1.2),(HIT+.2,.4),(1.4,0),(2.6,0),sm=.4))
C.particles('puff',tex='fog',at=(300,1370),z=-1.8,after='nleg',track='stab',max=60,rate=60.,life=(.9,1.8),size=(1.5,3.6),vx=(-1.8,2.6),vy=(.2,1.8),box=(6,.6,.3),fade=(.12,.4),color=cy,alpha=.55,tx=2,ty=2,bright=1.,spin=30.,grow=(.5,1.6))
C.particles('sparks',tex='glow',at=(230,1390),z=-2.,after='webb',track='stab',max=120,rate=170.,life=(.6,1.5),size=(.05,.16),vx=(-3.,4.6),vy=(2.,8.),box=(3.6,.3,.4),fade=(.05,.5),color=(.55,.92,1.),alpha=1.,gravity=.8)
C.track('breath',lambda t,u: .12+1.0*np.clip(roar(t,u),0,1.2))
C.particles('breath',tex='fog',at=(715,935),z=-.9,after='jaw_r',track='breath',max=70,rate=34.,life=(.8,1.6),size=(.8,1.9),vx=(.4,3.6),vy=(-3.4,-.4),shape='ball',radius=.3,fade=(.12,.4),color=(.22,.62,.80),alpha=.17,tx=2,ty=2,bright=1.,spin=40.,grow=(.5,2.2))
C.track('spit',lambda t,u: np.clip(roar(t,u),0,1.2)); C.particles('spit',tex='drop',at=(715,930),z=-1.,after='jaw_r',track='spit',max=90,rate=60.,life=(.6,1.2),size=(.05,.15),vx=(-1.2,4.8),vy=(-2.6,1.8),shape='ball',radius=.3,fade=(.05,.6),color=(.7,.95,1.),alpha=.95,gravity=.9)
for n,x,y,r_ in(('drip_a',758,1000,1.1),('drip_b',668,968,.9)): C.particles(n,tex='drop',at=(x,y),z=-.75,after='jaw_r',max=8,rate=r_,life=(.9,1.3),size=(.07,.14),vx=(-.02,.02),vy=(-.2,0),box=(.08,.05,.02),fade=(.12,.7),color=(.65,.95,1.),alpha=.95,gravity=.8)
def shk(a): return lambda t,u: C.per([(0,0),(5.0,0),(5.06,a),(5.15,-.7*a),(5.26,.35*a),(5.42,0)],t,.2)+C.key(u,(0,0),(HIT-.02,0),(HIT+.05,a),(HIT+.14,-.7*a),(HIT+.25,.35*a),(HIT+.42,0),(2.6,0),sm=.2)
C.track('shx',shk(.05)); C.track('shy',shk(-.06)); C.shake=('shx','shy')
card=C
