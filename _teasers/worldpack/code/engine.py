import numpy as np, ctypes, os, time
from scipy import ndimage as ndi
import blocks as BK, textures as TXM
HERE=os.path.dirname(os.path.abspath(__file__)); DATA=os.path.join(HERE,'..','data')
F=np.float32; vp=lambda a:a.ctypes.data_as(ctypes.c_void_p)
class Box(ctypes.Structure): _fields_=[('b',ctypes.c_float*6),('tex',ctypes.c_int*6)]
class Model(ctypes.Structure): _fields_=[('kind',ctypes.c_int),('nbox',ctypes.c_int),('opaque',ctypes.c_int),('flags',ctypes.c_int),('top',ctypes.c_float),('tex',ctypes.c_int*6),('box',Box*6)]
def sky_table(sun,H=64,Wd=128):
    # Rayleigh + Mie + ozone single scattering, integrated numerically
    Re,Ra=6360e3,6420e3; bR=np.array([5.802,13.558,33.1])*1e-6; bM=np.array([1.,1.,1.])*3.996e-6; bMe=bM*1.11; bO=np.array([.650,1.881,.085])*1e-6; hR,hM=8000.,1200.
    el=(np.arange(H)/(H-1)-.5)*np.pi; az=(np.arange(Wd)+.5)/Wd*2*np.pi-np.pi; E,A=np.meshgrid(el,az,indexing='ij'); d=np.stack([np.cos(E)*np.cos(A),np.sin(np.maximum(E,.004)),np.cos(E)*np.sin(A)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); o=np.array([0,Re+200.,0])
    def exitd(p,v): b=(p*v).sum(-1); c=(p*p).sum(-1)-Ra**2; return -b+np.sqrt(np.maximum(b*b-c,0))
    def dens(p): h=np.maximum(np.linalg.norm(p,axis=-1)-Re,0); return np.exp(-h/hR),np.exp(-h/hM),np.maximum(0,1-np.abs(h-25e3)/15e3)
    def tau(p,v,n=16):
        L=exitd(p,v); s=(np.arange(n)+.5)/n; q=p[...,None,:]+v[...,None,:]*(L[...,None]*s)[...,None]; r,m,z=dens(q); ds=L/n; return r.sum(-1)*ds,m.sum(-1)*ds,z.sum(-1)*ds
    n=40; L=exitd(o+0*d,d); s=((np.arange(n)+.5)/n)**2; ds=(((np.arange(n)+1)/n)**2-(np.arange(n)/n)**2); acc=np.zeros(d.shape); tr=tm=to=0; mu=(d*sun).sum(-1); pR=3/(16*np.pi)*(1+mu**2); g=.80; pM=3/(8*np.pi)*((1-g*g)*(1+mu**2))/((2+g*g)*(1+g*g-2*g*mu)**1.5)
    for i in range(n):
        p=o+d*(L*s[i])[...,None]; r,m,z=dens(p); dl=L*ds[i]; tr=tr+r*dl; tm=tm+m*dl; to=to+z*dl; sr,sm,so=tau(p,np.broadcast_to(sun,p.shape)); T=np.exp(-(bR*(tr+sr)[...,None]+bMe*(tm+sm)[...,None]+bO*(to+so)[...,None])); acc+=T*((bR*r[...,None]*pR[...,None]+bM*m[...,None]*pM[...,None])*dl[...,None])
    sr,sm,so=tau(o,sun); Ts=np.exp(-(bR*sr+bMe*sm+bO*so)); return acc,Ts
class Engine:
    def __init__(s,world=os.path.join(DATA,'world.npz'),sun_az=0.,sun_el=42.,ratio=4.3):
        s.L=ctypes.CDLL(os.path.join(HERE,'core4.so')); q=np.load(world); s.W=q['W'].astype(np.uint16).copy(); s.GT=q['GT'].astype(F).copy(); s.torch=q['torches'].astype(F); s.T=q['T']; s.NY,s.NZ,s.NX=s.W.shape
        a=np.radians(sun_az); e=np.radians(sun_el); s.sun=np.array([np.cos(e)*np.sin(a),np.sin(e),-np.cos(e)*np.cos(a)],F)   # azimuth from north (-z), clockwise
        sk,Ts=sky_table(s.sun.astype(float)); H,Wd=sk.shape[:2]; el=(np.arange(H)/(H-1)-.5)*np.pi; dw=np.cos(el)*(np.pi/(H-1))*(2*np.pi/Wd); up=np.maximum(np.sin(el),0); Eh=(sk*(up*dw)[:,None,None]).sum((0,1)); sc=1.12/Eh.mean(); sk=sk*sc; gm=sk.mean(-1,keepdims=True); sk=sk*.72+gm*.28; below=el<0; sk[below]=np.array([.10,.105,.10])*.9; s.sky=sk.astype(F).copy()
        c=Ts/Ts.max(); c=c*.80+.20; s.suni=(c*ratio).astype(F);
        s.TX,s.TE=TXM.pack(); al=np.minimum(s.TX[...,3:],1); av=(s.TX[...,:3]*al).sum((1,2))/np.maximum(al.sum((1,2)),1); s.TAV=av.astype(F).copy(); s.TM=np.array([BK.TINT.get(i,0) for i in range(len(s.TX))],np.int32)
        s.MD=(Model*len(BK.M))()
        for i,m in enumerate(BK.M):
            x=s.MD[i]; x.kind=m['kind']; x.nbox=len(m['boxes']); x.opaque=int(m['opaque'] and m['kind']==1 and m['top']>=1); x.flags=m['flags']; x.top=m['top']
            for k in range(6): x.tex[k]=(m['tex'] or [0]*6)[k]
            for j,(b,t) in enumerate(m['boxes']):
                for k in range(6): x.box[j].b[k]=b[k]; x.box[j].tex[k]=t[k]
        assert s.L.sizeof_model()==ctypes.sizeof(Model); s.update()
    def update(s):
        W=s.W; em=W==0; d=ndi.distance_transform_cdt(np.pad(em,0),'chessboard') if em.any() else em; s.DF=np.clip(d,0,250).astype(np.uint8); s.DF[~em]=0
        kind=np.array([m['kind'] for m in BK.M]); op=np.array([m['opaque'] and m['kind']==1 and m['top']>=1 for m in BK.M]); K=kind[W]; O=np.pad(op[W],1,constant_values=False); c=K==1; ex=np.zeros(W.shape+(6,),bool); I=slice(1,-1)
        ex[...,0]=c&~O[I,I,:-2]; ex[...,1]=c&~O[I,I,2:]; ex[...,2]=c&~O[:-2,I,I]; ex[...,3]=c&~O[2:,I,I]; ex[...,4]=c&~O[I,:-2,I]; ex[...,5]=c&~O[I,2:,I]; ex[0,...,2]=False
        s.flist=np.where(ex.ravel())[0].astype(np.int32); s.FI=np.full(ex.size,-1,np.int32); s.FI[s.flist]=np.arange(len(s.flist)); s.plist=np.where((K.ravel()>=2))[0].astype(np.int32); s.PI=np.full(W.size,-1,np.int32); s.PI[s.plist]=np.arange(len(s.plist))
        n=len(s.flist); s.LM=np.zeros(n*16*9,F); s.SV=np.zeros(n*256,np.uint8); s.PB=np.zeros(max(len(s.plist),1)*54,F); s.bind(); print('faces',n,'probes',len(s.plist))
    def bind(s):
        s.L.setup(s.NX,s.NY,s.NZ,vp(s.W),vp(s.DF),s.MD,len(BK.M),vp(s.TX),vp(s.TE),vp(s.TAV),vp(s.TM),len(s.TX),vp(s.GT),vp(s.FI),vp(s.LM),vp(s.SV),vp(s.PI),vp(s.PB),vp(s.sky),s.sky.shape[0],s.sky.shape[1],vp(s.sun),vp(s.suni))
        s.tl=np.hstack([s.torch,np.tile(np.array([1.,.52,.17],F)*2.6,(len(s.torch),1))]).astype(F).copy(); s.L.set_torches(vp(s.tl),len(s.tl))
    def bake(s,spp=64,sspp=8,cache=None):
        if cache and os.path.exists(cache):
            q=np.load(cache);
            if len(q['LM'])==len(s.LM) and np.allclose(q['sun'],s.sun): s.LM[:]=q['LM']; s.SV[:]=q['SV']; s.PB[:]=q['PB']; print('bake cached'); return
        t=time.time(); s.L.bake_faces(vp(s.flist),len(s.flist),spp,sspp,1); s.L.bake_probes(vp(s.plist),len(s.plist),max(spp//2,16)); s.smooth(); print('bake',round(time.time()-t,1),'s')
        if cache: np.savez(cache,LM=s.LM,SV=s.SV,PB=s.PB,sun=s.sun)
    def smooth(s):
        # average light at vertices shared by coplanar neighbours (removes seams and noise)
        id=s.flist//6; f=s.flist%6; gx=id%s.NX; gy=id//(s.NX*s.NZ); gz=(id//s.NX)%s.NZ; a=np.arange(4)/3; vv,uu=np.meshgrid(a,a,indexing='ij'); u=uu.ravel()[None]; v=vv.ravel()[None]; n=len(id); o=np.ones((1,16)); top=np.array([m['top'] for m in BK.M])[s.W.ravel()[id]]
        X=np.where((f==0)[:,None],0*o,np.where((f==1)[:,None],o,np.where((f==4)[:,None],1-u,u)))+gx[:,None]; Yy=np.where((f==2)[:,None],0*o,np.where((f==3)[:,None],o,1-v))+gy[:,None]; Zz=np.where((f==4)[:,None],0*o,np.where((f==5)[:,None],o,np.where((f==0)[:,None],u,np.where((f==1)[:,None],1-u,v))))+gz[:,None]
        key=((np.round(X*3).astype(np.int64)*4096+np.round(Yy*3).astype(np.int64))*4096+np.round(Zz*3).astype(np.int64))*8+f[:,None]; uq,inv=np.unique(key.ravel(),return_inverse=True); L=s.LM.reshape(-1,9); cnt=np.bincount(inv)
        for k in range(9): L[:,k]=(np.bincount(inv,L[:,k])/cnt)[inv]
    def render(s,cam,R,H,Wd,f,spp=4,w=(1,1,1,1,1,1,.05,.05,.05),bg=(.82,.87,.90),t=0.,sky=None):
        im=np.zeros((H,Wd,3),F); dp=np.zeros((H,Wd),F); b=np.array(sky if sky is not None else list(bg)*2,F).ravel().copy(); s.L.render(H,Wd,ctypes.c_float(f),vp(np.array(cam,F)),vp(np.array(R,F).ravel().copy()),spp,vp(np.array(w,F)),vp(b),vp(im),vp(dp),ctypes.c_float(t),int(sky is not None)); return im,dp
def look(eye,at,roll=0.):
    e=np.array(eye,float); f=np.array(at,float)-e; f/=np.linalg.norm(f); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); return np.stack([r,np.cross(r,f),f])
def Ryaw(y): return np.array([[np.cos(y),0,-np.sin(y)],[0,1,0],[-np.sin(y),0,-np.cos(y)]])
def tonemap(x,ev=0.):
    # AgX-style: log encoding, inset matrix, sigmoid
    x=np.maximum(x*2.**ev,1e-10); A=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]]); y=x@A.T; y=np.clip((np.log2(y)+12.47393)/(4.026069+12.47393),0,1); y2=y*y; y4=y2*y2; z=15.5*y4*y2-40.14*y4*y+31.96*y4-6.868*y2*y+.4298*y2+.1191*y-.00232
    lum=(z@np.array([.2126,.7152,.0722]))[...,None]; z=np.maximum(z,0)**1.06; lum=(z@np.array([.2126,.7152,.0722]))[...,None]; z=lum+1.16*(z-lum); B=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]]); return np.clip(z@B.T,0,1)
