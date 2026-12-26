"""WorldPack. Change the visibility of the head and its light footprint only."""
from pathlib import Path
import os, time
from scipy.ndimage import gaussian_filter
import subprocess as sp
import numpy as np
from layer import convert,diffmap,split,rgba_smooth,H,W,P,T,L,h,w
root=Path(__file__).resolve().parent.parent
os.chdir(root)
name='worldpack_alex_loop'
# The camera pushes at 0.55s. During the return the head holds through the release of the photos.
def visibility(n):
    t=n/30
    u=np.clip(min((t-.55)/(2.02-.55),(13.8-t)/(13.8-12.55)),0.,1.)
    return float(u*u*u*(10+u*(-15+6*u)))
def unshade(plate,clear):
    # Soft, spatially limited matte for the case's ground shadow.
    y=plate.copy()
    ya=split(y)
    value=diffmap(plate,clear)
    mask=rgba_smooth((value-.5)/2.45)
    mask*=rgba_smooth(np.arange(w//2,dtype=np.float32)/35.)[None,:]
    mask*=rgba_smooth(np.arange(h//2,dtype=np.float32)/32.)[:,None]
    mask=gaussian_filter(mask,2)
    for i,(dst,src) in enumerate(zip(ya,split(clear,h,w))):
        view=dst[T:,L:] if i==0 else dst[T//2:,L//2:]
        weight=mask.repeat(2,0).repeat(2,1) if i==0 else mask
        view[:]=np.rint(view+weight*(src.astype(np.float32)-view)).clip(0,255).astype('u1')
    return y
def dissolve(ground,character,k):
    if k<=0:return ground
    if k>=1:return character
    current=ground.copy()
    for i,(base,head) in enumerate(zip(split(current),split(character))):
        s=1 if i==0 else 2
        v=base[T//s:,L//s:]
        v[:]=np.rint(v+(head[T//s:,L//s:].astype(np.float32)-v)*k).clip(0,255).astype('u1')
    return current
def ground_frames():
    return [0] + [n for n in range(17,419) if visibility(n)<1]

def stream():
    # Import only for compositing. Ground rendering runs separately.
    import overlay
    clean_frames = iter(convert(ground_frames()))
    source = overlay.decoder("source/nohead.mp4")
    matte = overlay.decoder("source/matte_memory.mp4")
    for n in range(420):
        plate, mask = overlay.raw(source), overlay.raw(matte)
        opacity = visibility(n)
        if n == 0 or (17 <= n < 419 and opacity < 1):
            index, render = next(clean_frames)
            if index != n:
                raise ValueError("Ground frame out of order")
            ground = unshade(plate, render)
        if n == 0:
            first = ground
        if n <= 16 or n == 419:
            yield first
            continue
        head = overlay.render(n, plate, mask)
        data = head if opacity == 1 else dissolve(ground, head, opacity)
        if not np.array_equal(split(data)[0][:,:L], split(plate)[0][:,:L]):
            raise ValueError(f"Change outside the head at frame {n}")
        yield data
    if source.wait() or matte.wait() or next(clean_frames,None) is not None:
        raise RuntimeError("Failed to read scene or memory mask")

def main():
    (root/'video').mkdir(exist_ok=True)
    path=Path('video')/(name+'.mp4')
    raw=Path('video/stream.264')
    p=sp.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s','1920x1080','-r','30','-i','-',
           '-c:v','libx264','-threads','7','-preset','fast','-crf','12','-g','450','-bf','0',
           '-x264-params','aud=1:repeat-headers=1:scenecut=0','-an','-colorspace','bt709',
           '-color_primaries','bt709','-color_trc','bt709','-f','h264',str(raw)],stdin=sp.PIPE)
    start=time.monotonic()
    for n,data in enumerate(stream()):
        if n<419:p.stdin.write(memoryview(data))
        if n%50==0:print(n,round(time.monotonic()-start,1),flush=True)
    p.stdin.close()
    if p.wait(): raise RuntimeError('MP4 encoder failed')
    # Re-use the first independently decodable access unit to make the last decoded
    # frame identical, including its compression residual, with exactly 420 timestamps.
    aud=b'\x00\x00\x00\x01\x09'
    bitstream=raw.read_bytes()
    assert bitstream.startswith(aud) and bitstream.count(aud)==419
    with raw.open('ab') as f:f.write(bitstream[:bitstream.index(aud,5)])
    sp.run(['ffmpeg','-v','error','-y','-fflags','+genpts','-r','30','-f','h264','-i',str(raw),'-c:v','copy','-video_track_timescale','15360','-movflags','+faststart',str(path)],check=True)
    raw.unlink()
    print('done',path,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':main()
