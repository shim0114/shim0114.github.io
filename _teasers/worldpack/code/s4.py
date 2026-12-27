import os; os.environ['KSET']='[12,230,433,517,700,946,1000,1072]'
from scene3 import *
from scipy.spatial import HalfspaceIntersection
from scipy.spatial.transform import Slerp,Rotation
mix=lambda a,b,x:np.asarray(a)*(1-x)+np.asarray(b)*x; ONE=np.ones(3)
T_=.65; DEP=26.; f3=ctypes.c_float*3
class VBox(ctypes.Structure): _fields_=[('p',f3),('R',ctypes.c_float*9),('t',ctypes.c_float),('d',ctypes.c_float),('col',f3)]+[(k,ctypes.c_float) for k in ('fill','face','edge','lit','laser','grid','op')]+[('id',ctypes.c_int)]
class Gem(ctypes.Structure): _fields_=[('n',ctypes.c_int),('pl',(ctypes.c_float*4)*12),('day',ctypes.c_float),('clear',ctypes.c_float)]
class Slab(ctypes.Structure): _fields_=[('c',f3),('r',f3),('u',f3),('w',f3),('hx',ctypes.c_float),('hy',ctypes.c_float),('hz',ctypes.c_float),('tex',ctypes.c_int),('col',f3)]+[(k,ctypes.c_float) for k in ('gain','edge','noise','sat','op','rim','mt')]
class Glow(ctypes.Structure): _fields_=[('p',f3),('col',f3),('soft',ctypes.c_float)]
class Look(ctypes.Structure): _fields_=[(k,ctypes.c_float) for k in ('ev','fog','fogd','skymix','time')]+[('fogc',f3),('dusk',ctypes.c_float),('dayb',ctypes.c_int)]+[(k,ctypes.c_float) for k in ('dayd','daya','daysoft','lift','warm','wave')]+[('wp',f3)]
class BBox(ctypes.Structure): _fields_=[('c',f3),('r',f3),('u',f3),('w',f3),('h',f3),('tex',ctypes.c_int*6),('nu',ctypes.c_int*6),('nv',ctypes.c_int*6)]
class Glass(ctypes.Structure): _fields_=[('c',f3),('r',f3),('u',f3),('w',f3),('h',f3),('op',ctypes.c_float)]
fl3=lambda v:f3(*[float(x) for x in v])
def ins(P,p,t=T_,d=DEP): R=Ryaw(p[3]); a=(P-p[:3])@R.T; return (a[:,2]>=0)&(a[:,2]<=d)&(np.abs(a[:,0])<=a[:,2]*t)&(np.abs(a[:,1])<=a[:,2]*t)
def samp(p,M=10000,t=T_,d=DEP,seed=11): g=np.random.default_rng(seed); z=d*g.random(M)**(1/3); x=(2*g.random(M)-1)*z*t; y=(2*g.random(M)-1)*z*t; R=Ryaw(p[3]); return p[:3]+x[:,None]*R[0]+y[:,None]*R[1]+z[:,None]*R[2]
Q0=POSE[NH]; PTS4=samp(Q0); IN4=np.stack([ins(PTS4,POSE[i]) for i in range(NH)]); O4=IN4.mean(1); S4=O4-.2*(TT-K)/TT; RANK4=np.argsort(-S4); NP4=6; LV=np.full(NH,3); LV[RANK4[0]]=0; LV[RANK4[1:3]]=1; LV[RANK4[3:6]]=2; THK=[1.,1/4,1/16,0.]
def planes(p,t=T_,d=DEP):
    R=Ryaw(p[3]); s=1/np.sqrt(1+t*t); N=[((R[0]-t*R[2])*s,p[:3]),((-R[0]-t*R[2])*s,p[:3]),((R[1]-t*R[2])*s,p[:3]),((-R[1]-t*R[2])*s,p[:3]),(R[2],p[:3]+d*R[2])]; return np.array([np.r_[n,-n@o] for n,o in N])
class Body:                                 # exact common part of a past view box and the target box
    def __init__(s,i,d=DEP):
        s.H=np.vstack([planes(POSE[i],d=d),planes(Q0)]); P=PTS4[ins(PTS4,POSE[i],d=d)]; s.ok=len(P)>25
        if not s.ok: return
        s.c=P.mean(0); hs=HalfspaceIntersection(s.H,s.c); V=hs.intersections; V=V[np.isfinite(V).all(1)]; s.F=[]
        for h in s.H:
            U=np.unique(np.round(V[np.abs(V@h[:3]+h[3])<1e-6],5),axis=0)
            if len(U)<3: continue
            c=U.mean(0); n=h[:3]; a=U[0]-c; a/=np.linalg.norm(a); b=np.cross(n,a); s.F.append(U[np.argsort(np.arctan2((U-c)@b,(U-c)@a))])
    def edges(s,k=1.,c=None): c=s.c if c is None else c; return [c+(np.vstack([U,U[:1]])-s.c)*k for U in s.F]
    def cut(s,n,x):                         # the part that a plane across n has passed when it is the fraction x of the way through:
        V=np.vstack(s.F)@n; h=V.min()+(V.max()-V.min())*x; E=[]; P=[]          # the plane, the outlines of that part, and of the section
        for U in s.F:
            d=U@n-h; Q=[]
            for j in range(len(U)):
                k=(j+1)%len(U)
                if d[j]<=0: Q.append(U[j])
                if (d[j]<0)!=(d[k]<0): p=U[j]+(U[k]-U[j])*d[j]/(d[j]-d[k]); Q.append(p); P.append(p)
            if len(Q)>2: E.append(np.array(Q+Q[:1]))
        if len(P)<3: return np.r_[n,-h],E,[]
        P=np.array(P); c=P.mean(0); a=P[0]-c; a/=max(np.linalg.norm(a),1e-6); b=np.cross(n,a); P=P[np.argsort(np.arctan2((P-c)@b,(P-c)@a))]
        return np.r_[n,-h],E,[np.vstack([P,P[:1]])]
    def gem(s,day,clear,k=1.,c=None,plane=None):
        c=s.c if c is None else c; g=Gem(); g.n=len(s.H)
        for j,h in enumerate(s.H):          # scaled about the centre and moved to c
            hh=(h[3]+h[:3]@s.c)*k-h[:3]@c; g.pl[j][:]=[float(h[0]),float(h[1]),float(h[2]),float(hh)]
        if plane is not None: g.pl[g.n][:]=[float(x) for x in plane]; g.n+=1
        g.day=day; g.clear=clear; return g
def vbox(p,col,d=DEP,id=0,op=1.,**k):
    v=VBox(); v.p=fl3(p[:3]); v.R[:]=[float(x) for x in Ryaw(p[3]).ravel()]; v.t=T_; v.d=d; v.col=fl3(col); v.op=op; v.id=id
    for a,b in dict(fill=.05,face=.05,edge=.10,lit=0.,laser=0.,grid=0.).items(): setattr(v,a,float(k.get(a,b)))
    return v
def slab(c,R,h,thk,tex,col,gain=1.,edge=.07,noise=0.,sat=1.,op=1.,rim=1.,mt=0.):   # R rows: photo right, photo up, depth
    s=Slab(); s.c=fl3(c); s.r=fl3(R[0]); s.u=fl3(R[1]); s.w=fl3(R[2]); s.hx=s.hy=h; s.hz=max(thk,.02); s.tex=int(tex); s.col=fl3(col); s.gain=gain; s.edge=edge; s.noise=noise; s.sat=sat; s.op=op; s.rim=rim; s.mt=mt; return s
def glow(p,col,soft=4.): g=Glow(); g.p=fl3(p); g.col=fl3(col); g.soft=soft; return g
def box_lines(p,far,n=40,near=0.):
    R=Ryaw(p[3]); C=[(-1,-1),(1,-1),(1,1),(-1,1)]; P=lambda x,y,z:p[:3]+(x*T_*z)*R[0]+(y*T_*z)*R[1]+z*R[2]; g=np.linspace(0,1,n)[:,None]
    return [P(*c,near)*(1-g)+P(*c,far)*g for c in C],[P(*C[i],far)*(1-g)+P(*C[(i+1)%4],far)*g for i in range(4)]
def memtex(E,cache=os.path.join(DATA,'photos.npz'),ev=.55):
    key=np.r_[K,TT]
    if os.path.exists(cache):
        q=np.load(cache)
        if np.array_equal(q['k'],key) and float(q['t'])==T_: return q['T'],q['I']
    I=[]
    for p in POSE:
        im,dp=E.render(p[:3],Ryaw(p[3]),512,512,256/T_,24,DAY,sky=[0,0,0,0,0,0]); d=tonemap(im,ev)**2.2; a=(np.arange(512)+.5)/256-1; X,Y=np.meshgrid(a*T_,-a*T_); el=np.clip(Y/np.sqrt(1+X**2)/T_,0,1)[...,None]; sk=SKYH*(1-el**.8)+SKYZ*el**.8; I.append(np.where((dp>1e8)[...,None],sk,d).astype(F))
    I=np.stack(I); T=np.stack([mips(i) for i in I]); np.savez(cache,T=T,I=I,k=key,t=T_); return T,I
def cam4(az,el,fv,at,dist,cx=960,cy=540,H=1080,y=14.6):
    a,e=np.radians(az),np.radians(el); at=np.array([at[0],y,at[1]],float); eye=at+dist*np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); R=look(eye,at); f=H/2/np.tan(np.radians(fv/2)); k=H/1080
    return eye-R[0]*(cx-960)*k*dist/f+R[1]*(cy-540)*k*dist/f,R,f
class Film4(Film):
    def __init__(s,E,H=1080,W=1920,spp=8):
        s.E=E; s.L=E.L; s.H=H; s.W=W; s.spp=spp; s.T,s.I=memtex(E); n=np.random.default_rng(3).normal(size=(28,28,1)); s.noi=np.repeat(n,3,2).astype(F).copy(); s.L.sz_gb.restype=ctypes.c_int; L=s.L
        for a,b in ((VBox,L.sz_vbox),(Gem,L.sz_gem),(Slab,L.sz_slab),(Glow,L.sz_glow),(Look,L.sz_look),(BBox,L.sz_bbox),(Glass,L.sz_glass)): assert ctypes.sizeof(a)==b(),(a,ctypes.sizeof(a),b())
        s.img=np.zeros((H,W,3),F); s.glow=np.zeros((H,W,3),F); s.dep=np.zeros((H,W),F); s.mask=np.zeros((H,W),F); s.gb=None; s.am={}
    def view(s,cam,R,f): s.cam=np.array(cam,F).copy(); s.R=np.array(R,F).ravel().copy(); s.f=float(f)
    def still(s,wn,wd,boxes):              # cache everything that does not move while the camera stands
        L=s.L; s.gb=np.zeros(s.H*s.W*s.spp*L.sz_gb(),np.uint8); a=(s.H,s.W,ctypes.c_float(s.f),vp(s.cam),vp(s.R),s.spp); L.gbuf(*a,vp(np.array(wn,F)),vp(np.array(wd,F)),vp(s.gb)); V=(VBox*len(boxes))(*boxes); L.gvis(*a,V,len(boxes),vp(s.gb)); s.am={}
        for b in boxes: m=np.zeros((s.H,s.W),np.uint32); L.airmask(*a[:5],ctypes.byref(b),vp(s.gb),s.spp,vp(m)); s.am[b.id]=m
    def draw(s,wn,wd,look,bg,boxes,gems,slabs,glows,glass=None):
        V=(VBox*max(1,len(boxes)))(*boxes); G=(Gem*max(1,len(gems)))(*gems); S=(Slab*max(1,len(slabs)))(*slabs); L_=(Glow*max(1,len(glows)))(*glows); AM=(ctypes.c_void_p*max(1,len(boxes)))(*[(s.am[b.id].ctypes.data if (s.gb is not None and b.id in s.am) else None) for b in boxes])
        s.L.frame4(s.H,s.W,ctypes.c_float(s.f),vp(s.cam),vp(s.R),s.spp if s.gb is not None else s.spp,vp(np.array(wn,F)),vp(np.array(wd,F)),None if s.gb is None else vp(s.gb),ctypes.byref(look),vp(np.array(bg,F)),V,len(boxes),AM,G,len(gems),S,len(slabs),L_,len(glows),None if glass is None else ctypes.byref(glass),vp(s.T),ctypes.c_size_t(s.T.shape[1]),vp(s.noi),vp(s.img),vp(s.glow),vp(s.dep),vp(s.mask))
CY=lin([.30,.88,1.]); LC4=[lin(c) for c in ([.184,.878,.478],[1.,.824,.290],[1.,.416,.333],[.55,.62,.74])]   # how much of a memory is kept, as on a traffic light: green all, yellow 1/4, red 1/16; grey is not used
if __name__=='__main__':
    for r,i in enumerate(RANK4): print(r+1,K[i],'overlap %.3f'%O4[i],'score %.3f'%S4[i],'level',LV[i],POSE[i].round(1))
