import json
from engine import *
try:
    import cv2
except ImportError:
    import film_io as cv2



CLIP='ABCA_50_05-06_22-59-05'; TT=1138; STRIDE=28; FAR=30.; TAN=float(np.tan(np.radians(37.5)))
TRAJ=np.load(os.path.join(DATA,'trajectory.npy')).astype(float)      # x, y, z, yaw of every frame of the walk
K=np.array([12,94,230,437,516,632,700,945,1000,1070]) if 'KSET' not in os.environ else np.array(json.loads(os.environ['KSET']))   # sparse stops along the real walk
POSE=np.vstack([TRAJ[K],TRAJ[TT:TT+1]]); NH=len(K)
def inside(P,p,far=FAR):
    R=Ryaw(p[3]); d=P-p[:3]; a=d@R.T; return (np.abs(a[:,0])<=a[:,2]*TAN)&(np.abs(a[:,1])<=a[:,2]*TAN)&((d*d).sum(1)<=far*far)
def sample(p,M,seed=11):
    # uniform in volume by rejection from the ball
    g=np.random.default_rng(seed); out=[]; n=0
    while n<M:
        v=g.normal(size=(M*8,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); P=p[:3]+v*(FAR*g.random(M*8)**(1/3))[:,None]; P=P[inside(P,p)]; out.append(P); n+=len(P)
    return np.concatenate(out)[:M]
PTS=sample(POSE[-1],10000); INS=np.stack([inside(PTS,POSE[i]) for i in range(NH)]); O=INS.mean(1); DT=(TT-K)/TT; S=1.0*O-0.2*DT; RANK=np.argsort(-S); LEVEL=np.full(NH,3); NP=7; LEVEL[RANK[:1]]=0; LEVEL[RANK[1:3]]=1; LEVEL[RANK[3:7]]=2
lin=lambda c:np.where(np.asarray(c,float)<=.04045,np.asarray(c,float)/12.92,((np.asarray(c,float)+.055)/1.055)**2.4)
srgb=lambda c:np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,0)**(1/2.4)-.055)
class Vol(ctypes.Structure): _fields_=[('p',ctypes.c_float*3),('R',ctypes.c_float*9),('tx',ctypes.c_float),('ty',ctypes.c_float),('far',ctypes.c_float),('col',ctypes.c_float*3),('dens',ctypes.c_float),('surf',ctypes.c_float),('ground',ctypes.c_float),('grid',ctypes.c_float),('line',ctypes.c_float),('isect',ctypes.c_int),('op',ctypes.c_float),('ic',ctypes.c_float*3),('id',ctypes.c_float)]
class Card(ctypes.Structure): _fields_=[('c0',ctypes.c_float*3),('c1',ctypes.c_float*3),('r',ctypes.c_float*3),('u',ctypes.c_float*3),('hw',ctypes.c_float),('hh',ctypes.c_float),('tex',ctypes.c_int),('bcol',ctypes.c_float*3),('bw',ctypes.c_float),('gain',ctypes.c_float),('op',ctypes.c_float),('cells',ctypes.c_float),('gridn',ctypes.c_float),('grida',ctypes.c_float),('gauge',ctypes.c_float),('gcol',ctypes.c_float*3),('noise',ctypes.c_float),('sat',ctypes.c_float),('bb',ctypes.c_int*4),('tcol',ctypes.c_float*3),('tfill',ctypes.c_float),('veil',ctypes.c_float),('gh',ctypes.c_float)]
def mips(im):  # im 256x256x3 display-linear
    L=[]; a=im.astype(F)
    while True:
        L.append(a.ravel());
        if a.shape[0]==1: break
        a=a.reshape(a.shape[0]//2,2,a.shape[1]//2,2,3).mean((1,3))
    return np.concatenate(L)
DAY=np.array([1,1,1,1,1,1,.05,.05,.05],F)
SKYH=lin([.735,.885,.935]); SKYZ=lin([.500,.745,.925])
SHOW=[]
class Film:
    def __init__(s,E,H=1080,W=1920):
        s.E=E; s.H=H; s.W=W; s.T,s.I=memory_frames(E); s.noi=np.random.default_rng(3).normal(size=(28,28,3)).astype(F); s.L=E.L; assert s.L.sizeof_vol()==ctypes.sizeof(Vol) and s.L.sizeof_card()==ctypes.sizeof(Card)
        s.img=np.zeros((H,W,3),F); s.glow=np.zeros((H,W,3),F); s.dep=np.zeros((H,W),F); s.mask=np.zeros((H,W),F); s.vols=[]; s.cards=[]
    def begin(s,cam,R,f): s.cam=np.array(cam,F).copy(); s.R=np.array(R,F).ravel().copy(); s.f=float(f); s.vols=[]; s.cards=[]
    def vol(s,pose,far,col,dens=.03,surf=.10,ground=.8,grid=.0,line=1.,isect=-1,tan=TAN,R=None,op=1.,ic=(1,1,1),idn=0.):
        v=Vol(); v.p[:]=list(map(float,pose[:3])); v.R[:]=list(map(float,(Ryaw(pose[3]) if R is None else R).ravel())); v.tx=v.ty=tan; v.far=far; v.col[:]=list(map(float,col)); v.dens=dens; v.surf=surf; v.ground=ground; v.grid=grid; v.line=line; v.isect=isect; v.op=op; v.ic[:]=list(map(float,ic)); v.id=idn; s.vols.append(v); return len(s.vols)-1
    def card(s,c,r,u,hw,tex,bcol,bw,op=1.,gain=1.,cells=0,gridn=14,grida=0.,gauge=-1,gcol=(1,1,1),noise=0.,sat=1.,c1=None,hh=None,tcol=(0,0,0),tfill=0.,veil=0.,gh=.075):
        if op<=.003: return
        k=Card(); c=np.asarray(c,float); c1=c if c1 is None else np.asarray(c1,float); k.c0[:]=list(c); k.c1[:]=list(c1); k.r[:]=list(map(float,r)); k.u[:]=list(map(float,u)); k.hw=hw; k.hh=hw if hh is None else hh; k.tex=tex; k.bcol[:]=list(map(float,bcol)); k.bw=bw; k.gain=gain; k.op=op; k.cells=cells; k.gridn=gridn; k.grida=grida; k.gauge=gauge; k.gcol[:]=list(map(float,gcol)); k.noise=noise; k.sat=sat; k.tcol[:]=list(map(float,tcol)); k.tfill=tfill; k.veil=veil; k.gh=gh
        xs=[];ys=[];bad=False
        for cc in (c,c1):
            for a in (-1,1):
                for b in (-1,1):
                    q=s.R.reshape(3,3)@(cc+np.asarray(r)*(k.hw+bw)*a+np.asarray(u)*(k.hh+bw)*b-s.cam)
                    if q[2]<.05: bad=True; continue
                    xs.append(s.W/2+s.f*q[0]/q[2]); ys.append(s.H/2-s.f*q[1]/q[2])
        if bad: k.bb[:]=[0,0,s.W-1,s.H-1]
        else: k.bb[:]=[int(max(min(xs)-2,0)),int(max(min(ys)-2,0)),int(min(max(xs)+2,s.W-1)),int(min(max(ys)+2,s.H-1))]
        if k.bb[0]<=k.bb[2] and k.bb[1]<=k.bb[3]: s.cards.append(k)
    def trace(s,w,ev,bg,t=0.,spp=8,icol=(1,1,1),idens=0.,sky=0.,back=None):
        V=(Vol*max(len(s.vols),1))(*s.vols); C=(Card*max(len(s.cards),1))(*s.cards); w=np.array(w,F).copy(); bg=np.concatenate([np.array(bg,F).ravel(),SKYH.astype(F),SKYZ.astype(F)]).astype(F).copy(); ic=np.array(icol,F).copy()
        s.L.frame(s.H,s.W,ctypes.c_float(s.f),vp(s.cam),vp(s.R),spp,vp(w),ctypes.c_float(2.**ev),vp(bg),ctypes.c_float(t),V,len(s.vols),vp(ic),ctypes.c_float(idens),C,len(s.cards),vp(s.T),ctypes.c_size_t(s.T.shape[1]),vp(s.noi),vp(s.img),vp(s.glow),vp(s.dep),ctypes.c_float(sky),None if back is None else vp(back[0]),None if back is None else vp(back[1]),vp(s.mask))
    def line(s,pts,col,px=2.,op=1.,hid=.25,dash=0.,phase=0.,gk=.25):
        p=np.ascontiguousarray(np.array(pts,F)); s.L.line3(s.H,s.W,ctypes.c_float(s.f),vp(s.cam),vp(s.R),vp(p),len(p),vp(np.array(col,F)),*[ctypes.c_float(float(v)) for v in (px*s.H/1080,op,hid,dash,phase,1.)],vp(s.dep),vp(s.img),vp(s.glow),ctypes.c_float(gk))
    def dots(s,pts,cols,rad,op,rmin=.8,rmax=40.,hid=.15,square=0,gk=.3,mask=False):
        p=np.ascontiguousarray(np.array(pts,F).reshape(-1,3)); n=len(p); c=np.ascontiguousarray(np.broadcast_to(np.array(cols,F),(n,3)).copy()); r=np.broadcast_to(np.array(rad,F),(n,)).copy(); o=np.broadcast_to(np.array(op,F),(n,)).copy(); s.L.dots(s.H,s.W,ctypes.c_float(s.f),vp(s.cam),vp(s.R),vp(p),vp(c),vp(r),vp(o),n,ctypes.c_float(rmin*s.H/1080),ctypes.c_float(rmax*s.H/1080),ctypes.c_float(hid),square,vp(s.dep),vp(s.img),vp(s.glow),ctypes.c_float(gk),vp(s.mask) if mask else None)
    def finish(s,bk=1.,vig=.10,fade=None,seed=0):
        h,w=s.H//4,s.W//4; g=cv2.resize(s.glow,(w,h),interpolation=cv2.INTER_AREA); k=s.H/1080; b=cv2.GaussianBlur(g,(0,0),1.6*k)*.55+cv2.GaussianBlur(g,(0,0),6*k)*.55+cv2.GaussianBlur(cv2.resize(g,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),6*k)[:,:,:].repeat(1,0).reshape(h//4,w//4,3).astype(F).__class__(0) if False else cv2.GaussianBlur(g,(0,0),1.6*k)*.55+cv2.GaussianBlur(g,(0,0),6*k)*.6+cv2.resize(cv2.GaussianBlur(cv2.resize(g,(w//4,h//4),interpolation=cv2.INTER_AREA),(0,0),5*k),(w,h),interpolation=cv2.INTER_LINEAR)*.5
        b=np.ascontiguousarray(cv2.resize(b,(s.W,s.H),interpolation=cv2.INTER_LINEAR).astype(F)); out=np.zeros((s.H,s.W,3),np.uint8); fd=None if fade is None else np.array(fade,F).copy(); s.L.encode(s.H,s.W,vp(s.img),vp(b),ctypes.c_float(bk),ctypes.c_float(vig),None if fd is None else vp(fd),vp(out),ctypes.c_uint32(seed)); return out
# geometry of the drawn frustum: apex->corners, arcs of the spherical cap
def fr_edges(p,far,tan=TAN,n=24):
    R=Ryaw(p[3]); a=np.linspace(-1,1,n); un=lambda x,y:(lambda d:d/np.linalg.norm(d,axis=-1,keepdims=True))(np.stack([x*tan,y*tan,np.ones_like(x)],-1)); o=np.ones(n); L=[]
    for x,y in ((-1,-1),(1,-1),(1,1),(-1,1)): d=un(np.array([x*1.]),np.array([y*1.]))[0]@R; L.append(np.stack([p[:3],p[:3]+d*far]))
    for x,y in ((a,-o),(a,o),(-o,a),(o,a)): L.append(p[:3]+(un(x,y)@R)*far)
    return L
