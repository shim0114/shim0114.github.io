"""Re-light the footprint using the same scene, on the camera moves only."""
from pathlib import Path
import numpy as np, subprocess as sp
from scipy.ndimage import gaussian_filter
H,W=1080,1920
P=H*W
L,T=998,320
h,w=H-T,W-L
def split(arr,Y=H,X=W):
    p=X*Y
    return arr[:p].reshape(Y,X),arr[p:p+p//4].reshape(Y//2,X//2),arr[p+p//4:].reshape(Y//2,X//2)
def convert(rows):
    # Convert the ray-traced, unshadowed region with the source film's exact matrix.
    p=sp.Popen(['ffmpeg','-v','error','-threads','1','-s',f'{w}x{h}','-pix_fmt','rgb24','-f','rawvideo','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','rawvideo','-threads','1','-f','rawvideo','-'],stdin=sp.PIPE,stdout=sp.PIPE)
    for n in rows:
        src=Path(f'frames/{n:03d}.rgb').read_bytes()
        assert len(src)==w*h*3
        p.stdin.write(src)
        raw=p.stdout.read(w*h*3//2)
        assert len(raw)==w*h*3//2
        yield n,np.frombuffer(raw,dtype=np.uint8)
    p.stdin.close()
    if p.wait(): raise RuntimeError('Ground conversion failed')
def rgba_smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)
def diffmap(b,clean):
    baseline=split(b)[0][T:,L:]
    y=split(clean,h,w)[0]
    # Integrate signed shading change (compression and sampling noise have ~zero mean).
    slope=(y.astype(np.float32)-baseline).reshape(h//2,2,w//2,2).mean((1,3))
    slope=gaussian_filter(slope,6)
    return slope
