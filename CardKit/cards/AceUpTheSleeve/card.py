"""Ace up the Sleeve (4145). Three throwing stars whirl in, time slows down almost to a halt, and they go on turning in slow motion among drops of blood."""
import sys,os; sys.path.insert(0,'../..'); from kit import *
C=Card(4145,8.,2.4); K=1.5; art,bg0=rd('art'),rd('bg_1'); sh=art.shape[:2]; P_=lambda p,s=0.: poly(p,s,K,sh=sh); Y,X=np.mgrid[0:sh[0],0:sh[1]].astype(np.float32)/K; N=lambda t: np.asarray(t,float); S0=1200; FU=S0/700.
S1=[(147,102),(170,180),(205,215),(250,240),(300,262),(345,285),(372,300),(402,298),(396,240),(405,180),(425,140),(472,92),(458,130),(460,180),(476,240),(472,290),(492,340),(530,370),(560,362),(600,345),(660,344),(700,352),(738,374),(690,372),(650,385),(620,415),(590,432),(555,440),(540,470),(550,505),(590,530),(635,565),(665,600),(685,650),(692,706),(672,675),(640,640),(600,612),(560,590),(530,555),(505,540),(478,545),(468,575),(480,620),(480,670),(465,720),(435,775),(383,825),(398,770),(400,700),(388,640),(385,580),(395,540),(385,505),(355,482),(320,483),(290,505),(250,525),(200,527),(140,512),(95,487),(52,458),(110,466),(150,462),(190,430),(235,408),(290,402),(322,390),(330,360),(310,330),(270,305),(225,280),(185,235),(165,190)]
H1=[(398,430),(400,398),(420,380),(445,378),(470,390),(483,415),(480,445),(462,462),(435,464),(410,452)]
S2=[(212,672),(180,710),(150,780),(120,860),(110,920),(122,1000),(130,1080),(110,1125),(60,1143),(20,1128),(0,1108),(-20,1100),(-20,1450),(530,1450),(505,1390),(510,1345),(550,1312),(600,1310),(640,1280),(680,1220),(730,1180),(800,1165),(915,1175),(850,1140),(780,1122),(700,1120),(620,1135),(560,1160),(500,1190),(440,1202),(380,1195),(320,1165),(290,1120),(280,1050),(260,980),(225,920),(195,880),(180,830),(182,770),(195,715)]
H2=[(176,1300),(180,1265),(205,1247),(250,1243),(300,1258),(345,1290),(365,1330),(360,1375),(325,1397),(280,1397),(225,1375),(190,1335)]
T=np.array([(24,-302),(276,-128),(248,174),(-25,304),(-276,131),(-248,-172)],float)            # tips of the star seen flat, clockwise from the top
fit=lambda a,b: np.linalg.lstsq(np.c_[a,np.ones(len(a))],np.array(b,float),rcond=None)[0].T      # 2 x 3, flat -> painting
A1=fit(np.r_[T,[(0,0)]],[(471,93),(737,373),(691,705),(383,825),(52,459),(147,102),(441,421)]); A2=fit([(0,0),T[0],T[1]],[(272,1320),(212,672),(915,1175)]); A3=A1@np.vstack([np.zeros((2,3)),[0,0,1]])
q1=[(383,825),(52,459),(147,102)]; fl=[np.linalg.solve(A1[:,:2],np.array(p)-A1[:,2]) for p in q1]; A3=fit(fl,[(912,850),(797,557),(935,410)])
def flat(img,A,inter=cv2.INTER_CUBIC):   # painting -> flat picture S0 x S0
    F=np.eye(3); F[:2]=A; M=np.diag([K,K,1.])@F@np.array([[1/FU,0,-350.],[0,1/FU,-350.],[0,0,1.]]); return cv2.warpAffine(img,M[:2],(S0,S0),flags=inter|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
m1=P_(S1)*(1-P_(H1)); a1,F1=matte(art,m1,4); a1=np.minimum(a1,G(cv2.dilate(m1,np.ones((5,5))),1)); f1=flat(spread(F1,a1>.96,(1.5,3,6,12)),A1); al1=np.clip(flat(a1,A1),0,1)
al1=np.clip((G(al1,2.6)-.36)/.28,0,1)
m2=P_(S2)*(1-P_(H2)); a2,F2=matte(art,m2,4); f2=flat(spread(F2,a2>.96,(1.5,3,6,12)),A2); al2=np.clip(flat(a2,A2),0,1); ins=G(cv2.erode(np.float32(flat(np.ones(sh,np.float32),A2)>.99),np.ones((41,41))),12)
q=np.random.default_rng(4); bl=np.zeros((S0,S0),np.float32)
for i in range(130):
    a,r=q.uniform(0,2*np.pi),q.uniform(120,430); c=(600+r*np.cos(a),600+r*np.sin(a)); s=q.uniform(2,13)*(q.random()<.5 and .5 or 1); cv2.ellipse(bl,(int(c[0]*8),int(c[1]*8)),(int(s*8),int(s*q.uniform(.6,1)*8)),q.uniform(0,180),0,360,1.,-1,cv2.LINE_AA,3)
bl=G(bl,.8)[...,None]*.86; b2=f1*.92*(1-bl)+np.array([.10,.09,.42])*(.5+.5*f1)*bl; tex2=b2*(1-ins[...,None])+f2*ins[...,None]; yy,xx=np.mgrid[0:S0,0:S0]; arm=ss((560-xx)/60)*ss((575-yy)/40)*(np.hypot(xx-600,yy-600)>150); own=al2*ins; a0=al1*(1-ins)+own; add=np.clip(np.maximum(a0,al1*arm)-a0,0,1); q_=np.clip(add*3,0,1)[...,None]*(1-np.clip(own,0,1)[...,None]); tex2=tex2*(1-q_)+b2*q_; al2=np.maximum(a0,al1*arm); tex1=f1; tex3=np.clip(f1*np.array([.86,.80,.78]),0,1)
def euler(A):
    """flat star -> painting as a real tilted disc: size, tip rx ry, turn rz"""
    B=A[:,:2]*np.array([[1,-1],[-1,1]]); s=np.linalg.svd(B)[1][0]; B=B/s; z1=np.sqrt(max(0,1-B[:,0]@B[:,0])); z2=np.sqrt(max(0,1-B[:,1]@B[:,1])); z2=-np.sign(B[:,0]@B[:,1])*z2; c1,c2=np.r_[B[:,0],z1],np.r_[B[:,1],z2]; R=np.stack([c1,c2,np.cross(c1,c2)],1); ry=np.arcsin(np.clip(R[0,2],-1,1)); return s,np.degrees(np.arctan2(-R[1,2],R[2,2])),np.degrees(ry),np.degrees(np.arctan2(-R[0,1],R[0,0])),R
# ---- flight: everything arrives spinning, then time slows down
def slow(u): return C.key(u,(0,1.),(.2,.62),(.45,.30),(.75,.115),(1.1,.035),(1.6,.006),(2.2,0),(2.4,0),sm=1)
C.layer('bg',rgba(plate(art,bg0,np.maximum.reduce([np.ones(sh)]),1,1),np.ones(sh)),relief(6.),k=1.5,net=170,mesh=80,atlas='rear',move=lambda t,u,P: np.stack([9*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,1]/1100)),7*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,0]/900+.3))],-1)*(np.minimum(np.minimum(P[:,0]+60,1050-P[:,0])/200,np.minimum(P[:,1]+60,1480-P[:,1])/200).clip(0,1))[None,:,None]+swell(P,(496,714),.10*np.asarray(slow(u))))
# ---- painted trails of air and blood
stars=np.maximum(np.maximum(m1,m2),P_([(797,557),(850,600),(955,590),(925,500),(935,410),(1000,520),(1000,790),(912,850),(955,770),(975,700),(930,655),(850,630)])); free=1-np.clip(G(cv2.dilate(stars,np.ones((25,25))),14)*1.25,0,1); red=np.clip((art[...,2]-1.45*art[...,1]-.03)/.10,0,1)*(art[...,2]>art[...,0]*1.25); red=np.clip(G(red,1.2)*1.2,0,1)
air=np.clip(art-bg0-.02,0,1).min(2); air=np.clip(G(air,1.2)*free*(1-np.clip(G(red,6)*2,0,1))*1.35,0,.5)
C.track('air',lambda t,u: .85+.25*C.osc(t,2,.1)+.9*np.asarray(slow(u))); C.layer('air',np.dstack([np.ones(sh),np.ones(sh)*.97,np.ones(sh)*.93,air]).astype(np.float32),3.5,k=K,mode='add',track='air',net=90,mesh=45,res=.7,move=lambda t,u,P: turn(P,(440,420),4.*C.osc(t,1,.1)-40*np.asarray(slow(u)))+np.stack([5*np.sin(2*np.pi*(2*N(t)[:,None]/C.T+P[:,1]*.004)),5*np.sin(2*np.pi*(2*N(t)[:,None]/C.T+P[:,0]*.004+.2))],-1))
C.track('blood',lambda t,u: np.ones(len(t)) if u is None else .35+.65*ss(u,.1,.9))
C.layer('blood',rgba(spread(art,(red>.6),(2,4,8,16,32)),red*free*.95),2.2,k=K,mode='blend',track='blood',net=80,mesh=36,move=lambda t,u,P: shift(-260*np.asarray(slow(u)),190*np.asarray(slow(u)),np.ones(len(P)))+np.stack([9*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,1]*.0016+P[:,0]*.001)),8*np.sin(2*np.pi*(N(t)[:,None]/C.T+P[:,0]*.0018+.3))],-1))
# ---- whoosh rings in the plane of each star
yy,xx=np.mgrid[0:600,0:600].astype(np.float32); rr=np.hypot(xx-300,yy-300)/300; an=np.arctan2(yy-300,xx-300)/(2*np.pi)%1; ring=np.zeros((600,600),np.float32)
for i in range(6):
    for d,w,a in((.0,.012,.5),(-.035,.02,.35),(-.08,.03,.2),(-.15,.03,.12)): ph=(an-(np.arctan2(T[i,1],T[i,0])/(2*np.pi)))%1; ph=(1-ph)%1; ring+=a*np.exp(-((rr-.865-d-.05*ph)/w)**2)*np.clip(1-ph/.15,0,1)*ss(ph/.012)
ring=np.dstack([np.ones((600,600)),np.ones((600,600))*.97,np.ones((600,600))*.94,np.clip(ring,0,1)*ss((1-rr)/.05)]).astype(np.float32)
glint=lambda f: np.dstack([np.ones((S0,S0)),np.ones((S0,S0))*.98,np.ones((S0,S0))*.94,np.clip((f.max(2)-.45)/.4,0,1)*np.clip(1-3*(f[...,2]-f[...,1]),0,1)]).astype(np.float32)
gl_=lambda v,k: v*k
def star(n,tex,al,A,z,dirn,off,rev,ph,bob,flip=1):
    s,rx,ry,rz,R=euler(A); rx,ry=rx*flip,ry*flip; rad=s*350; c=A[:,2]
    if flip<0: R2=R.copy(); R2[2]*=-1; R2[:,2]=np.cross(R2[:,0],R2[:,1]); ry=np.degrees(np.arcsin(R2[0,2])); rx=np.degrees(np.arctan2(-R2[1,2],R2[2,2])); rz=np.degrees(np.arctan2(-R2[0,1],R2[0,0]))
    print(n,'size %.2f tilt %.0f %.0f turn %.0f centre %s'%(s,rx,ry,rz,np.round(c)))
    def pose(t,u): e=np.asarray(slow(u)); return dict(dx=off[0]*e+bob*C.osc(t,1,ph),dy=off[1]*e+bob*C.osc(t,1,ph+.27),dz=off[2]*e,rx=rx+5*C.osc(t,1,ph+.1)+18*e,ry=ry+5*C.osc(t,1,ph+.5)-14*e,rz=rz-dirn*(360*N(t)/C.T-rev*e))
    at=(c[0]-rad,c[1]-rad); C.layer(n,rgba(tex,al),z,at=at,k=S0/2/rad,mesh=rad/6,pivot=c,pose=pose)
    C.track(n+'g',lambda t,u,gl=(.45 if n=='s2' else .7): gl_(np.clip(.16+.30*C.osc(t,1,ph*1.7)+.12*C.osc(t,3,ph),0,1)+.35*np.asarray(slow(u)),gl)); C.layer(n+'_glint',np.dstack([glint(tex)[...,:3],glint(tex)[...,3]*al]).astype(np.float32),z,at=at,k=S0/2/rad,mode='add',track=n+'g',mesh=rad/6,pivot=c,pose=pose,res=.6)
    C.track(n+'r',lambda t,u: .30+.10*C.osc(t,2,ph)+1.2*np.asarray(slow(u))); C.layer(n+'_ring',ring,z+.05,at=at,k=600/2/rad,mode='add',track=n+'r',mesh=rad/5,pivot=c,pose=pose,res=1.)
star('s3',tex3,al1,A3,1.6,1,(420,-120,4.),760,.6,7); star('s1',tex1,al1,A1,-.2,1,(300,260,5.),900,.0,8); star('s2',tex2,al2,A2,-3.2,1,(-330,420,-2.),620,.35,9)
# ---- drops, bokeh, motes
C.track('burst',lambda t,u: 0*N(t) if u is None else C.key(u,(0,1),(.25,.8),(.6,0),(2.4,0),sm=.5))
C.particles('drops',tex='drop',mode='blend',at=(480,760),z=-1.5,after='s1_ring',max=40,rate=5.,life=(4,7),size=(.10,.34),vx=(-.35,.15),vy=(-.45,.05),box=(13,15,5),fade=(.12,.5),color=(.36,.02,.03),alpha=.95,noise=.15)
C.particles('spray',tex='drop',mode='blend',at=(250,1100),z=-2.,after='s2_ring',track='burst',max=80,rate=130.,life=(.8,2.4),size=(.06,.26),vx=(-1,6),vy=(-1,6),box=(3,3,2),fade=(.05,.5),color=(.38,.02,.03),alpha=.95)
C.particles('bokeh',tex='soft',at=(420,980),z=5.,after='bg',max=18,rate=2.4,life=(5,8),size=(1.2,3.2),vx=(-.15,.15),vy=(-.1,.15),box=(13,11,1),fade=(.4,.6),color=(.30,.46,.12),alpha=.16)
C.particles('motes',tex='glow',at=(480,760),z=-2.5,after='s2_ring',max=46,rate=6.,life=(5,8),size=(.03,.08),vx=(-.2,.2),vy=(-.12,.2),box=(13,16,4),fade=(.3,.6),color=(.7,.8,.75),alpha=.5,noise=.3)
C.shake=None
card=C
