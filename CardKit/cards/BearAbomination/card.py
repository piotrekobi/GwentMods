"""Bear Abomination (1776). The beast heaves on all fours over a broken shield; it draws back, slams its human hand down and roars, then snarls, blinks and shakes its fur.
The skull never bends: only the lower jaw opens, the fur ripples and the arm swings from the shoulder and the elbow."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
T_=10.; TI=2.; C=Card(1776,T_,TI); K=1.5; art,ns,na,gr=rd('art'),rd('nosmoke_1'),rd('noarm_1'),rd('ground_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); O=np.ones(sh)
HEAD=[(487,575),(500,566),(530,558),(560,540),(600,515),(640,500),(700,498),(745,520),(775,555),(795,590),(820,592),(850,594),(868,602),(873,620),(868,650),(858,673),(848,692),(846,712),(836,738),(822,770),(815,787),(799,815),(795,824),(765,846),(748,858),(725,868),(716,882),(704,902),(699,917),(691,938),(676,951),(656,960),(640,957),(622,941),(612,926),(607,906),(599,886),(575,869),(545,850),(525,832),(505,806),(492,772),(487,745),(483,700),(479,650),(477,610)]
ARM=[(262,545),(290,500),(340,478),(400,496),(445,535),(470,565),(478,610),(474,655),(468,705),(466,742),(470,765),(464,775),(462,802),(455,842),(445,872),(431,898),(420,913),(420,926),(428,947),(440,960),(460,970),(480,986),(500,1007),(520,1030),(540,1045),(560,1060),(580,1073),(606,1086),(650,1112),(700,1138),(722,1150),(752,1164),(790,1178),(818,1187),(828,1200),(836,1211),(850,1221),(870,1224),(881,1235),(887,1252),(892,1278),(901,1304),(897,1313),(880,1308),(863,1291),(850,1277),(822,1270),(806,1270),(812,1276),(828,1286),(847,1301),(857,1322),(862,1352),(863,1386),(846,1392),(829,1371),(819,1356),(800,1347),(785,1331),(776,1317),(771,1321),(779,1341),(789,1371),(791,1396),(785,1413),(769,1401),(759,1386),(753,1366),(743,1350),(734,1325),(722,1306),(712,1301),(701,1311),(691,1336),(684,1361),(686,1386),(680,1396),(664,1386),(654,1371),(650,1345),(648,1311),(642,1286),(630,1261),(626,1236),(617,1219),(598,1213),(578,1202),(540,1184),(500,1173),(470,1165),(420,1147),(370,1127),(330,1109),(300,1092),(270,1072),(257,1056),(245,1036),(243,1000),(245,950),(244,900),(244,850),(246,800),(247,760),(244,745),(254,700),(272,650),(264,600)]
BODY=[(-30,618),(0,618),(20,570),(40,530),(60,490),(90,450),(110,430),(127,400),(128,370),(145,330),(170,290),(195,245),(209,200),(222,172),(300,115),(340,90),(365,75),(400,55),(450,47),(520,47),(570,54),(620,59),(680,65),(740,88),(800,110),(836,121),(854,140),(858,165),(856,185),(838,218),(797,250),(850,215),(885,202),(910,200),(935,204),(952,222),(966,262),(980,330),(978,400),(960,440),(947,472),(950,500),(1020,460),(1020,582),(960,578),(900,572),(858,566),(850,620),(846,700),(832,735),(822,770),(790,780),(762,800),(740,775),(650,785),(545,800),(480,775),(400,782),(330,772),(290,755),(262,715),(230,745),(170,777),(150,785),(90,792),(50,789),(15,777),(-30,766)]
UPT=[[(621,884),(632,880),(640,888),(634,902),(630,916),(626,914),(621,900)],[(684,891),(699,892),(698,906),(690,921),(685,919),(686,905)],[(633,884),(660,886),(692,890),(686,897),(682,908),(678,905),(664,905),(640,903)]]
MOUTH=[(603,889),(614,884),(624,881),(640,885),(660,887),(690,891),(700,887),(712,872),(728,866),(728,980),(590,980),(590,900)]
JAWO=[(604,866),(601,886),(597,903),(586,914),(590,930),(596,946),(599,962),(602,980),(608,995),(622,1003),(632,1011),(650,1013),(668,1007),(682,998),(688,985),(691,968),(691,950),(697,935),(703,915),(712,895),(720,866)]
# ---- timing: it draws back at 3.0-4.4, slams down at 4.55 and roars until 6.2
HIT=.50; EV=4.55
def lift(t,u): return C.per([(0,0),(2.9,0),(3.8,.88),(4.32,1.),(4.42,.8),(4.56,0)],t,.7)+C.key(u,(0,.92),(.30,1.),(.38,.8),(HIT+.01,0),(TI,0),sm=.7)
def lunge(t,u): return C.per([(0,0),(2.8,0),(3.9,-.85),(4.35,-1.),(4.66,1.12),(5.0,.95),(5.9,.85),(7.2,0)],t,1.4)+C.key(u,(0,-.9),(.32,-1.),(HIT+.11,1.12),(.95,.95),(1.2,.8),(TI,0),sm=1.2)
def roar(t,u): return C.per([(0,0),(4.42,0),(4.64,1),(5.7,.92),(6.35,0)],t,1.2)+C.key(u,(0,0),(HIT-.12,0),(HIT+.09,1.),(1.25,.85),(1.7,0),(TI,0),sm=1.)
br=lambda t: C.osc(t,3,.02)
def jaw(t,u): r=roar(t,u); return np.clip(.07+.045*C.osc(t,3,.27)+C.per([(0,0),(.9,0),(1.25,.26),(2.0,.20),(2.4,0),(3.4,0),(4.1,.24),(4.42,.16),(4.55,0),(7.35,0),(7.5,.14),(7.75,0),(8.7,0),(9.1,.12),(9.6,0)],t,1.2)+C.key(u,(0,.24),(.3,.2),(HIT,0),(TI,0))+.93*r*(1+.05*C.osc(t,110,.1)+.04*C.osc(t,70,.4)),0,1.08)
def shake(t,u=None): return 0*N(t) if u is not None else C.per([(0,0),(7.9,0),(8.1,1),(8.6,.8),(9.0,0)],t,2)*C.osc(t,52,.0)      # shakes its fur like a wet dog
look=lambda t,u: C.per([(0,0),(1.3,-1.),(2.5,-.8),(3.6,.35),(4.6,0),(6.2,0),(7.5,.95),(8.9,.55)],t,7)
def shut(t,u): return 0*N(t) if u is not None else np.clip(C.per([(0,0),(2.18,0),(2.26,1),(2.32,1),(2.50,0),(7.94,0),(8.03,1),(8.45,1),(8.62,0)],t,.4),0,1)
# ---- head: turns around the neck as one piece, real depth keeps the muzzle in front
HZ=relief(-.75,[(655,930,-.95),(660,850,-.75),(610,767,-.35),(722,776,-.35),(660,700,-.2),(497,640,.55),(860,640,.5),(660,520,.45),(500,800,.35),(800,800,.3)],lo=-1.,hi=.6); HP=np.array([655.,560.])
def headmove(t,u,P,Q=None):
    Q=np.broadcast_to(P,(len(N(t)),)+P.shape) if Q is None else Q; L=np.atleast_1d(np.asarray(lunge(t,u),float)); lk=look(t,u); q=shake(t,u); r=roar(t,u); a=np.radians(-2.3*lk+1.0*C.osc(t,2,.15)+3.4*q-2.2*np.minimum(L,0)-1.2*np.maximum(L,0)+r*(.35*C.osc(t,90,.2)+.25*C.osc(t,130,.5)))[:,None]; s=(1+.085*np.maximum(L,0)+.035*np.minimum(L,0)+.004*br(t))[:,None]; d=(Q-HP)*s[...,None]; x=d[...,0]*np.cos(a)-d[...,1]*np.sin(a); y=d[...,0]*np.sin(a)+d[...,1]*np.cos(a)
    return sum3(yaw(P,HZ(P),655,2.0*lk+2.2*q,1.,-1.),np.stack([x,y],-1)+HP-P[None]+shift(13*lk+5*np.minimum(L,0)*-1,20*np.maximum(L,0)+20*np.minimum(L,0)+5*br(t),np.ones(len(P))))
def fur(t,u,P,w):
    """hair moves after the skin: small ripples running outwards, stronger when it shakes or roars"""
    T=N(t)[:,None]; m=(1+2.6*np.abs(C.per([(0,0),(7.95,0),(8.1,1),(8.7,.9),(9.3,0)],t,2))+1.0*roar(t,u))[:,None]; return np.stack([np.sin(2*np.pi*(6*T/C.T-P[:,1]*.011+P[:,0]*.004))*1.5+np.sin(2*np.pi*(11*T/C.T+P[:,0]*.013))*.8,np.sin(2*np.pi*(7*T/C.T-P[:,0]*.009))*1.1],-1)*w[None,:,None]*m[...,None]
rim=lambda P: ss((np.hypot((P[:,0]-662)/165,(P[:,1]-740)/190)-.72)/.45)*ss((885-P[:,1])/60)
def head(t,u,P): e=turn(P,(505,640),6*C.per([(0,0),(3.0,0),(4.0,-1),(4.5,1.4),(6,1.1),(6.8,0),(8.0,0),(8.1,.5),(9,0)],t,1.5),near(P,(500,612),(60,60)))+turn(P,(840,650),-7*C.per([(0,0),(1.0,0),(1.15,.8),(1.35,0),(3.,0),(4.0,-1),(4.5,1.4),(6,1.1),(6.8,0),(9,0)],t,1.2),near(P,(855,625),(70,60))); return headmove(t,u,P,P[None]+e+fur(t,u,P,rim(P)))
JD=58.
def jawd(t,u,P):
    j=jaw(t,u); return P[None]+np.stack([col(0*j)*np.zeros(len(P)),-(1-j)[:,None]*JD*np.clip((P[:,1]-886)/64,0,1)],-1)
def mouth(t,u,P): return headmove(t,u,P,jawd(t,u,P))
# ---- body: breathes, sinks back, drops forward; knee and hind paw stay on the ground
def body(t,u,P):
    x,y=P.T; L=np.atleast_1d(np.asarray(lunge(t,u),float)); up=ss((790-y)/420)*ss((x+60)/330)*ss((1010-x)/220); nk=near(P,(570,640),(360,330)); return sum3(swell(P,(520,520),.012*br(t)+.010*np.minimum(L,0)*-1,up)+shift(3*look(t,u)-4*np.minimum(L,0),-5*br(t)+13*L,up)+shift(5*look(t,u),10*L+2*br(t),nk)+fur(t,u,P,near(P,(560,420),(360,330))*.8+near(P,(560,700),(330,200))*.5)+shift(2.4*shake(t,u),0*N(t),nk+.4*up))
# ---- arm: swings from the shoulder, bends at the elbow, comes nearer when raised
S=np.array([365.,545.]); E_=np.array([292.,1015.]); W_=np.array([640.,1165.])
def armw(P):
    d1,t1=seg(P,S,E_); q=(P-E_)@((W_-E_)/np.linalg.norm(W_-E_)); b=((P-E_)@((E_-S)/np.linalg.norm(E_-S))); return ss((q+b*.55+70)/170)      # 0 upper arm, 1 forearm
drag=lambda t,u: C.per([(0,0),(3.0,0),(4.5,1.),(6.5,1.),(7.6,0)],t,3)      # after the blow the claws are dragged back over the wood
def arm(t,u,P):
    l=lift(t,u); L=lunge(t,u); f=armw(P); g=drag(t,u); top=ss((640-P[:,1])/160); q=P[None]+turn(P,E_,-18.*l,f); hd=ss((P[:,0]-560)/200)*f; q=q+turn(P,(690,1235),-11*l,hd)*.6
    tips=ss((P[:,1]-1270)/90)*hd; press=C.per([(0,0),(4.5,0),(4.6,1),(4.85,.2),(5.4,.5),(6.4,.6),(7.5,0)],t,.8)+C.key(u,(0,0),(HIT-.02,0),(HIT+.06,1),(.8,.2),(TI,0),sm=.7); q=q+shift(0,16*l-5*press,tips)
    o=turn(P,S,5.5*l,1.,at=q)+q-P[None]; o=o+shift(3*look(t,u)*0-2*L*0,-16*l+(3.0*br(t)+7*np.minimum(L,0)),(1-f)*(1-.25*top))+shift(-14*g,-3*g,hd)+shift(0,10*L,top*(1-f)); z=-1.1*col(l)*f; return np.concatenate([o,np.broadcast_to(z,o.shape[:2])[...,None]],-1)
# ---- pictures
hm=P_(HEAD); am=P_(ARM); full=plate(ns,na,np.maximum(hm,am),10,6); bd,Fb=matte(na,[BODY],9); bd=bd*(1-0*Y); ba=np.maximum(bd,0); Fb=np.where((ba>.98)[...,None],plate(na,ns,(1-np.clip(P_(HEAD,0)+P_(ARM,0),0,1))*np.float32(ba>.98),0.7,4),Fb)
clean=lambda a: a      # ground: the painting where nothing covers it, the arm-free picture under arm and head, the bear-free one under the body
bg=plate(ns,na,np.maximum(hm,am),22,8); bg=bg*(1-G(cv2.dilate(np.float32(ba>.3),np.ones((17,17))),5)[...,None])+gr*G(cv2.dilate(np.float32(ba>.3),np.ones((17,17))),5)[...,None]
# shadow of the arm and the head: what the painting is darker than the arm-free picture
lm=lambda a: G(a.mean(2),4); sd=np.clip(1-lm(ns)/np.maximum(lm(na),.02),0,1); near_=G(cv2.dilate(np.maximum(hm,am),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(121,121))),12); own=cv2.dilate(np.maximum(hm,am),np.ones((13,13))); sd=np.where(own>.02,0,sd)*near_*(1-ba); kn=np.float32(own<.02)*(1-np.float32(ba>.02)); sd=spread(np.dstack([sd]*3),kn>.5,(6,12,24,48))[...,0]*(1-ba)*(P_([(180,780),(480,780),(700,900),(720,990),(560,1000),(640,1090),(1000,1180),(1000,1424),(560,1424),(560,1230),(300,1190),(200,1090)],14)); sd=np.clip(G(np.float32(sd),5),0,.8)
SHx=[(560,1215),(600,1130),(700,1050),(800,1005),(992,985)]
def ground(t,u,P):
    k=C.per([(0,0),(4.5,0),(4.57,1),(4.68,-.55),(4.82,.25),(5.0,0)],t,.4)+C.key(u,(0,0),(HIT-.03,0),(HIT+.04,1),(HIT+.15,-.55),(HIT+.3,.25),(HIT+.5,0),(TI,0),sm=.4); w=ss((P[:,0]-560)/160)*ss((P[:,1]-990)/130)*ss((1040-P[:,0])/200+.35); return shift(0,6*k,w)
C.layer('bg',rgba(bg,O),relief(0.,[(100,0,3.6),(900,0,3.6),(100,500,1.7),(900,500,1.5),(500,800,.5),(60,800,.55),(950,800,.5),(100,1100,-.35),(900,1100,-.6),(100,1424,-1.3),(900,1424,-1.5)],s=.02,lo=-1.7,hi=3.8),k=K,net=90,mesh=30,atlas='rear',move=ground)
hs=ss((X-(500+.0*Y))/30)*(1-ss((Y-985)/25)); SC=np.dstack([O*.05,O*.04,O*.035]); C.track('shade',lambda t,u: 1-.55*np.clip(lift(t,u),0,1)); C.layer('shade',rgba(SC,sd*(1-hs)),relief(-.12,[(300,900,0),(600,1300,-1.35),(300,1150,-.45),(650,960,-.2)],lo=-1.6,hi=.2),k=K,mode='blend',track='shade',net=120,mesh=40,res=.5,move=lambda t,u,P: shift(-20*lift(t,u),32*lift(t,u),ss((P[:,1]-800)/300)))
# the head throws its own soft shadow, which goes along with it and grows fainter when it pulls back
hsd=G(P_([(490,790),(560,860),(600,905),(612,950),(640,978),(676,972),(700,935),(716,890),(730,850),(640,800)]),13)*.62*(1-ba); C.track('hshade',lambda t,u: np.clip(.86+.35*np.minimum(lunge(t,u),0)-.12*np.maximum(lunge(t,u),0),0,1))
C.layer('hshade',rgba(SC,hsd),-.1,k=K,mode='blend',track='hshade',net=110,mesh=36,res=.4,move=lambda t,u,P: np.repeat(headmove(t,u,np.array([[650.,930.]]))[...,:2],len(P),1)*np.array([.95,.75])+shift(-6-10*np.minimum(lunge(t,u),0)*-1,0*N(t),np.ones(len(P))))
BZ=relief(.45,[(520,430,-.45),(100,700,0.),(940,500,.9),(500,60,.8),(560,760,-.55),(330,650,-.4),(850,160,.9)],lo=-.8,hi=1.); C.layer('body',rgba(Fb,ba),BZ,k=K,net=62,mesh=26,move=body)
aa,Fa=matte(ns,[ARM],7); AZ=relief(-.55,[(370,540,.25),(290,1000,-.25),(640,1165,-.7),(760,1300,-1.05),(860,1300,-1.),(690,1390,-1.1)],lo=-1.2,hi=.4); C.layer('arm',rgba(Fa,aa*np.clip(.0+ss((Y-(505+.18*np.abs(X-370)+14*np.sin(X/9.)+9*np.sin(X/4.3)))/70),0,1)),AZ,k=K,net=48,mesh=20,move=arm)
# head: everything above the lip line
hd,Fh=matte(ns,[HEAD],8); topw=ss((Y-(520+.0016*(X-650)**2*1.0+10*np.sin(X/8.)+8*np.sin(X/3.7)))/60); topw=np.maximum(topw,ss((X-775)/40)*ss((Y-585)/10)); hd=hd*np.clip(topw,0,1)*(1-P_(MOUTH,1.4))
op=rd('open'); K3=3.; o3=op.shape[:2]; at3=(560,860); p3=lambda p,s=0.: poly(p,s,K3,at3,o3); y3,x3=np.mgrid[0:o3[0],0:o3[1]].astype(np.float32)/K3; y3+=860; x3+=560
ja,Fj=matte(op,p3(JAWO),4,k=K3); ut=np.clip(sum(p3(q,1.2) for q in UPT),0,1); hole=np.clip(cv2.dilate(ut,np.ones((9,9))),0,1); Fj=np.where((hole>.05)[...,None],spread(op,(hole<.02)&(op.mean(2)<.32)&(ja>.9),(3,8,20,50))*.55,Fj); tone=lambda a: np.clip((a*.84+a.mean(2,keepdims=True)*.16)*.86,0,1); C.layer('mouth',rgba(tone(Fj),ja*ss((y3-868)/12)),lambda p: HZ(p)+.05,at=at3,k=K3,net=16,mesh=8,move=mouth)
C.layer('teeth',rgba(tone(op),ut),lambda p: HZ(p)+.02,at=at3,k=K3,net=30,mesh=10,move=headmove)
C.layer('head',rgba(Fh,hd),HZ,k=K,net=40,mesh=18,move=head)
# eyelids roll down over the eyes; the glow goes with them
ld=rd('lids'); k_=3.; atl=(560,720); yl,xl=np.mgrid[0:ld.shape[0],0:ld.shape[1]].astype(np.float32)/k_; yl+=720; xl+=560; C.track('lids',lambda t,u: ss(shut(t,u)/.08))
for n,cx,cy,rx,ry in(('lid_l',607,767,24,20),('lid_r',722,776,25,21)):
    a=1-ss((np.hypot((xl-cx)/rx,(yl-cy)/ry)-.72)/.28)
    def mv(t,u,P,cy=cy,ry=ry): c=np.clip(shut(t,u),.02,1)[:,None]; Q=np.stack([np.broadcast_to(P[:,0],(len(N(t)),len(P))),(cy-ry)+(P[:,1]-(cy-ry))*c],-1); return headmove(t,u,P,Q)
    C.layer(n,rgba(ld,a),lambda p: HZ(p)-.02,at=atl,k=k_,net=14,mesh=7,move=mv,mode='blend',track='lids')
gl=np.zeros((240,240,4),np.float32); yy,xx=np.mgrid[0:240,0:240]; d=np.hypot(xx-120,yy-120)/120; gl[...,:3]=1; gl[...,3]=(.75*np.exp(-(d/.13)**2)+.30*np.exp(-(d/.42)**2))*np.clip((1-d)*3,0,1)
flare=lambda t,u: C.per([(0,0),(3.0,0),(4.3,.35),(4.6,1.),(5.8,.8),(6.8,0)],t,2)+C.key(u,(0,.4),(HIT,1.),(1.2,.7),(TI,0),sm=1.)
C.track('eye',lambda t,u: np.clip((.34+.07*C.osc(t,4,.2)+.04*C.osc(t,13)+.55*flare(t,u))*(1-.98*shut(t,u)),0,1.3))
for n,c in(('eye_l',(607.,766.)),('eye_r',(722.,775.))):
    def ep(t,u,c=c): o=headmove(t,u,np.array([c]))[:,0]; return dict(dx=o[:,0],dy=o[:,1],dz=o[:,2])
    C.layer(n,gl,float(HZ(np.array([c]))[0])-.04,at=(c[0]-60,c[1]-60),k=2.,mode='add',track='eye',tint=(1.,.50,.14),mesh=60,pivot=c,pose=ep,share=None if n=='eye_l' else 'eye_l')
# ---- the painting's blue smoke: what the painting has and the smoke-free picture has not
SM=np.array([.41,.335,.315]); df=(art-ns)@(SM-ns.mean((0,1)))/((SM-ns.mean((0,1)))**2).sum(); v=SM-G(ns,3); sa=((G(art,1.)-G(ns,1.))*v).sum(2)/np.maximum((v**2).sum(2),.012); fl=G(np.float32((art-ns).min(2)>.22),2.)>.03; sa=np.where(fl,0,np.clip(sa,0,1)); kf=np.float32(~fl); sa=np.where(cv2.dilate(np.float32(fl),np.ones((9,9)))>0,G(np.float32(sa*kf),7)/np.maximum(G(kf,7),.05),sa); sa=np.clip(G(cv2.medianBlur(np.float32(np.clip(sa,0,1)),5),3.)*1.05-.05,0,.85)*(1-ss((Y-430)/130)); sc=spread(np.clip(ns+(art-ns)/np.maximum(sa,.12)[...,None],0,1),(sa>.25)&~fl,(3,8,24,60,150)); sc=np.clip(G(sc,5),0,.6)
def wave(a,ph): return lambda t,u,P: np.stack([a*(np.sin(2*np.pi*(N(t)[:,None]/C.T*2+ph+P[:,1]/420))+.5*np.sin(2*np.pi*(3*N(t)[:,None]/C.T+P[:,1]/230+ph)))*ss((560-P[:,1])/420),a*.35*np.sin(2*np.pi*(2*N(t)[:,None]/C.T+P[:,0]/300+ph))*ss((560-P[:,1])/420)],-1)
C.track('smoke',lambda t,u: .92+.08*C.osc(t,2,.3)); C.layer('smoke',rgba(sc,sa),-.6,k=K,mode='blend',track='smoke',net=70,mesh=30,move=wave(17,0.),res=.6)
# ---- breath, spit, snow
smk=(.36,.40,.50)
C.particles('wisps',tex='smoke',at=(470,250),z=-.3,after='smoke',max=30,rate=2.6,life=(5,7),size=(2.2,4.2),vx=(-.35,.25),vy=(.5,1.2),box=(9,4,.6),fade=(.35,.6),color=smk,alpha=.20,tx=1,ty=1,bright=1.,spin=14.,grow=(.7,1.4))
C.track('breath',lambda t,u: .10+.42*np.clip(C.osc(t,3,.52),0,1)*(1-np.clip(roar(t,u),0,1))+1.1*np.clip(roar(t,u),0,1)+C.per([(0,0),(7.3,0),(7.42,1.),(7.7,.3),(8,0)],t,.6))
C.particles('breath',tex='fog',at=(655,925),z=-1.8,after='eye_r',track='breath',max=90,rate=34.,life=(.9,1.9),size=(.7,1.7),vx=(-1.3,1.5),vy=(-2.4,.4),shape='ball',radius=.25,fade=(.12,.4),color=(.62,.68,.80),alpha=.07,tx=2,ty=2,bright=1.,spin=40.,grow=(.5,2.2))
C.track('spit',lambda t,u: np.clip(roar(t,u),0,1.1)); C.particles('spit',tex='drop',at=(655,935),z=-1.85,after='eye_r',track='spit',max=80,rate=46.,life=(.5,1.1),size=(.04,.11),vx=(-2.4,2.6),vy=(-3.2,1.2),shape='ball',radius=.3,fade=(.05,.6),color=(.92,.93,.95),alpha=.85,gravity=.9)
C.track('blow',lambda t,u: C.per([(0,0),(4.50,0),(4.55,1.2),(4.7,.4),(4.9,0)],t,.4)+C.key(u,(0,0),(HIT-.04,0),(HIT+.02,1.2),(HIT+.17,.4),(HIT+.4,0),(TI,0),sm=.4))
C.particles('puff',tex='fog',at=(740,1340),z=-1.9,after='arm',track='blow',max=60,rate=70.,life=(.9,1.8),size=(1.2,3.),vx=(-2.6,2.6),vy=(.2,2.),box=(5,.7,.3),fade=(.1,.4),color=(.60,.66,.78),alpha=.20,tx=2,ty=2,bright=1.,spin=30.,grow=(.5,1.6))
C.particles('chips',tex='chip',at=(750,1330),z=-1.9,after='arm',track='blow',max=70,rate=80.,tx=4,ty=4,life=(.6,1.1),size=(.10,.26),vx=(-4.,4.),vy=(2.5,8.),box=(4,.3,.4),fade=(.04,.75),color=(.62,.38,.26),alpha=1.,gravity=1.7,spin=300.)
C.particles('clods',tex='flake',at=(740,1330),z=-2.,after='arm',track='blow',max=120,rate=170.,life=(.6,1.3),size=(.06,.20),vx=(-4.4,4.4),vy=(1.5,7.),box=(5,.3,.4),fade=(.04,.6),color=(.95,.97,1.),alpha=1.,tx=4,ty=4,gravity=1.3)
C.track('fling',lambda t,u: (u is None)*C.per([(0,0),(7.95,0),(8.1,1),(8.7,.7),(8.95,0)],t,1)); C.particles('fling',tex='flake',at=(650,650),z=-1.7,after='eye_r',track='fling',max=90,rate=80.,life=(.5,1.1),size=(.05,.15),vx=(-4.2,4.2),vy=(-.5,4.),box=(6.,3.4,.3),fade=(.05,.6),color=(.93,.95,1.),alpha=.95,tx=4,ty=4,gravity=.9)
C.particles('snow_b',tex='flake',at=(520,300),z=1.2,after='bg',max=120,rate=15.,life=(6,8),size=(.05,.13),vx=(-.7,.1),vy=(-1.5,-.7),box=(17,16,2),fade=(.15,.3),color=(.86,.90,1.),alpha=.75,tx=4,ty=4,noise=.35)
C.particles('snow_f',tex='flake',at=(560,200),z=-3.,after='smoke',max=70,rate=8.,life=(5,7),size=(.08,.22),vx=(-1.1,.1),vy=(-2.6,-1.5),box=(17,14,2),fade=(.12,.25),color=(.95,.97,1.),alpha=.8,tx=4,ty=4,noise=.4)
def shk(a): return lambda t,u: C.per([(0,0),(4.53,0),(4.59,a),(4.68,-.7*a),(4.79,.35*a),(4.95,0)],t,.2)+C.key(u,(0,0),(HIT-.02,0),(HIT+.05,a),(HIT+.14,-.7*a),(HIT+.25,.35*a),(HIT+.42,0),(TI,0),sm=.2)
C.track('shx',shk(.045)); C.track('shy',shk(-.06)); C.shake=('shx','shy')
card=C
