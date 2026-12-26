"""preview: python render.py <card dir> sheet out.jpg i|l t1,t2.. [height] [cols] [layers+..] [x0,y0,x1,y1]  |  video out.mp4 [height]"""
import numpy as np,cv2,sys,os,subprocess,numba as nb
from concurrent.futures import ThreadPoolExecutor as TX
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import kit
F_=1/np.tan(np.radians(12.5)); ASP=.65625
@nb.njit(cache=True,fastmath=True,nogil=True)
def draw(fb,sx,sy,iw,uv,tris,tex,opa,cr,cg,cb,add):
    H,W=fb.shape[:2]; th,tw=tex.shape[:2]; tint=(cb,cg,cr)
    for t in range(tris.shape[0]):
        a,b,c=tris[t]; x0,y0,x1,y1,x2,y2=sx[a],sy[a],sx[b],sy[b],sx[c],sy[c]; A=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if A==0: continue
        mnx=max(int(np.ceil(min(x0,x1,x2)-.5)),0); mxx=min(int(np.floor(max(x0,x1,x2)-.5)),W-1); mny=max(int(np.ceil(min(y0,y1,y2)-.5)),0); mxy=min(int(np.floor(max(y0,y1,y2)-.5)),H-1); iA=1/A
        for y in range(mny,mxy+1):
            py=y+.5
            for x in range(mnx,mxx+1):
                px=x+.5; w0=((x1-px)*(y2-py)-(x2-px)*(y1-py))*iA; w1=((x2-px)*(y0-py)-(x0-px)*(y2-py))*iA; w2=1-w0-w1
                if w0<0 or w1<0 or w2<0: continue
                if (w0==0 and (y2-y1>0 or (y2==y1 and x2<x1))) or (w1==0 and (y0-y2>0 or (y0==y2 and x0<x2))) or (w2==0 and (y1-y0>0 or (y1==y0 and x1<x0))): continue
                q0,q1,q2=w0*iw[a],w1*iw[b],w2*iw[c]; s=1/(q0+q1+q2); u=min(max((q0*uv[a,0]+q1*uv[b,0]+q2*uv[c,0])*s-.5,0.),tw-1.001); v=min(max((q0*uv[a,1]+q1*uv[b,1]+q2*uv[c,1])*s-.5,0.),th-1.001)
                ui=int(u);vi=int(v);fu=u-ui;fv=v-vi; k0=(1-fu)*(1-fv);k1=fu*(1-fv);k2=(1-fu)*fv;k3=fu*fv
                al=0. if add else (k0*tex[vi,ui,3]+k1*tex[vi,ui+1,3]+k2*tex[vi+1,ui,3]+k3*tex[vi+1,ui+1,3])*opa
                for ch in range(3): fb[y,x,ch]=(k0*tex[vi,ui,ch]+k1*tex[vi,ui+1,ch]+k2*tex[vi+1,ui,ch]+k3*tex[vi+1,ui+1,ch])*opa*tint[ch]+(1-al)*fb[y,x,ch]
def project(v,W,H): d=kit.CAM+v[:,2]; s=F_/d; return ((v[:,0]*s/ASP*.5+.5)*W).astype(np.float64),((.5-v[:,1]*s*.5)*H).astype(np.float64),(1/d).astype(np.float64)
def tilt(v,rx,ry):
    rx,ry=np.radians([rx,ry]); c,s=np.cos(ry),np.sin(ry); x=v[:,0]*c+v[:,2]*s; z=-v[:,0]*s+v[:,2]*c; c,s=np.cos(rx),np.sin(rx); return np.stack([x,v[:,1]*c-z*s,v[:,1]*s+z*c],1)
class View:
    def __init__(s,card,h):
        s.c=card; s.h=h; s.w=int(h*ASP)//2*2; s.T={}; s.A={}
        for l in card.L:
            l.build(); k=min(1.,h/1424*1.4/l.k); t=l.tex; p=np.dstack([t[...,:3]*t[...,3:],t[...,3:]]); q=cv2.resize(p,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else p; s.T[l.name]=(np.ascontiguousarray(q),l.uv*[q.shape[1]/t.shape[1],q.shape[0]/t.shape[0]])
            for c in 'il': s.A[l.name,c]=s.A[l.like,c] if l.like else l.animate(c)
    def frame(s,c,t,only=None,ang=(0,0)):
        f=t*30; n=len(s.c.times(c)[0])-1; f=min(f,n-1e-6); i=int(f); a=f-i; W,H=s.w,s.h; fb=np.zeros((H,W,3),np.float32)
        for l in s.c.L:
            if only and l.name not in only: continue
            v=l.posed(s.A[l.name,c],i); v=v if a<1e-3 else v*(1-a)+l.posed(s.A[l.name,c],i+1)*a; o=1.
            if ang!=(0,0): v=tilt(v,*ang)
            if l.trk: q=s.c.tr[l.trk][0 if c=='i' else 1]; o=q[i]*(1-a)+q[i+1]*a
            tx,uv=s.T[l.name]; x,y,w=project(v,W,H); draw(fb,x,y,w,uv,l.tri,tx,float(o),*[float(q) for q in l.tint],l.mode=='add')
        return np.uint8(np.clip(fb,0,1)*255)
def card(d): sys.path.insert(0,os.path.abspath(d)); os.chdir(d); os.makedirs('preview',exist_ok=True); os.makedirs('out',exist_ok=True); import card as C; return C.card
if __name__=='__main__':
    a=sys.argv; C=card(a[1])
    if a[2]=='sheet':
        c=a[4]; ts=[float(q) for q in a[5].split(',')]; h=int(a[6]) if len(a)>6 else 460; n=int(a[7]) if len(a)>7 else 6; on=a[8].split('+') if len(a)>8 and a[8]!='all' else None; V=View(C,h); V.frame(c,0.); b=[int(q) for q in a[9].split(',')] if len(a)>9 else None
        def one(t):
            f=V.frame(c,t,on)
            if b: k=h/1424; f=f[int(b[1]*k):int(b[3]*k),int(b[0]*k):int(b[2]*k)]
            return cv2.putText(f.copy(),f'{c} {t:.2f}',(6,18),0,.5,(0,255,255),1,cv2.LINE_AA)
        o=list(TX(8).map(one,ts))
        while len(o)%n: o.append(o[0]*0)
        cv2.imwrite('preview/'+a[3],np.vstack([np.hstack(o[i:i+n]) for i in range(0,len(o),n)]),[1,91])
    else:
        h=int(a[4]) if len(a)>4 else 640; V=View(C,h); V.frame('l',0.); J=[('i',f/30) for f in range(C.NI)]+[('l',f/30) for f in range(C.N)]*2; k=dict.fromkeys(J); u=dict(zip(k,TX(10).map(lambda q: V.frame(*q),k)))
        e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{V.w}x{h}','-r','30','-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','preview/'+a[3]],stdin=subprocess.PIPE)
        for q in J: e.stdin.write(u[q].tobytes())
        e.stdin.close(); e.wait()
