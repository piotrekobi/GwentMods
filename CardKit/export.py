"""python export.py <card dir>: packs the atlases, writes out/rig.npz (for Blender) and out/card.json (for Unity)"""
import numpy as np,cv2,json,os,sys
import render,kit; C=render.card(sys.argv[1]); S=2048
def pack(names,k):
    it=[]
    for l in names:
        if l.share: continue      # same picture as another layer: stored once
        x0,y0,x1,y1=l.crop; s=min(l.res*k/l.k,1.6); it.append((l,max(2,round((x1-x0)*s)),max(2,round((y1-y0)*s))))
    for key in(lambda i:-max(i[1:]),lambda i:-i[1]*i[2],lambda i:-min(i[1:])):
        free=[(0,0,S,S)]; out=[]; ok=True
        for l,w_,h_ in sorted(it,key=key):
            c=[]
            for f in free:
                for r in(0,1):
                    w,h=((h_,w_) if r else (w_,h_)); w+=4; h+=4
                    if w<=f[2] and h<=f[3]: c.append((min(f[2]-w,f[3]-h),max(f[2]-w,f[3]-h),f[0],f[1],w,h,r))
            if not c: ok=False; break
            _,_,x,y,w,h,r=min(c); out.append((l,w_,h_,x,y,r)); nf=[]
            for a,b,c_,d in free:
                if x>=a+c_ or x+w<=a or y>=b+d or y+h<=b: nf.append((a,b,c_,d)); continue
                if x>a: nf.append((a,b,x-a,d))
                if x+w<a+c_: nf.append((x+w,b,a+c_-x-w,d))
                if y>b: nf.append((a,b,c_,y-b))
                if y+h<b+d: nf.append((a,y+h,c_,b+d-y-h))
            free=[f for i,f in enumerate(nf) if not any(j!=i and g[0]<=f[0] and g[1]<=f[1] and g[0]+g[2]>=f[0]+f[2] and g[1]+g[3]>=f[1]+f[3] and (g!=f or j<i) for j,g in enumerate(nf))]
        if ok: return out
for l in C.L: l.build()
UV={}; groups=list(dict.fromkeys(l.atlas for l in C.L)); assert 'main' in groups
for g in groups:
    n=[l for l in C.L if l.atlas==g]; assert len({l.mode=='std' for l in n})==1,'std and fx layers need different atlases'; std=n[0].mode=='std'; k=1.62; o=None
    while o is None: k-=.02; o=pack(n,k)
    A=np.zeros((S,S,4),np.float32)
    for l,w,h,x,y,r in o:
        x0,y0,x1,y1=l.crop; t=l.tex[y0:y1,x0:x1]
        if std: t=np.dstack([t[...,:3]*t[...,3:],t[...,3:]])
        elif l.mode=='add': c=t[...,:3]*t[...,3:]; m=c.max(-1,keepdims=True); t=np.dstack([c/np.maximum(m,1e-4),np.sqrt(np.clip(m,0,1))])      # AdditiveAlpha squares the alpha
        q=cv2.resize(t,(w,h),interpolation=cv2.INTER_AREA if w<=x1-x0 else cv2.INTER_CUBIC); uv=np.clip((l.uv-[x0,y0])*[w/(x1-x0),h/(y1-y0)],.5,[w-.5,h-.5])
        if r: q=np.rot90(q,-1); uv=np.stack([q.shape[1]-uv[:,1],uv[:,0]],1)
        A[y:y+q.shape[0],x:x+q.shape[1]]=q; UV[l.name]=(uv+[x,y])/S
    print(f'{g}: {k:.2f} texels per painting pixel, {(A[...,3]>0).mean():.0%} used'); cv2.imwrite(f'out/{g}.png',np.round(np.clip(A,0,1)*255).astype(np.uint8)); cv2.imwrite(f'preview/atlas_{g}.jpg',np.uint8(np.clip(A[...,:3]*(1 if std else A[...,3:])+np.array([.5,.3,.5])*(1-A[...,3:]),0,1)*255)[::2,::2])
for l in C.L:
    if l.share: UV[l.name]=UV[l.share]; assert len(UV[l.name])==len(l.uv)
names=['root']; rest=[np.zeros(3)]; idx={}; an={}
for l in C.L:
    if not l.own: continue
    an[l.name]=[l.animate(c) for c in 'il']; r0=kit.unproject(l.nodes,l.nz); st=np.ones(len(l.names),bool)
    for T,R,K in an[l.name]: st&=(np.abs(T-r0).max((0,2))<.0025)&(np.abs(R-np.eye(3)).max((0,2,3))<1e-6)&(np.abs(K-1).max((0,2))<1e-6)
    ix=np.zeros(len(l.names),int); ix[~st]=np.arange((~st).sum())+len(names); idx[l.name]=(ix,~st)      # points that never move need no bone of their own: the root holds them
    names+=[n for n,m in zip(l.names,~st) if m]; rest+=list(r0[~st])
o=dict(names=np.array(names),rest=np.array(rest),layers=np.array([l.name for l in C.L])); nb=len(names)
for q,(c,key) in enumerate((('i','intro'),('l','loop'))):
    F=len(C.times(c)[0]); T=np.zeros((F,nb,3)); R=np.broadcast_to(np.eye(3),(F,nb,3,3)).copy(); K=np.ones((F,nb,3))
    for l in C.L:
        if l.own: ix,m=idx[l.name]; T[:,ix[m]],R[:,ix[m]],K[:,ix[m]]=[x[:,m] for x in an[l.name][q]]
    o[key+'_t'],o[key+'_r'],o[key+'_s']=T,R,K
for k,tol in(('t',.02),('r',.02),('s',.02)):
    wr=np.zeros(nb,bool); [wr.__setitem__(idx[l.name][0],True) for l in C.L if l.wrap and l.own]; wr[0]=False; a=np.abs(o['loop_'+k][0]-o['loop_'+k][-1]).reshape(nb,-1).max(1); b=np.abs(o['loop_'+k][0]-o['intro_'+k][-1]).reshape(nb,-1).max(1); a[wr]=0; b[wr]=0; assert a.max()<tol,('the loop does not close at',names[a.argmax()],a.max(),k); assert b.max()<tol,('the intro does not end in the loop at',names[b.argmax()],b.max(),k)
    g=~wr; o['intro_'+k][-1][g]=o['loop_'+k][0][g]; o['loop_'+k][-1][g]=o['loop_'+k][0][g]
for l in C.L: q,w=l.w; n=l.name; o[n+'_v']=l.v; o[n+'_uv']=UV[n]; o[n+'_tri']=l.tri; o[n+'_bi']=idx[l.like or n][0][q]; o[n+'_bw']=w
np.savez('out/rig.npz',**o); open('out/rest.txt','w').write('\n'.join(f'{n} {x:.5f} {y:.5f} {z:.5f}' for n,(x,y,z) in zip(names,rest)))
r=lambda a: [round(float(v),4) for v in a]
J=dict(id=C.id,intro=C.NI,loop=C.N,tiltY=C.tilt[0],tiltX=C.tilt[1],shakeX=C.shake[0] if C.shake else '',shakeY=C.shake[1] if C.shake else '',atlases=groups,tracks=[dict(name=n,intro=r(a),loop=r(b)) for n,(a,b) in C.tr.items()],layers=[dict(name=l.name,mode=l.mode,atlas=l.atlas,tint=r(l.tint),track=l.trk or '') for l in C.L],particles=[{k:(r(v) if isinstance(v,(tuple,list,np.ndarray)) else v) for k,v in p.items()} for p in C.fx])
for p in J['particles']:
    q=kit.unproject([p.pop('at')],[p.pop('z')])[0]; p['pos']=r(q); p['bone']=p.get('bone',''); names_=[l['name'] for l in J['layers']]; p['after']=names_.index(p['after']); assert not p['bone'] or p['bone'] in names,p['bone']; assert os.path.exists('tex/'+p['tex']+'.png') or os.path.exists('../../tex/'+p['tex']+'.png'),p['tex']
json.dump(J,open('out/card.json','w')); print(sum(len(l.v) for l in C.L),'verts',nb,'bones',len(C.L),'layers')
