# Procedural 16x16 block textures (original, generated from noise / Voronoi / rings; no game assets)
import numpy as np
from scipy import ndimage as ndi
N=16; TEX={}; ORDER=[]
def R(s): return np.random.default_rng(s)
def put(n,rgb,a=None,emit=0.):
    rgb=np.clip(np.asarray(rgb,float),0,255); t=np.zeros((N,N,4)); t[...,:3]=rgb/255; t[...,3]=1 if a is None else a; TEX[n]=(t,emit); ORDER.append(n)
def wrapblur(a,s): return ndi.gaussian_filter(a,s,mode='wrap')
def noise(seed,s=0.0,s2=None):
    a=R(seed).normal(size=(N,N)); a=a if not s else wrapblur(a,s); a=(a-a.mean())/a.std()
    return a
def pal(idx,cols): cols=np.array(cols,float); return cols[np.clip(idx,0,len(cols)-1)]
def q(a,n): # quantise by rank into n equal bins
    r=a.ravel().argsort().argsort().reshape(a.shape)/a.size; return (r*n).astype(int)
def dirt(seed=1):
    a=noise(seed)*.75+noise(seed+50,.8)*.7; t=pal(q(a,6),[(92,64,44),(110,78,53),(124,88,60),(136,98,68),(149,109,76),(164,122,87)])
    g=R(seed+9);
    for _ in range(4): y,x=g.integers(0,16,2); t[y,x]=(132,126,120)
    return t
def grassgray(seed): a=noise(seed)*.8+noise(seed+31,.7)*.6; return pal(q(a,6),[(118,)*3,(132,)*3,(143,)*3,(152,)*3,(163,)*3,(178,)*3])
def fringe(seed,lo,hi):
    r=R(seed).normal(size=N); r=ndi.gaussian_filter1d(r,.7,mode='wrap'); r=(r-r.min())/(np.ptp(r)); return np.round(lo+r*(hi-lo)).astype(int)
D1=dirt(1); put('dirt',D1)
GT=grassgray(3); put('grass_top',GT)
def side(top,seed,lo,hi,base):
    t=base.copy(); a=np.zeros((N,N)); h=fringe(seed,lo,hi)
    for x in range(N):
        for y in range(h[x]): t[y,x]=top[(y*3+seed)%N,x]*(.93 if y==h[x]-1 else 1.); a[y,x]=1
    return t,a
s,a=side(GT,5,2,5,D1); put('grass_side',s,np.where(a>0,.999,1.)); TEX['grass_side'][0][...,3]=np.where(a>0,2.,1.)  # alpha 2 = tinted texel
SN=pal(q(noise(8,.5),3),[(238,244,248),(246,250,252),(252,253,254)]); put('snow',SN); s,a=side(SN,6,3,5,D1); put('snow_side',s)
pt=noise(11)*.7+noise(12,(0.3,1.2))*.6; PT=pal(q(pt,6),[(139,112,62),(152,124,69),(164,136,78),(173,146,86),(183,156,96),(195,169,109)]); put('path_top',PT); s,a=side(PT,7,1,3,D1); put('path_side',s)
st=noise(21,(.35,1.6))*1.+noise(22)*.35; put('stone',pal(q(st,5),[(108,)*3,(118,)*3,(125,)*3,(131,)*3,(140,)*3]))
def cobble(seed,moss=0.):
    g=R(seed); n=13; best=None
    # Poisson-ish seeds on a torus by best-candidate sampling
    P=[g.random(2)*16]
    while len(P)<n:
        c=g.random((60,2))*16; d=np.min([np.hypot(*(np.minimum(np.abs(c-p),16-np.abs(c-p))).T) for p in P],0); P.append(c[d.argmax()])
    P=np.array(P); yy,xx=np.mgrid[0:N,0:N]+.5; d=np.stack([np.hypot(np.minimum(abs(yy-p[0]),16-abs(yy-p[0])),np.minimum(abs(xx-p[1]),16-abs(xx-p[1]))*.86) for p in P],-1); so=np.sort(d,-1); w=d.argmin(-1)
    edge=so[...,1]-so[...,0]; base=g.uniform(-14,14,n)[w]; dy=(yy-P[w][...,0]+8)%16-8; v=128+base-dy*6.5+g.normal(size=(N,N))*4; v=np.where(edge<.95,80+g.normal(size=(N,N))*6,v); t=np.repeat(np.clip(v,62,184)[...,None],3,2)
    if moss: m=noise(seed+77,1.6); k=m>np.quantile(m,1-moss); t[k]=t[k]*np.array([.80,.95,.52])*1.02
    return t
put('cobble',cobble(31)); put('mossy',cobble(31,.42))
def planks(seed,c=(172,138,84)):
    g=R(seed); t=np.zeros((N,N,3)); seam=[3,11,6,14]
    for b in range(4):
        tone=g.uniform(.94,1.06)
        for y in range(4):
            gr=ndi.gaussian_filter1d(g.normal(size=N),1.6,mode='wrap'); gr/=gr.std()
            for x in range(N): t[b*4+y,x]=np.array(c)*tone*(1+.045*gr[x])*(.70 if y==3 else 1.)*( .78 if x==seam[b] and y<3 else 1.)
    return t
PK=planks(41); put('planks',PK)
def bark(seed,c0,c1):
    g=R(seed); s=g.normal(size=N); s=(s-s.mean())/s.std(); v=s[None]*.8+wrapblur(g.normal(size=(N,N)),(2.2,.3))*1.5; r=q(v,6)/5; return np.array(c0)*(1-r[...,None])+np.array(c1)*r[...,None]
put('log_side',bark(51,(72,54,31),(146,115,70)))
yy,xx=np.mgrid[0:N,0:N]; ring=np.maximum(abs(yy-7.5),abs(xx-7.5)); g=R(52); rt=np.where((ring.astype(int)%2)==0,1.,.86)[...,None]*np.array((186,150,94))*(1+.035*g.normal(size=(N,N)))[...,None]; rt[ring>6.6]=bark(53,(80,60,36),(132,104,63))[ring>6.6]; put('log_top',rt)
put('slog_side',bark(55,(38,24,13),(92,64,38))); t=rt.copy()*np.array([.72,.62,.55]); put('slog_top',t)
b=np.full((N,N,3),226.)+R(56).normal(size=(N,N,1))*5; m=noise(57,(.3,1.5)); b[m>1.25]=(52,50,48); put('birch_side',b); put('birch_top',rt*np.array([1.02,1.05,1.12]))
def leaves(seed,hole):
    a=noise(seed)*.8+noise(seed+5,.7)*.8; t=pal(q(a,6),[(70,)*3,(96,)*3,(120,)*3,(143,)*3,(165,)*3,(190,)*3]); h=noise(seed+9,.55); return t,np.where(h<np.quantile(h,hole),0.,1.)
t,a=leaves(61,.27); put('leaves',t,a); t,a=leaves(71,.24); put('sleaves',t,a)
put('terra',np.array((214,182,165))*(1+.018*noise(81,.8))[...,None]); put('sand',pal(q(noise(82)*.8+noise(83,.8)*.5,5),[(205,191,146),(214,201,157),(221,209,166),(227,216,175),(234,224,186)]))
g=R(84); hs=np.array((196,160,36))*(1+.10*np.repeat(ndi.gaussian_filter1d(g.normal(size=N),.4,mode='wrap')[None],N,0)+.06*g.normal(size=(N,N)))[...,None]; h2=hs.copy()
for y in (3,4,11,12): h2[y]=np.array((158,70,38))*(1+.05*g.normal(size=(N,1)))
put('hay_side',h2); ht=np.array((206,172,44))*(1+.10*((xx//2+yy//2)%2-.5)+.05*g.normal(size=(N,N)))[...,None]; put('hay_top',ht)
wv=(1+.03*(((xx//2)+(yy//2))%2-.5)*2+.012*R(85).normal(size=(N,N)))[...,None]; put('wool_y',np.array((250,200,44))*wv); put('wool_w',np.array((240,242,244))*wv)
ss=np.full((N,N,3),162.)*(1+.02*noise(86,.7))[...,None]; ss[[0,-1]]*=.84; ss[:,[0,-1]]*=.84; put('smooth',ss)
gl=np.full((N,N,3),226.); ga=np.zeros((N,N)); ga[[0,-1]]=1; ga[:,[0,-1]]=1;
for k in range(3): ga[3+k,6-k]=1; ga[8+k,12-k]=1
put('glass',gl*np.array([.93,1.,1.02]),ga)
dr=PK*np.array([.96,.93,.88]); da=np.ones((N,N)); dr[:, [0,-1]]*=.72; dr[[0,-1]]*=.72; dl=dr.copy()
for (y0,y1) in ((2,6),(9,13)):
    for (x0,x1) in ((3,7),(9,13)): dr[y0:y1,x0:x1]*=.62; dl[y0:y1,x0:x1]*=.80; dl[y0+1:y1-1,x0+1:x1-1]*=1.18
da[3:6,4:7]=0; da[3:6,9:12]=0; put('door_u',dr,da); put('door_l',dl)
lv=wrapblur(R(91).normal(size=(N,N)),1.3); put('lava',pal(q(lv,6),[(186,54,8),(214,78,10),(232,104,16),(244,136,26),(250,172,46),(255,214,92)]),emit=1.)
put('water',pal(q(noise(92,(.5,1.6)),4),[(62,104,182),(70,114,192),(80,124,200),(96,140,210)]))
wfn=noise(93,(1.6,.45)); put('wfall',pal(q(wfn,5),[(74,116,190),(92,136,204),(116,158,216),(150,186,230),(196,218,242)]))
fl=D1*np.array([.70,.62,.58]); fl[::4]*=.72; put('farm_top',fl)
def blades(seed,n,hmin,hmax,cols,lean=1.4):
    g=R(seed); t=np.zeros((N,N,3)); a=np.zeros((N,N))
    for i in range(n):
        x=g.uniform(1,15); h=g.uniform(hmin,hmax); l=g.uniform(-lean,lean); c=np.array(cols[g.integers(len(cols))],float)
        for y in range(int(h)): xx_=int(x+l*(y/h)**2*2);
        for y in range(int(h)):
            u=int(np.clip(x+l*(y/h)**2*2,0,15)); t[15-y,u]=c*(.66+.4*y/h); a[15-y,u]=1
    return t,a
t,a=blades(101,15,6,13,[(118,)*3,(136,)*3,(102,)*3]); put('tuft',t,a); t,a=blades(102,13,16,17,[(118,)*3,(134,)*3,(102,)*3],.8); put('tall_l',t,a); t,a=blades(103,10,5,14,[(118,)*3,(138,)*3],2.4); put('tall_u',t,a)
t,a=blades(104,18,8,15,[(206,176,86),(222,196,108),(182,150,66)],.7); put('wheat',t,a); t,a=blades(105,15,5,11,[(60,140,40),(82,164,52),(48,118,34)],2.); g=R(3);
for i in range(5): x=g.integers(2,14); t[14:16,x]=(236,132,30); a[14:16,x]=1
put('carrot',t,a)
def flower(seed,pet,cen):
    t=np.zeros((N,N,3)); a=np.zeros((N,N));
    for y in range(7,16): t[y,8]=(70,130,45); a[y,8]=1
    for (y,x) in ((12,7),(11,6),(13,9),(12,10)): t[y,x]=(78,142,50); a[y,x]=1
    for y in range(3,8):
        for x in range(6,11):
            if (y-5)**2+(x-8)**2<=5: t[y,x]=np.array(pet)*(.9+.2*((x+y)%2)); a[y,x]=1
    t[4:6,8]=cen; return t,a
for n,p,c in (('poppy',(216,38,30),(60,20,18)),('daisy',(246,246,246),(240,200,60)),('dandy',(252,220,50),(240,180,30))): t,a=flower(0,p,c); put(n,t,a)
t=np.array((120,92,52))*np.ones((N,N,3))*(1+.08*R(4).normal(size=(N,N,1))); t[0:6]=(255,214,120); t[0:3]=(255,244,200); put('torch',t,emit=0.); put('flame',np.full((N,N,3),(255.,206.,110.)),emit=1.)
put('furnace',(lambda f:(f.__setitem__((slice(9,14),slice(3,13)),(38,36,35)),f.__setitem__((slice(3,6),slice(4,12)),(60,58,56)),f)[-1])(cobble(33)*.55+np.array(ss)*.45))
put('iron',np.array((150,152,155))*(1+.03*R(6).normal(size=(N,N,1)))); put('dark',np.array((72,48,30))*(1+.06*R(7).normal(size=(N,N,1))))
IDX={n:i for i,n in enumerate(ORDER)}
def pack():
    T=np.stack([TEX[n][0] for n in ORDER]).astype(np.float32); c=T[...,:3]; T[...,:3]=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); E=np.array([TEX[n][1] for n in ORDER],np.float32); return T,E
if __name__=='__main__':
    import cv2; rows=[];row=[]
    for n in ORDER:
        t=TEX[n][0]; a=np.minimum(t[...,3:],1); im=t[...,:3]*a+(1-a)*.85; im=cv2.resize((im*255).astype(np.uint8),(112,112),interpolation=cv2.INTER_NEAREST); im=np.vstack([im,np.full((16,112,3),255,np.uint8)]); cv2.putText(im,n,(2,124),0,.38,(0,0,0),1); row.append(np.hstack([im,np.full((128,6,3),255,np.uint8)]))
        if len(row)==12: rows.append(np.hstack(row)); row=[]
    while row and len(row)<12: row.append(np.full((128,118,3),255,np.uint8))
    if row: rows.append(np.hstack(row))
    cv2.imwrite('tex.png',np.vstack(rows)[:,:,::-1]); print(len(ORDER))
