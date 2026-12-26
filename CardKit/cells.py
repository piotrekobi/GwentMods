"""Helpers for the three Mutagens: a living cell hanging in its web of tendrils."""
from kit import *
def tubes(br,K,sh,extra=()):
    """mask from tendrils given as lists of (x, y, radius)"""
    m=np.zeros(sh,np.float32)
    for b in br:
        for (x0,y0,r0),(x1,y1,r1) in zip(b,b[1:]):
            n=int(np.hypot(x1-x0,y1-y0)/3)+2
            for q in np.linspace(0,1,n): cv2.circle(m,(int((x0+(x1-x0)*q)*K*8),int((y0+(y1-y0)*q)*K*8)),int((r0+(r1-r0)*q)*K*8),1.,-1,cv2.LINE_AA,3)
    return np.maximum.reduce([m]+list(extra))
def axis(P,br):
    """nearest point of the web for every point, and how far it is"""
    best=np.full(len(P),1e9); q=np.zeros((len(P),2))
    for b in br:
        for a,c in zip(b,b[1:]):
            d,t=seg(P,a[:2],c[:2]); m=d<best; best[m]=d[m]; q[m]=(np.array(a[:2])+t[:,None]*(np.array(c[:2])-np.array(a[:2])))[m]
    return q,best
def edge(P,w=70.): return np.clip(np.minimum(np.minimum(P[:,0],W-P[:,0]),np.minimum(P[:,1],H-P[:,1]))/w,0,1)
def inflate(P,c,s,R,Ro):
    """body of radius R scaled by s(t), the web around it stretches and stays fixed at the edges"""
    d=P-np.array(c,float); r=np.hypot(*d.T); s=np.atleast_1d(np.asarray(s,float))[:,None]; k=(s-1)*((1-ss((r-R)/(Ro-R)))*np.maximum(edge(P,120.),1-ss((r-R)/90)))[None]; return d[None]*k[...,None]
def sway(C,t,P,c,R,amp,k=(1,2,3)):
    d=P-np.array(c,float); r=np.hypot(*d.T); T=np.asarray(t,float)[:,None]; w=ss((r-R*.8)/260)*edge(P)*amp; x,y=P.T
    return np.stack([(np.sin(2*np.pi*(k[0]*T/C.T+y*.0016+x*.0007))+.5*np.sin(2*np.pi*(k[1]*T/C.T-y*.0031+.3))+.3*np.sin(2*np.pi*(k[2]*T/C.T+y*.006)))*w,(np.sin(2*np.pi*(k[0]*T/C.T+x*.0017+.25))+.5*np.sin(2*np.pi*(k[1]*T/C.T+x*.0033+.6))+.3*np.sin(2*np.pi*(k[2]*T/C.T-x*.006)))*w],-1)
def bubbles(C,t,P,L,a=.055):
    o=0.
    for i,(x,y,r) in enumerate(L): o=o+swell(P,(x,y),a*C.osc(t,1+i%3,i*.381),near(P,(x,y),(r*1.7,r*1.7),.7))
    return o
def sprite(g=(.25,.55)):
    q=np.zeros((200,200,4),np.float32); yy,xx=np.mgrid[0:200,0:200]; d=np.hypot(xx-99.5,yy-99.5)/100; q[...,:3]=1; q[...,3]=(.8*np.exp(-(d/g[0])**2)+.35*np.exp(-(d/g[1])**2))*np.clip((1-d)*3,0,1); return q
def signals(C,br,move,z,tint,rad=46,runs=1,out=True,t0=0.):
    """light running along the tendrils; follows their movement"""
    for i,b in enumerate(br):
        p=np.array([q[:2] for q in b],float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; L=s[-1]; ph=(i*.382+t0)%1; dur=min(.5,L/1500+.12)
        def at(t,s=s,p=p,L=L,ph=ph,dur=dur):
            f=np.mod(runs*np.asarray(t,float)/C.T-ph,1.)/dur; q=np.clip(f if out else 1-f,0,1)*L; return np.stack([np.interp(q,s,p[:,0]),np.interp(q,s,p[:,1])],1),np.where(f<1,np.sin(np.pi*np.clip(f,0,1))**.7,0.)
        n=f'sig{i}'; c=p[0]; C.track(n,lambda t,u,at=at: at(t)[1]*(.8 if u is None else .8*ss(np.asarray(u),1.,2.3))+C.key(u,(0,0),(2.4,0)))
        def pose(t,u,at=at,c=c):
            q=at(t)[0]; m=move(t,u,q); i_=np.arange(len(q)); o=q+m[i_,i_]-c; return dict(dx=o[:,0],dy=o[:,1])
        C.layer(n,sprite(),z,at=(c[0]-rad,c[1]-rad),k=100/rad,mode='add',track=n,tint=tint,mesh=rad,pivot=c,pose=pose)
