"""WorldPack teaser.  python3 code/film.py -h for the commands."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from s4 import *
from heads import png_head
FPS=30; mj=lambda x:(lambda x:x*x*x*(10+x*(-15+6*x)))(np.clip(x,0,1)); ramp=lambda t,a,b:mj((t-a)/(b-a)); eo=lambda x:1-(1-np.clip(x,0,1))**3
WH=lin([.86,.93,1.]); NIGHT4=np.array([.13*.72,.13*.90,.13*1.32,.34*.56,.34*.80,.34*1.36,1.15,1.15,1.15],F); BGD=np.r_[lin([.735,.850,.930]),lin([.925,.950,.970])]; BGN4=np.r_[lin([.030,.045,.095]),lin([.085,.125,.225])]; BGS=np.r_[lin([.33,.36,.62]),lin([1.,.66,.47])]
sky=lambda k:mix(BGD,BGS,mj(2*k)) if k<.5 else mix(BGS,BGN4,mj(2*k-1))
# ---- outlines, in pixels of the 1080p film: they have to read when the teaser is 150 px wide on the site
W_VIEW,W_MEM,W_LAP,W_SCAN,W_CAM,W_PATH=10.8,9.2,3.4,8.0,6.8,6.0     # the view to be generated, a memory, their overlap, the frame that scans it, the small cameras, the walk
HID=1.                                                               # how strongly the ground lets the outlines of the pyramids through (1: as if it were not in front)
FAR=1.346                                                            # the small cameras are this much larger while the village is far away
# ---- one camera move, then a fixed view
W0=np.array([57.,15.2,55.,-26.,34.5,np.log(114.5),np.log(np.tan(np.radians(39/2))),945.,540.]); C0=np.array([66.,14.6,66.,-27.,42.,np.log(99.),np.log(np.tan(np.radians(37/2))),965.,563.])
T_PUSH=(.55,2.40); T_DUSK=(.75,2.20); T_BOX=(2.42,3.12)
T_C=1e9; TEND=1e9
def nearf(t): return ramp(t,*T_PUSH) if t<T_C else 1-ramp(t,T_C+.10,TEND)
def camera(t,H):
    v=mix(W0,C0,nearf(t)); a,e,d=np.radians(v[3]),np.radians(v[4]),np.exp(v[5]); at=v[:3]; eye=at+d*np.array([np.sin(a)*np.cos(e),np.sin(e),np.cos(a)*np.cos(e)]); R=look(eye,at); f=H/2/np.exp(v[6]); k=H/1080
    return eye-R[0]*(v[7]-960)*k*d/f+R[1]*(v[8]-540)*k*d/f,R,f
_e,_R,_f=camera(9.,1080)
def px(P): q=(np.atleast_2d(P)[:,:3]-_e)@_R.T; return np.c_[960+_f*q[:,0]/q[:,2],540-_f*q[:,1]/q[:,2],q[:,2]]
def unpx(x,y,z): return _e+_R.T@np.array([(x-960)/_f*z,-(y-540)/_f*z,z])
RV=np.stack([_R[0],_R[1],_R[2]])                                    # facing the viewer
# ---- memory tower
HP=[float(x) for x in os.environ.get('HP','77,18.5,94,16.4,-86').split(',')]; FIG=png_head(np.array(HP[:3]),HP[3],HP[4]); TS=FIG['TS']; CH=FIG['CH']; STK=np.array(FIG['inner'],float); RS=np.stack([FIG['r'],-FIG['f'],[0,-1.,0]]); THK=[x/1.6875*CH/TS for x in THK]; HS2=TS/2-.06; PT=3.77; ORD=[int(i) for i in RANK4[:NP4]]
foot={}; _y=STK[1]
for i in ORD: foot[i]=_y; _y+=THK[LV[i]]*TS
TOP=_y; HH=4.6                                                       # half size of a photo while it hangs in the common body
quat=lambda R:Rotation.from_matrix(np.stack([R[0],R[1],-R[2]],1))
def slerp(A,B,x): return Slerp([0,1],Rotation.concatenate([quat(A),quat(B)]))(float(np.clip(x,0,1))).as_matrix().T*np.array([[1.],[1.],[-1.]])
# ---- timeline
NONE=int(np.argmin(np.abs(K-700))); STEPS=[]; _t=3.15
for n,i in enumerate(ORD): d=[1.32,1.06,1.06,.84,.78,.78][n]; STEPS.append((i,_t,[1.,.9,.9,.8,.72,.72][n])); _t+=d
STEPS.append((NONE,_t,.80)); F0=_t+.82; T_DAY=(F0+.55,F0+1.50); T_C=F0+2.45; TEND=round((T_C+1.75)*FPS)/FPS; NF=int(round(TEND*FPS))
BD={i:Body(i) for i,_,_ in STEPS if O4[i]>0}
SCAN,DONE=.14,.48                                                    # the parts of a step between which the overlap is measured
def tinted(i,t):      # a memory is white until its overlap has been measured, then takes the colour of its level
    e=[e for e in STEPS if e[0]==i]; return ramp(t,e[0][1]+DONE*e[0][2],e[0][1]+DONE*e[0][2]+.14) if e else 0.
HERO=unpx(1733.,211.,px(STK+[0,TOP-STK[1],0])[0,2]); HS=7.6; _a=np.radians(-13); RH=np.stack([np.cos(_a)*RV[0]-np.sin(_a)*RV[2],RV[1],np.sin(_a)*RV[0]+np.cos(_a)*RV[2]])
RT0=slerp(RV,np.stack([RV[0],-np.cross(RV[0],[0,1.,0]),[0,-1.,0]]),.36)
def path():
    W=TRAJ[:TT+1,:3]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(W[:,[0,2]],axis=0),axis=1))]; g=np.linspace(0,s[-1],500); u=np.unique(s,return_index=True)[1]; Q=np.stack([np.interp(g,s[u],W[u,k]) for k in range(3)],1); Q=np.stack([ndi.gaussian_filter1d(Q[:,k],9,mode='nearest') for k in range(3)],1)
    a=s[np.r_[K,TT]]; off=np.stack([np.interp(g,a,[W[i,k]-np.interp(s[i],g,Q[:,k]) for i in np.r_[K,TT]]) for k in range(3)],1); return Q+np.stack([ndi.gaussian_filter1d(off[:,k],4,mode='nearest') for k in range(3)],1)
PATH4=path(); PATH4[:,1]-=.9
_g=np.random.default_rng(5); _v=_g.normal(size=(2600,3)); STAR=_v/np.linalg.norm(_v,axis=1,keepdims=True); SOP=_g.random(2600)**5*.85+.05; SCL=mix(lin([.62,.76,1.]),lin([1.,.93,.84]),_g.random((2600,1)))
def keyed(t,K_):      # smooth steps between held values: (start, duration, value)
    v=np.array(K_[0][2],float)
    for a,d,x in K_[1:]: v=mix(v,x,ramp(t,a,a+d))
    return v
def gaze(t): return keyed(t,[(0,0,(0,0)),(T_BOX[0],.45,(-1.1,.55)),(F0+.75,.45,(.55,1.0)),(T_C+.35,.5,(0,0))])
def blink(t): return 1-max(np.exp(-((t-b)/.055)**2) for b in (.35,T_BOX[0]+.12,STEPS[2][1]+.45,STEPS[5][1]+.35,F0+.80,T_C+.50))
def fly(c,c2,yt,x,P=(.74,.50,.52,3.4)):      # up and across, then straight down through the open top
    xh=mj(x/P[0]); y=mix(c[1],yt+P[3],mj(x/P[1])); y+=(c2[1]-(yt+P[3]))*mj((x-P[2])/(1-P[2])); return np.array([mix(c[0],c2[0],xh),y,mix(c[2],c2[2],xh)])
FILL=float(os.environ.get('FILL','26')); NOHEAD=bool(int(os.environ.get('NOHEAD','0')))
class Movie4:
    def __init__(s,H=1080,spp=8,bake=None):
        s.E=Engine(sun_az=222.,sun_el=38.); s.E.bake(192,16,cache=os.path.join(DATA,'light.npz')); s.A=Film4(s.E,H,H*16//9,spp); s.H=H; s.fixed=False; s.mo=False; s.E.L.hidebody(int(NOHEAD)); s.mat=np.zeros((H,H*16//9),F); s.E.L.setmatte(vp(s.mat)); s.E.L.setbody(FIG['boxes'],FIG['n'],vp(FIG['tex']),vp(FIG['bc']),ctypes.c_float(FIG['br']))
    def pose(s,i,t):          # photo i: centre, orientation, half size, half thickness, stage
        p=POSE[i]; R=Ryaw(p[3]); z=PT; c0=p[:3]+R[2]*z; h0=z*T_; st=[e for e in STEPS if e[0]==i and LV[i]<3]
        if not st or t<st[0][1]: return c0,R,h0,.05,0
        _,a,q=st[0]; b=BD[i]; th=THK[LV[i]]; m1=ramp(t,a+.26*q,a+.74*q); m2=ramp(t,a+.70*q,a+1.02*q); m3=np.clip((t-(a+1.03*q))/(.68*q),0,1)
        c1=b.c+RV[2]*(-2.); c=mix(c0,c1,m1)+np.array([0,1.,0])*np.sin(np.pi*m1)*2.2; Rn=slerp(R,RT0,m1); h=mix(h0,HH*[1.,.86,.74][LV[i]],m1); hz=mix(.05,th*h,m2)
        if m3>0:
            c2=np.array([STK[0],foot[i]+th*TS/2,STK[2]]); c=fly(c,c2,TOP+th*TS/2,m3); Rn=slerp(Rn,RS,ramp(m3,.02,.46)); h=mix(h,HS2,ramp(m3,0,.50)); hz=th*h-.02*m3
        return c,Rn,h,max(hz,.03),1 if m3<1 else 2
    def draw(s,t):
        A=s.A; cl=max(0.,t-T_C); cw=1-ramp(t,T_C+.05,T_C+.50); dk=ramp(t,*T_DUSK) if t<T_C else 1-ramp(t,T_C+.05,T_C+1.45); near=nearf(t); eye,R,f=camera(t,s.H); A.view(eye,R,f); fx=T_PUSH[1]<=t<=T_C+.10
        if fx and not s.fixed and not s.mo: A.still(NIGHT4,DAY,[vbox(Q0,CY,id=0)]+[vbox(POSE[i],CY,id=1+i) for i,_,_ in STEPS]); s.fixed=True
        if not fx: A.gb=None; s.fixed=False
        bg=sky(dk); warm=4*dk*(1-dk); boxes=[]; gems=[]; slabs=[]; gl=[]; lines=[]; day=ramp(t,T_DAY[0],T_DAY[0]+.12); front=DEP*1.02*mj((t-T_DAY[0])/(T_DAY[1]-T_DAY[0])); fin=ramp(t,T_DAY[0],T_DAY[1])
        bd=DEP*eo((t-T_BOX[0])/(T_BOX[1]-T_BOX[0])) if t>T_BOX[0] else 0.
        if bd>.05 and cw>.003:
            boxes.append(vbox(Q0,CY,d=bd,id=0,fill=.026*(1-.92*fin),face=.030*(1-.93*fin),edge=.17*(1-.62*fin),laser=.70*cw,grid=.09*(1-fin),lit=0.,op=cw)); a_,b_=box_lines(Q0,bd); lines+=[(L,CY,W_VIEW,cw,HID,.125) for L in a_+b_]
        hide=np.zeros(len(PTS4))
        for i,a,q in STEPS:
            k=eo((t-a)/(.52*q)); off=1-ramp(t,a+.72*q,a+1.02*q)
            if t<a or off<=0: continue
            d=DEP*k; g=LV[i]==3; c=mix(WH*(.80 if not g else .62),LC4[LV[i]],tinted(i,t)); td=t-a-DONE*q; fl_=ramp(td,0,.07)*np.exp(-max(0.,td-.07)/.13)*(not g)   # a short flash as it takes its colour
            boxes.append(vbox(POSE[i],c,d=d,id=1+i,op=off,fill=(.050 if not g else .028)*(1+1.3*fl_),face=.028*(1+1.3*fl_),edge=(.12 if not g else .08)*(1+fl_),lit=.75 if not g else .35)); a_,b_=box_lines(POSE[i],d); lines+=[(L,c,W_MEM,.95*off*(1 if not g else .75),HID,.105) for L in a_+b_]
            if i in BD:
                B=Body(i,d) if d<DEP*.999 else BD[i]
                if B.ok:
                    sh=1-ramp(t,a+.70*q,a+1.02*q); cs=s.pose(i,t)[0]; ctr=mix(cs,B.c,ramp(sh,0,1)); inten=ramp(t,a+.08*q,a+.16*q)*(1.+.8*ramp(t,a+.70*q,a+.95*q)); kk=max(sh,.02); x=ramp(t,a+SCAN*q,a+DONE*q)
                    u=min(inten,1); on=u*(sh>.03); plane,E,S=B.cut(Ryaw(Q0[3])[2],x) if x<1 else (None,B.edges(kk,ctr),[])   # a frame runs through the overlap along the new view
                    gems.append(B.gem(on,.92*on,kk,ctr,plane)); gl.append(glow(ctr,c*np.array(110.*O4[i]*inten*(.25+.75*x)*(.25+.75*sh)),40.))   # what it has passed is seen by day
                    lines+=[(L,mix(c,ONE,.15),W_LAP,u*(sh>.05),HID,.4) for L in E]+[(L,ONE,W_SCAN,.95*u,.8,.35) for L in S]
                    hide=np.maximum(hide,IN4[i]*u*sh*(np.einsum('ij,j->i',PTS4-POSE[i][:3],Ryaw(POSE[i][3])[2])<d))
        # photos
        big=1+.0*near; stage={}
        for i in range(NH):
            c,Rn,h,hz,st=s.pose(i,t); stage[i]=st; u2=ramp(t,T_C+.45,T_C+.95) if cl else 1.; opn=1.
            if cl:
                if st==2 and cw>.003: slabs.append(slab(c,Rn,h,hz,i,LC4[LV[i]],gain=.96,edge=.10,op=cw,mt=1.))
                p=POSE[i]; Rn=Ryaw(p[3]); c=p[:3]+Rn[2]*PT; h=PT*T_; hz=.05; opn=u2 if LV[i]<3 else 1.; st=0
            sel=LV[i]<3; act=[e for e in STEPS if e[0]==i]; on=tinted(i,t)*(1-ramp(t,T_C+.2,T_C+.9)); col=mix(WH,LC4[LV[i]],on); out=0. if sel else ramp(t,STEPS[-1][1]+.45,STEPS[-1][1]+.95)*(1-ramp(t,T_C+.3,T_C+1.0)); w0=mix(FAR,1.,near) if st==0 else 1.
            pulse=0.
            if st==2: a,q=act[0][1:]; ld=a+1.71*q; pulse=np.exp(-max(0,t-ld)/.16); pulse+=.55*np.exp(-((t-F0-.05-(foot[i]-STK[1])/40)/.13)**2)
            if st==0 and w0!=1: p=POSE[i]; c=p[:3]+Ryaw(p[3])[2]*PT*w0; h=h*w0
            slabs.append(slab(c,Rn,h,hz,i,col*(1+1.2*pulse),gain=(.96+.35*pulse)*(1-.62*out),edge=.085 if st<2 else .10,sat=1-.75*out,rim=1.+2.*pulse,op=opn,mt=float(st>0)))
            if st==0: gl.append(glow(c,np.array([.5,.75,1.])*1.7*dk*(1-out),3.))
            # the camera stays when its photo has left: as thick and as bright as before, only in the colour of the memory
            p=POSE[i]; Rp=Ryaw(p[3]); wn=mix(FAR,1.,near); cc=p[:3]+Rp[2]*PT*wn; hh=PT*T_*wn; C=[cc+Rp[0]*hh*x+Rp[1]*hh*y for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
            lines+=[(np.linspace(p[:3],q,14),col,W_CAM,mix(.75,.80,dk)*(1-.5*out),HID,.0375) for q in C]+[(np.array(C+C[:1]),col,W_CAM,.85*(1-.5*out),HID,.03)]
        land=[i for i in ORD if stage[i]==2]; wt=sum(THK[LV[i]] for i in land)
        if (wt>0 or t>T_BOX[0]) and cw>.003: gl.append(glow([STK[0],STK[1]+CH*.45,STK[2]],np.array([.75,.72,1.])*(2.+38*min(1,wt))*cw,46.))
        # the view to be generated
        den=1-ramp(t,T_DAY[0]+.05,T_DAY[1]-.05)+(ramp(t,T_C+.35,T_C+1.15) if cl else 0.); w0=mix(FAR,1.,near); RT=Ryaw(Q0[3]); slabs.append(slab(Q0[:3]+RT[2]*PT*w0,RT,PT*T_*w0,.05,NH,CY,gain=.98,edge=.10,noise=.985*den)); lines+=[(np.linspace(Q0[:3],Q0[:3]+RT[2]*PT*w0+RT[0]*PT*T_*w0*x+RT[1]*PT*T_*w0*y,14),CY,W_CAM*1.18,.9,HID,.075) for x in (-1,1) for y in (-1,1)]
        m=np.clip((t-F0-.45)/1.0,0,1); m=mj(m)
        if m>0 and cw>.003:
            c0=np.array([STK[0],TOP+.12,STK[2]]); p1=c0+np.array([0,9.,0]); p2=mix(c0,HERO,.80)+np.array([0,3.,0]); c=(1-m)**3*c0+3*m*(1-m)**2*p1+3*m*m*(1-m)*p2+m**3*HERO; slabs.append(slab(c,slerp(RS,RH,ramp(m,.05,.95)),mix(TS/2,HS,m)*mix(.02,1.,eo((t-F0-.45)/.26)),.10,NH,CY,gain=.98,edge=.12,noise=.985*(den if not cl else 0.),op=cw,mt=1.))
        q=FIG['q']; S_=FIG['S']; gx,gy=gaze(t); bl=blink(t); gi=1.+.55*sum(np.exp(-max(0,t-(a+1.71*q_))/.20)*(t>a+1.71*q_) for i,a,q_ in STEPS if LV[i]<3)+.4*ramp(t,F0+.3,F0+.8)*cw; Re=np.stack([FIG['r'],[0,1.,0],-FIG['f']])
        def bar(x,y,w_,h_,z,col_,em): e_=slab(FIG['O']+FIG['r']*x*q+np.array([0,y*q,0])+FIG['f']*(S_/2+z),Re,w_*q,.05,-1,col_,gain=1.,rim=em); e_.hy=h_*q; slabs.append(e_)
        for e in ([] if NOHEAD else FIG['eyes']):                    # eyes: flat bars of light just in front of the face; they blink and look around
            bar(e['x']+gx*e['move'],e['y']+gy*e['move']*.8,e['w'],max(e['h']*bl,.08),.10,mix(e['day'],e['night']*min(.96+.25*(gi-1),1.25),dk),(.08+.36*gi)*dk*e['glow'])
        if not NOHEAD: gl.append(glow(FIG['O']+FIG['f']*(S_/2+9.)+np.array([0,S_*.62,0]),mix(np.array([.50,.82,1.]),np.array([1.05,.82,.72]),.75*min(1,wt/1.6)*cw)*FILL*dk*(.92+.08*gi),40.))
        y0_,y1_,z0_,z1_=FIG['win']; gz=Glass(); gz.c=fl3(FIG['O']+FIG['r']*(S_/2-.12)+np.array([0,(y0_+y1_)/2,0])+FIG['f']*(z0_+z1_)/2); gz.r=fl3(FIG['r']); gz.u=fl3([0,1.,0]); gz.w=fl3(FIG['f']); gz.h=fl3([.05,(y1_-y0_)/2,(z1_-z0_)/2+1.3*q]); gz.op=0. if NOHEAD else .35
        lk=Look(); lk.ev=2.**.55; lk.fog=.0030*dk; lk.fogd=95.; lk.fogc=fl3([.045,.085,.17]); lk.dusk=dk; lk.dayb=0 if (day>0 and boxes) else -1; lk.dayd=front; lk.daya=day*cw; lk.daysoft=.05; lk.lift=1.18; lk.warm=warm; lk.wave=150.*ramp(t,T_C-.10,T_C+1.55) if cl else 0.; lk.wp=fl3(Q0[:3])
        if s.mo:
            s.mat[:]=0; L_=[q for q in slabs if q.mt>0 and q.op>.004]
            if L_:
                C=np.array([np.array([*q.c])+np.array([*q.r])*q.hx*a+np.array([*q.u])*q.hy*b+np.array([*q.w])*q.hz*c for q in L_ for a in(-1,1) for b in(-1,1) for c in(-1,1)]); q_=(C-eye)@R.T; X=A.W/2+f*q_[:,0]/q_[:,2]; Y=A.H/2-f*q_[:,1]/q_[:,2]; B_=[int(np.clip(v,0,n)) for v,n in ((X.min()-2,A.W),(X.max()+3,A.W),(Y.min()-2,A.H),(Y.max()+3,A.H))]
                S_a=(Slab*len(slabs))(*slabs); A.L.matte4(A.H,A.W,ctypes.c_float(A.f),vp(A.cam),vp(A.R),8,S_a,len(slabs),*B_,vp(s.mat))
            return None
        A.draw(NIGHT4,DAY,lk,bg,boxes,gems,slabs,gl,gz)
        if dk>.02: A.dots(eye+STAR*385.,SCL,np.where(SOP>.5,1.05,.70)*385./f*s.H/1080,SOP*dk,rmin=.55,hid=0.,gk=.30)
        A.line(PATH4,mix(ONE,lin([.62,.78,1.]),dk),mix(W_PATH+.4,W_PATH,near),min(1.,1.732*mix(.90,.42,dk)),.22,gk=.033)
        if t>T_BOX[0] and cw>.003 and not NOHEAD:     # the fixed budget: an empty glass case that the memories fill exactly
            u=ramp(t,T_BOX[0]+.2,T_BOX[1])*cw; V8=lambda x,y,z:FIG['O']+FIG['r']*x+np.array([0,1.,0])*y+FIG['f']*z; h_=TS/2+.04; yt=S_+.03; xs=S_/2+.03
            A.line(np.array([V8(xs,yt,-h_),V8(-h_,yt,-h_),V8(-h_,yt,h_),V8(xs,yt,h_)]),WH,1.8,.75*u,.03,gk=.30)
            A.line(np.array([V8(xs,yt,z1_),V8(xs,y0_,z1_),V8(xs,y0_,z0_),V8(xs,yt,z0_)]),WH,1.8,.75*u,.03,gk=.30)
        if bd>.05 and fin<.995:
            z=(PTS4-Q0[:3])@RT[2]; vis=z<bd; A.dots(PTS4,lin([.55,.88,1.]),.038,.30*vis*(1-fin)*(1-hide),rmin=.75,hid=0.,gk=.22,mask=True)
        for L,c,w,o,h,g in lines:
            if o>.01: A.line(L,c,w,float(o),h,gk=g)
        s_=(t-F0-.18)/.46
        if 0<s_<1.7:
            a0=np.array([STK[0],TOP,STK[2]]); a1=Q0[:3]; w_=np.linspace(0,1,61)[:,None]; AR=(1-w_)**2*a0+2*w_*(1-w_)*((a0+a1)/2+np.array([0,26.,0]))+w_**2*a1; hd=mj(np.clip(s_,0,1)); tl=mj(np.clip(s_-.70,0,1))
            for j in range(60):
                x=(j+.5)/60
                if tl<=x<=hd: b_=np.exp(-(hd-x)*2.6); A.line(AR[j:j+2],mix(CY,ONE,.55),3.4,.95*b_,.35,gk=.9)
        for i in range(NH): A.dots(POSE[i][:3],mix(WH,LC4[LV[i]],tinted(i,t)*(1-ramp(t,T_C+.2,T_C+.9))),.20,.95,rmin=7.35,hid=HID,gk=.25)
        A.dots(Q0[:3],CY,.26,1.,rmin=8.7,hid=1.,gk=.6); return A.finish(bk=mix(.50,1.,dk),vig=.10+.10*dk,seed=7)
    def frame(s,t): return s.draw(t)
def pipe(out,W,H,fps,crf,preset,pix='rgb24'):
    import subprocess; return subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt',pix,'-s',f'{W}x{H}','-r',str(fps),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset',preset,'-threads','3','-crf',str(crf),'-g','210' if pix=='rgb24' else '450','-movflags','+faststart',out+'.tmp.mp4'],stdin=subprocess.PIPE)
def anim(H,spp,out,bake,crf=20,preset='veryfast',a=0,b=None,step=1,matte=None):
    M=Movie4(H,spp,bake); W=H*16//9; b=NF if b is None else b; s0=time.time(); p=pipe(out,W,H,FPS/step,crf,preset); q=pipe(matte,W,H,FPS/step,12,preset,'gray') if matte else None
    for n in range(a,b,step):
        p.stdin.write(M.frame(n/FPS).tobytes())
        if q: q.stdin.write((np.clip(M.mat,0,1)*255+.5).astype(np.uint8).tobytes())
        ((n-a)//step%20==0) and print(n,round(time.time()-s0),flush=True)
    for x,o in ((p,out),(q,matte)):
        if x:
            x.stdin.close()
            if x.wait(): raise RuntimeError('Encoding failed')
            os.replace(o+'.tmp.mp4',o)
    print('done',out,b-a,round(time.time()-s0),flush=True)
def corners():
    """The head's corners in head space: outside, inside (the space that holds the memories), and the opening on the right side."""
    S=FIG['S']; h=S/2; i=(FIG['TS']+.06)/2; y=(FIG['inner']-FIG['O'])[1]; y0,y1,z0,z1=FIG['win']; N={}
    for tag,w,lo in (('out',h,0.),('in',i,y)):
        for b,yy in (('bottom',lo),('top',S)):
            for n,x,z in (('front_left',-w,w),('front_right',w,w),('back_right',w,-w),('back_left',-w,-w)): N[f'{tag}_{b}_{n}']=(x,yy,z)
    for n,yy,z in (('window_bottom_front',y0,z1),('window_top_front',y1,z1),('window_top_back',y1,z0),('window_bottom_back',y0,z0)): N[n]=(h,yy,z)
    return N
def track(H=1080):
    N=corners(); P=np.array([FIG['O']+FIG['r']*x+np.array([0,y,0])+FIG['f']*z for x,y,z in N.values()]); W=H*16//9; fr=[]
    for n in range(NF):
        e,R,f=camera(n/FPS,H); q=(P-e)@R.T; fr.append([[round(float(W/2+f*a/c),2),round(float(H/2-f*b/c),2)] for a,b,c in q])
    return dict(fps=FPS,size=[W,H],frames_total=NF,names=list(N),note='x and y in pixels from the top left; left and right are the head\'s own as seen from its front (left = left edge of front.png)',frames=fr)
def parts(M):          # share of each pixel covered by the front parts and by the inside of the head, without the memories
    A=M.A; o=np.zeros((A.H,A.W,3),F); p=FIG['part']; A.L.bodyid(A.H,A.W,ctypes.c_float(A.f),vp(A.cam),vp(A.R),16,vp(p),len(p),vp(o)); return o
if __name__=='__main__':
    import argparse,json
    a=argparse.ArgumentParser(description='WorldPack teaser: 14 s, 30 fps, loops.  Set NOHEAD=1 to leave the head out (its shadow stays).'); s=a.add_subparsers(dest='c',required=True)
    q=s.add_parser('still',help='one frame'); q.add_argument('t',type=float); q.add_argument('out'); q.add_argument('--height',type=int,default=1080); q.add_argument('--matte'); q.add_argument('--parts')
    q=s.add_parser('film',help='the whole film, or frames A to B'); q.add_argument('out'); q.add_argument('--height',type=int,default=1080); q.add_argument('--matte'); q.add_argument('--range',type=int,nargs=2,default=(0,NF)); q.add_argument('--crf',type=int,default=16)
    q=s.add_parser('matte',help='white where a memory (or the new picture) is seen, black elsewhere; quick'); q.add_argument('out'); q.add_argument('--height',type=int,default=1080)
    q=s.add_parser('track',help='corners of the head in every frame'); q.add_argument('out'); q.add_argument('--height',type=int,default=1080); g=a.parse_args()
    if g.c=='still':
        M=Movie4(g.height,8 if g.height>=1000 else 5); im=M.frame(g.t); cv2.imwrite(g.out,im[:,:,::-1])
        if g.matte: cv2.imwrite(g.matte,(np.clip(M.mat,0,1)*255+.5).astype(np.uint8))
        if g.parts: o=parts(M); [cv2.imwrite(g.parts.replace('.png','')+n+'.png',(np.clip(o[...,k],0,1)*255+.5).astype(np.uint8)) for k,n in ((0,'_front'),(1,'_inside'))]
    if g.c=='film': anim(g.height,8 if g.height>=1000 else 4,g.out,None,g.crf,'veryfast',g.range[0],g.range[1],matte=g.matte)
    if g.c=='matte':
        M=Movie4(g.height,1); M.mo=True; p=pipe(g.out,g.height*16//9,g.height,FPS,9,'veryfast','gray')
        for n in range(NF): M.frame(n/FPS); p.stdin.write((np.clip(M.mat,0,1)*255+.5).astype(np.uint8).tobytes())
        p.stdin.close()
        if p.wait(): raise RuntimeError('Mask encoding failed')
        os.replace(g.out+'.tmp.mp4',g.out)
    if g.c=='track': json.dump(track(g.height),open(g.out,'w'),separators=(',',':'))
