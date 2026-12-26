# The hollow head, painted from the pictures in ../head.  The head is 16 units wide; x to its left/right (-8..8), y up (0..16), z to the front (-8..8).
from s4 import *
from character import CHARACTER
import json
HEAD=os.path.join(HERE,'..','head')
def appearance():
    key=CHARACTER
    with open(os.path.join(HEAD,key+'.json')) as f: art=json.load(f)
    def grid(name):
        rows=[row.split() for row in art[name]]
        n=len(rows)
        if n not in (8,16,32) or any(len(row)!=n for row in rows):
            raise ValueError(f'{key}.{name} must be square with 8, 16 or 32 cells per side')
        a=np.array([[list(bytes.fromhex(s)) for s in row] for row in rows])
        return a.repeat(32//n,0).repeat(32//n,1)/255.
    front,side,rim=map(grid,('front','side','crown'))
    return art, (front,rim,side[:,::-1],side,rim)
def picture(name,fallback=(.80,.82,.86)):
    """Any square picture; it is brought to 32 by 32 dots (small ones are enlarged without blur)."""
    a=cv2.imread(os.path.join(HEAD,name+'.png'),cv2.IMREAD_COLOR)
    if a is None: return np.tile(np.array(fallback),(32,32,1))
    n=max(a.shape[:2]); a=cv2.resize(a,(32,32),interpolation=cv2.INTER_AREA if n>32 else cv2.INTER_NEAREST); return a[:,:,::-1].astype(float)/255
WINDOW=(3.,-5.,7.)                                              # the opening on the right side: from this height up, between these two depths
def png_head(O,S,turn,look=None):
    tr=np.radians(turn); up=np.array([0,1.,0]); f=np.array([np.sin(tr),0,np.cos(tr)]); r=np.cross(up,f); q=S/16; B=[]; L=[]; part=[]
    def tex(c):
        c=np.asarray(c,float); nv,nu=c.shape[:2]; a=np.zeros((32,32,3)); a[:nv,:nu]=np.clip(c,0,1); L.append(lin(a)); return len(L)-1,nu,nv
    def box(x0,x1,y0,y1,z0,z1,p,**fc):                          # fc: pictures for r- r+ d u b f (left, right, down, up, back, front)
        b=BBox(); b.c=fl3(O+r*(x0+x1)/2*q+up*(y0+y1)/2*q+f*(z0+z1)/2*q); b.r=fl3(r); b.u=fl3(up); b.w=fl3(f); b.h=fl3([(x1-x0)*q/2,(y1-y0)*q/2,(z1-z0)*q/2])
        for k,n in enumerate(('l','r','d','u','b','f')): b.tex[k],b.nu[k],b.nv[k]=tex(fc.get(n,plain))
        B.append(b); part.append(p)
    inside,floor=picture('inside'),picture('floor')
    J,(front,back,left,right,rim)=appearance()
    plain=inside[:1,:1]; back=back[:,::-1]; right=right[:,::-1]; rim=rim[::-1]    # as the renderer counts them: columns towards the front, rows from the front
    y0,z0,z1=WINDOW; W=1; FL=1.4; px=lambda v:int(round(v*2)); wy=32-px(y0); c0,c1=px(z0+8),px(z1+8); under=left[-1:,:1]
    box(-8,8,0,16,8-W,8,1,f=front,b=inside,u=rim[:2],r=right[:,30:],l=left[:,30:],d=front[-1:])
    box(-8,8,0,16,-8,-8+W,2,b=back,f=inside,u=rim[30:],r=right[:,:2],l=left[:,:2],d=back[-1:])
    box(-8,-8+W,0,16,-8+W,8-W,2,l=left[:,2:30],r=inside,u=rim[2:30,:2],d=under)
    box(-8+W,8-W,0,FL,-8+W,8-W,2,u=floor,d=under)
    box(8-W,8,0,y0,z0,z1,1,r=right[wy:,c0:c1],u=right[wy:wy+1,c0:c1].transpose(1,0,2)[::-1],l=inside,d=under)
    box(8-W,8,0,16,-8+W,z0,1,r=right[:,2:c0],u=rim[32-c0:30,30:],f=inside[:,:2],l=inside,d=under)
    hexc=lambda h:lin([int(h.lstrip('#')[i:i+2],16)/255 for i in (0,2,4)])
    eyes=[dict(x=e['x']+e['w']/2-8,y=16-e['y']-e['h']/2,w=e['w']/2,h=e['h']/2,day=hexc(e.get('day','#141b36')),night=hexc(e.get('night','#b9f3ff')),glow=float(e.get('glow',1)),move=float(e.get('move',.45))) for e in J.get('eyes',[])]
    tx=np.stack(L).astype(np.float32).copy(); C=np.array([[*b.c] for b in B]); hh=np.array([[*b.h] for b in B]); bc=(C.min(0)+C.max(0))/2; br=float((np.linalg.norm(C-bc,axis=1)+np.linalg.norm(hh,axis=1)).max())
    return dict(boxes=(BBox*len(B))(*B),n=len(B),tex=tx,bc=bc.astype(np.float32),br=br,part=np.array(part,np.uint8),r=r,f=f,up=up,S=S,O=O,q=q,inner=O+up*(FL*q+.02),TS=S-2*W*q-.06,CH=(16-FL)*q-.08,win=(y0*q,S,z0*q,z1*q),front=S/2,eyes=eyes)
