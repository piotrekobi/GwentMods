"""Card kit: a premium card = painted layers, each pinned to its own net of control points; a function says where the points go at every moment.
All positions are painting pixels (992x1424, y down); depth z is in card units (smaller = nearer to the viewer). See README.md."""
import numpy as np,cv2,json,os,sys
from scipy.interpolate import PchipInterpolator,RBFInterpolator
from scipy.ndimage import gaussian_filter1d
W,H=992,1424; CAM=29.87103; VIS=2*CAM*np.tan(np.radians(12.5)); CX,CY=496.,714.; U=VIS/1424*1.014; FPS=30
def unproject(px,z): px=np.asarray(px,float); z=np.asarray(z,float); z=np.broadcast_to(z,px.shape[:-1]); k=(CAM+z)/CAM; return np.stack([(px[...,0]-CX)*U*k,-(px[...,1]-CY)*U*k,z],-1)
G=lambda a,s: cv2.GaussianBlur(np.asarray(a,np.float32),(0,0),s)
def ss(x,a=0.,b=1.): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def relief(base,pts=None,s=.02,lo=-1.5,hi=1.5):
    """depth of a layer: base, plus a smooth surface through points (x,y,dz)"""
    if pts is None: return lambda p: np.full(len(p),float(base))
    a=np.array(pts,float); f=RBFInterpolator(a[:,:2]/300,a[:,2],kernel='thin_plate_spline',smoothing=s); return lambda p: base+np.clip(f(np.asarray(p,float)/300),lo,hi)
class Card:
    def __init__(s,id,T,TI): s.id=id; s.T=T; s.TI=TI; s.N=round(T*FPS); s.NI=round(TI*FPS); s.L=[]; s.fx=[]; s.tr={}; s.shake=None; s.tilt=(6.,2.)
    # ---- curves. t = loop time of every frame, u = intro time (None in the loop). The intro is the end of the loop plus something that dies away.
    # Card(id,8.,0) has no intro at all: the loop starts straight away.
    def times(s,c): return (np.arange(s.N+1)/FPS,None) if c=='l' else (np.array([s.T]),None) if s.NI==0 else (s.T-s.TI+np.arange(s.NI+1)/FPS,np.arange(s.NI+1)/FPS)
    def per(s,keys,t,sm=2.):
        """closed curve through (time,value) keys of the loop"""
        k=sorted(keys); x=np.array([a for a,_ in k]); y=np.array([b for _,b in k],float); X=np.concatenate([x-s.T,x,x+s.T]); v=PchipInterpolator(X,np.concatenate([y]*3))(np.arange(s.N)/FPS); v=gaussian_filter1d(v,sm,mode='wrap') if sm else v; return np.interp(np.mod(t,s.T),np.arange(s.N+1)/FPS,np.r_[v,v[0]])
    def osc(s,t,k,ph=0.): return np.sin(2*np.pi*(k*np.asarray(t)/s.T+ph))
    def key(s,u,*keys,sm=1.):
        """intro curve through (time,value) keys; 0 in the loop. The last value should be 0"""
        if u is None: return 0.
        k=sorted(keys); x=np.array([a for a,_ in k]); y=np.array([b for _,b in k],float); g=np.arange(-15,len(u)+15)/FPS; v=PchipInterpolator(np.r_[x[0]-9,x,x[-1]+9],np.r_[y[0],y,y[-1]])(g); v=gaussian_filter1d(v,sm)[15:-15] if sm else v[15:-15]; return v
    def layer(s,*a,**k): l=Layer(s,*a,**k); s.L.append(l); return l
    def track(s,name,f): s.tr[name]=[np.broadcast_to(np.asarray(f(*s.times(c)),float),(len(s.times(c)[0]),)).copy() for c in 'il']; assert abs(s.tr[name][0][-1]-s.tr[name][1][0])<.02 and abs(s.tr[name][1][-1]-s.tr[name][1][0])<.02,name+' does not close: %s'%[s.tr[name][0][-1],s.tr[name][1][0],s.tr[name][1][-1]]; return name
    def particles(s,name,**k): s.fx.append(dict(name=name,**k))
    def get(s,n): return next(l for l in s.L if l.name==n)
class Layer:
    """tex: h x w x 4, straight colour 0..1 (BGRA); its texel (0,0) lies at painting pixel at=(x,y), k texels per painting pixel.
    move(t,u,P) -> (frames, points, 2 or 3): shift of the control points P in painting pixels (and depth). Or pose(t,u) -> dict(dx,dy,dz,rx,ry,rz,sx,sy) around pivot (rigid).
    mode std | add (light, tint*track) | blend (can fade: track = opacity). net: spacing of the control points, mesh: spacing of the triangles. like: name of a layer whose points it shares.
    share: name of a layer with the same picture (it is stored once). wrap: scrolling layer, moves by a whole tile per loop, so it need not come back to its start."""
    def __init__(s,card,name,tex,z=0.,at=(0,0),k=1.,move=None,pose=None,pivot=None,mode='std',net=60,mesh=20,like=None,atlas=None,tint=(1,1,1),track=None,res=1.,share=None,wrap=False):
        s.c=card; s.name=name; s.tex=tex.astype(np.float32); s.at=np.array(at,float); s.k=float(k); s.z=z if callable(z) else relief(z); s.move=move; s.pose=pose; s.pivot=pivot; s.mode=mode; s.net=net; s.like=like; s.atlas=atlas or ('fx' if mode!='std' else 'main'); s.tint=tint; s.trk=track; s.res=res; s.share=share; s.wrap=wrap
        h,w=tex.shape[:2]; a=tex[...,3]>.004 if mode!='add' else tex[...,:3].max(-1)*tex[...,3]>.003; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; assert len(ys),name+' is empty'; g=2; s.crop=(max(xs[0]-g,0),max(ys[0]-g,0),min(xs[-1]+1+g,w),min(ys[-1]+1+g,h)); m=max(mesh*s.k,2)
        x0,y0,x1,y1=s.crop; nx=max(1,int(np.ceil((x1-x0)/m))); ny=max(1,int(np.ceil((y1-y0)/m))); xs=np.linspace(x0,x1,nx+1); ys=np.linspace(y0,y1,ny+1); id=-np.ones((ny+1,nx+1),int); P=[];T=[]
        def v(i,j):
            if id[i,j]<0: id[i,j]=len(P); P.append((xs[j],ys[i]))
            return id[i,j]
        for i in range(ny):
            for j in range(nx):
                if not a[int(ys[i]):int(np.ceil(ys[i+1]))+1,int(xs[j]):int(np.ceil(xs[j+1]))+1].any(): continue
                q=[v(i,j),v(i,j+1),v(i+1,j+1),v(i+1,j)]; T+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])] if (i+j)%2 else [(q[0],q[1],q[3]),(q[1],q[2],q[3])]
        s.uv=np.array(P,float); s.tri=np.array(T,int); s.px=s.uv/s.k+s.at; s.v=unproject(s.px,s.z(s.px))
    def build(s):
        """control points and weights"""
        n=len(s.px)
        if s.like: o=s.c.get(s.like); s.nodes,s.names=o.nodes,o.names; s.nz=o.nz; s.own=False; s.w=o.weights(s.px); return
        s.own=True
        if s.pose or not s.move: c=np.array([s.pivot if s.pivot is not None else s.px.mean(0)],float); s.nodes=c; s.names=[s.name]; s.nz=s.z(c); s.w=(np.zeros((n,1),int),np.ones((n,1))); s.g=None; return
        lo,hi=s.px.min(0),s.px.max(0); d=np.maximum(np.ceil((hi-lo)/s.net).astype(int),1); xs=np.linspace(lo[0],hi[0],d[0]+1); ys=np.linspace(lo[1],hi[1],d[1]+1); s.g=(xs,ys); use=np.zeros((d[1]+1,d[0]+1),bool); i,j,_,_=s.cellof(s.px); 
        for a in(0,1):
            for b in(0,1): use[i+a,j+b]=True
        s.id=-np.ones(use.shape,int); s.id[use]=np.arange(use.sum()); r,c=np.where(use); s.nodes=np.stack([xs[c],ys[r]],1); s.names=[f'{s.name}_{a}_{b}' for a,b in zip(r,c)]; s.nz=s.z(s.nodes); s.w=s.weights(s.px)
    def cellof(s,p):
        xs,ys=s.g; j=np.clip(np.searchsorted(xs,p[:,0],'right')-1,0,len(xs)-2); i=np.clip(np.searchsorted(ys,p[:,1],'right')-1,0,len(ys)-2); return i,j,np.clip((p[:,0]-xs[j])/(xs[j+1]-xs[j]),0,1),np.clip((p[:,1]-ys[i])/(ys[i+1]-ys[i]),0,1)
    def weights(s,p):
        if s.g is None: return np.zeros((len(p),1),int),np.ones((len(p),1))
        i,j,u,v=s.cellof(p); q=np.stack([s.id[i,j],s.id[i,j+1],s.id[i+1,j],s.id[i+1,j+1]],1); w=np.stack([(1-u)*(1-v),u*(1-v),(1-u)*v,u*v],1); w=np.where(q<0,0,w); q=np.maximum(q,0); return q,w/w.sum(1,keepdims=True)
    def animate(s,c):
        """per frame: translation, rotation matrix, scale of every own point"""
        t,u=s.c.times(c); n=len(s.nodes); F=len(t); R=np.broadcast_to(np.eye(3),(F,n,3,3)).copy(); K=np.ones((F,n,3)); rest=unproject(s.nodes,s.nz); T=np.broadcast_to(rest,(F,n,3)).copy()
        if s.move:
            m=np.asarray(s.move(t,u,s.nodes),float); assert m.shape[:2]==(F,n),(s.name,m.shape,(F,n)); dz=m[...,2] if m.shape[2]>2 else 0.; T=unproject(s.nodes[None]+m[...,:2],s.nz[None]+dz)
        elif s.pose:
            q=dict(dx=0,dy=0,dz=0,rx=0,ry=0,rz=0,sx=1,sy=1); q.update(s.pose(t,u)); q={a:np.broadcast_to(np.asarray(b,float),(F,)) for a,b in q.items()}; T[:,0]=unproject(s.nodes[0]+np.stack([q['dx'],q['dy']],1),s.nz[0]+q['dz']); K[:,0,0]=q['sx']; K[:,0,1]=q['sy']
            a,b,g=[np.radians(q[i]) for i in('rx','ry','rz')]; o=0*a; l=o+1; ca,sa,cb,sb,cg,sg=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(g),np.sin(g)
            X=np.stack([np.stack([l,o,o],-1),np.stack([o,ca,-sa],-1),np.stack([o,sa,ca],-1)],-2); Y=np.stack([np.stack([cb,o,sb],-1),np.stack([o,l,o],-1),np.stack([-sb,o,cb],-1)],-2); Z=np.stack([np.stack([cg,-sg,o],-1),np.stack([sg,cg,o],-1),np.stack([o,o,l],-1)],-2); R[:,0]=X@Y@Z      # spins in its own plane (rz) first, then tips over
        return T,R,K
    def posed(s,A,f):
        T,R,K=A; q,w=s.w; r=s.v[:,None]-unproject(s.nodes,s.nz)[q]; return np.einsum('vk,vki->vi',w,np.einsum('vkij,vkj->vki',R[f][q],r*K[f][q])+T[f][q])
# ---- movement helpers: all return (frames, points, 2)
def col(a): return np.asarray(a,float).reshape(-1,1) if np.ndim(a) else float(a)
def turn(P,c,deg,w=1.,at=None):
    """rotation around c by deg(t), + = clockwise on screen, with weight w per point. at: already moved positions"""
    p=P[None] if at is None else at; a=np.radians(col(deg))*w; d=p-np.array(c,float); return np.stack([d[...,0]*(np.cos(a)-1)-d[...,1]*np.sin(a),d[...,0]*np.sin(a)+d[...,1]*(np.cos(a)-1)],-1)
def shift(dx,dy,w): w=np.asarray(w,float); return np.stack(np.broadcast_arrays(col(dx)*w,col(dy)*w),-1)
def yaw(P,z,x0,deg,w=1.,z0=0.,axis=0):
    """real turn in depth around the vertical line x0 (axis=1: nod around the horizontal line y0): near parts slide one way, far parts the other. z = depth of the points. + turns the near side to the right (down)"""
    x=(P[:,axis]-x0)*U; d=-(np.asarray(z)-z0); a=np.radians(col(deg))*w; o=np.zeros((a.shape[0] if np.ndim(a) else 1,len(P),3)); o[...,axis]=(x*(np.cos(a)-1)+d*np.sin(a))/U; o[...,2]=x*np.sin(a)-d*(np.cos(a)-1); return o
def sum3(*m):
    """adds movements, with or without a depth part"""
    m=[q[None] if q.ndim==2 else q for q in m]; return sum(np.concatenate([q,np.zeros(q.shape[:2]+(1,))],-1) if q.shape[-1]==2 else q for q in m)
def swell(P,c,k,w=1.,ky=None): d=P-np.array(c,float); k=col(k); ky=k if ky is None else col(ky); return np.stack(np.broadcast_arrays(d[:,0]*k*w,d[:,1]*ky*w),-1)
def near(P,c,r,p=1.): d=np.linalg.norm((P-np.array(c,float))/np.broadcast_to(np.array(r,float),(2,)),axis=1); return ss(1-d)**p
def seg(P,a,b): a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[:,None]*d,axis=1),t
def grass(c,t,P,foot,tip,amp,ph=0.,k=(3,5),px=.004):
    """stems: fixed at y=foot, free at y=tip"""
    w=np.clip((foot-P[:,1])/(foot-tip),0,1.2)**1.6; T=t[:,None]; x=(np.sin(2*np.pi*(k[0]*T/c.T+ph-px*P[:,0]))*.65+np.sin(2*np.pi*(k[1]*T/c.T+ph*2-px*1.7*P[:,0]+.002*P[:,1]))*.35)*amp*w; return np.stack([x,np.abs(x)*.12],-1)
def tiles(card,name,tex,W_,k,y,z,n=1,x0=-70.,amp=0.,wave=2,tw=1,lift=None,**kw):
    """endless strip: n+1 copies of a picture that is W_ painting px wide and repeats, running to the right by n tiles per loop. amp: height of a swell travelling through it, `wave` humps per tile, passing tw times per loop; lift(t,u): extra height"""
    for i in range(n+1+int(x0+W_<1040)):      # one more copy when the strip would end inside the picture
        a=x0+(i-n)*W_
        def mv(t,u,P):
            tt=np.asarray(t,float); s=(tt/card.T)*n*W_; f=2*np.pi*(wave*(P[None,:,0]-x0)/W_-tw*tt[:,None]/card.T); o=np.zeros((len(tt),len(P),2)); o[...,0]=s[:,None]+amp*.7*np.cos(f); o[...,1]=amp*np.sin(f); 
            if lift is not None: o[...,1]-=np.broadcast_to(np.asarray(lift(t,u),float),(len(tt),))[:,None]
            return o
        card.layer(f'{name}{i}',tex,z,at=(a,y),k=k,move=mv,wrap=True,share=None if i==0 else f'{name}0',**kw)
def tileable(a,ov):
    """makes a picture (with alpha) repeat sideways: its last ov columns melt into its first ones"""
    w=a.shape[1]-ov; o=a[:,:w].copy(); m=ss(np.arange(ov)/ov)[None,:,None].astype(np.float32); p=lambda q: np.dstack([q[...,:3]*q[...,3:],q[...,3:]]); q=p(a[:,:ov])*m+p(a[:,w:])*(1-m); o[:,:ov]=np.dstack([q[...,:3]/np.maximum(q[...,3:],1e-4),q[...,3:]]); return o
def unkey(a):
    """cuts a picture painted on flat magenta"""
    k_=np.minimum(a[...,0],a[...,2])-a[...,1]; al=1-np.clip((k_-.10)/.55,0,1); al=np.where(k_>.65,0,al); c=(a-(1-al[...,None])*np.array([1.,0,1.]))/np.maximum(al,.15)[...,None]; ex=np.maximum(np.minimum(c[...,0],c[...,2])-c[...,1],0); c[...,0]-=ex; c[...,2]-=ex; return np.dstack([np.clip(c,0,1),al]).astype(np.float32)
# ---- picture helpers
def poly(p,soft=0.,k=1.,at=(0,0),sh=(H,W)): m=np.zeros(sh,np.float32); cv2.fillPoly(m,[np.round((np.array(p,float)-at)*k*8).astype(np.int32)],1.,cv2.LINE_AA,3); return G(m,soft) if soft else m
def rgba(c,a): return np.dstack([c[...,:3],np.clip(a,0,1)]).astype(np.float32)
def spread(c,known,s=(1.5,3,6,12,24,48,96)):
    """carries known colours outwards"""
    k=np.float32(known); o=c*k[...,None]; d=k>.5
    for q in s: a=G(c*k[...,None],q); w=G(k,q); n=(~d)&(w>.02); o[n]=(a/np.maximum(w,1e-6)[...,None])[n]; d=d|n
    return o
def match(a,ref,m,s=40.):
    """gives a the low-frequency colours that ref has where m=1 (for backgrounds painted anew)"""
    m=np.float32(m); w=np.maximum(G(m,s),1e-3)[...,None]; d=G((ref-a)*m[...,None],s)/w; return np.clip(a+d,0,1)
def noise(n,o=5,s0=4,seed=0):
    q=np.random.default_rng(seed); a=np.zeros((n,n),np.float32); w=1.
    for k in range(o): m=s0*2**k; g=q.normal(0,1,(m,m)).astype(np.float32); g=np.pad(g,2,mode='wrap'); r=int(np.ceil(n/m)); a+=w*cv2.resize(g,None,fx=r,fy=r,interpolation=cv2.INTER_CUBIC)[2*r:2*r+n,2*r:2*r+n]; w*=.55
    return a/a.std()
def matte(img,p,band=10,k=1.5,scale=.5,soft=None):
    """fine outline: p = hand-drawn outline(s) in painting px (list of polygons, or a mask at the size of img); inside a band around it the alpha is solved from the colours. -> alpha, clean foreground colours (size of img)"""
    from pymatting import estimate_alpha_cf,estimate_foreground_ml
    h,w=img.shape[:2]; m=p if isinstance(p,np.ndarray) and p.shape==(h,w) else np.clip(sum(poly(q,0,k,sh=(h,w)) for q in p),0,1); r=max(int(band*k),2); e=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)); tri=np.full((h,w),.5,np.float32); tri[cv2.erode(np.float32(m>.5),e)>.5]=1; tri[cv2.dilate(np.float32(m>.5),e)<.5]=0
    x=np.where((tri>0).any(0))[0]; y=np.where((tri>0).any(1))[0]; b=np.s_[max(y[0]-20,0):y[-1]+20,max(x[0]-20,0):x[-1]+20]; I=cv2.resize(img[b],None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA).astype(np.float64); T=cv2.resize(tri[b],(I.shape[1],I.shape[0]),interpolation=cv2.INTER_NEAREST).astype(np.float64)
    a=estimate_alpha_cf(np.clip(I,0,1),T,laplacian_kwargs=dict(epsilon=1e-5)); A=np.zeros((h,w),np.float32); A[b]=np.clip(cv2.resize(a.astype(np.float32),(img[b].shape[1],img[b].shape[0]),interpolation=cv2.INTER_CUBIC),0,1); A[tri==1]=1; A[tri==0]=0; A=np.clip((A-.05)/.9,0,1); F=img.copy(); F[b]=estimate_foreground_ml(np.clip(img[b],0,1).astype(np.float64),A[b].astype(np.float64)).astype(np.float32); return A,F
def show(l,bg=(.25,.6,.3)): return l[...,:3]*l[...,3:]+np.array(bg)*(1-l[...,3:])
def rd(n): a=cv2.imread('src/'+n+'.png',-1); assert a is not None,n; return a[...,:3].astype(np.float32)/255
def plate(art,bg,m,grow=16,soft=7,k=1.5):
    """background: the painting itself wherever the cut-out parts (mask m) do not touch it, the repainted one only behind them"""
    r=int(grow*k); q=G(cv2.dilate(np.float32(m>.3),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))),soft*k)[...,None]; q=np.clip(q*1.5-.25,0,1); return art*(1-q)+bg*q
