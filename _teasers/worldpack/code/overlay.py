"""Repaint just the original tracked object; never synthesize the background or photos."""
import ctypes as ct, os, subprocess as sp, json
from pathlib import Path
import numpy as np
from character import CHARACTER
import film as m
root=Path(__file__).resolve().parent.parent
os.chdir(root)
P=m.vp;F=ct.c_float
W,H=1920,1080
N=H*W*3//2
L=ct.CDLL(str(root/'code'/'walls.so'))
fig=m.FIG
L.setbody(fig['boxes'],fig['n'],P(fig['tex']),P(fig['bc']),F(fig['br']))
colors=np.ascontiguousarray(m.srgb(fig['tex']),dtype='f')
track=json.load(open('source/track.json'))
if track['frames']!=m.track()['frames']:raise ValueError('Source track mismatch')
if m.NF!=420 or m.FPS!=30:raise ValueError('Source duration mismatch')
def decoder(f,n=None):
    args=['ffmpeg','-v','error','-threads','2']
    if n is not None: args+=['-ss',f'{n/30:.9f}']
    args+=['-i',str(f)]
    if n is not None: args+=['-frames:v','1']
    return sp.Popen(args+['-an','-vsync','0','-c:v','rawvideo','-threads','1','-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
def raw(p):
    b=p.stdout.read(N)
    if len(b)!=N:raise EOFError(len(b))
    return np.frombuffer(b,np.uint8)
geom=None
out=np.empty(N,np.uint8)
def render(n,src,mask):
    global geom
    t=n/m.FPS
    frame=np.array(track['frames'][n][:8])
    if geom is None or not np.array_equal(geom[-1],frame):
        corner=(np.floor(frame.min(axis=0)/2).astype(int)-2)*2
        far=(np.ceil(frame.max(axis=0)/2).astype(int)+2)*2
        x0,y0=map(int,corner)
        w,h=map(int,far-corner)
        cache=np.empty((h,w,L.coat_size()),np.uint8)
        eye,R,f=m.camera(t,H)
        e=np.ascontiguousarray(eye,'f');r=np.ascontiguousarray(R,'f')
        L.surfaces(H,W,F(f),P(e),P(r),P(colors),x0,y0,w,h,P(cache),int(CHARACTER=='enderman'))
        geom=x0,y0,w,h,cache,frame
    x0,y0,w,h,cache,_=geom
    night=m.ramp(t,*m.T_DUSK) if t<m.T_C else 1-m.ramp(t,m.T_C+.12,m.T_C+1.46)
    warm=4*night*(1-night)
    hits=[a+1.71*q for i,a,q in m.STEPS[:-1]]
    h0=sum((16,4,4,1,1,1)[j] for j,t0 in enumerate(hits) if t>=t0)
    filled=(h0/27)*(1-m.ramp(t,m.T_C+.05,m.T_C+.50))
    glint=sum(np.exp(-((t-t0+.065)/.14)**2) for t0 in hits)
    stats=np.zeros(3,dtype=np.int64)
    L.composite(H,W,x0,y0,w,h,P(cache),P(src),P(mask),P(out),F(night),F(warm),F(filled),F(glint),P(stats))
    if stats[2]!=0:raise ValueError('Pixels outside the box changed')
    return out
