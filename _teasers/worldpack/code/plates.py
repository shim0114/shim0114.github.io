"""Render only the ground under the missing head in the two camera moves."""
import os, time
from loop import ground_frames
from pathlib import Path
os.environ['NOHEAD']='1'
import film as m
root=Path(__file__).resolve().parent.parent
os.chdir(root)
frames=Path('frames')
frames.mkdir(exist_ok=True)
def main():
    scene=m.Movie4(1080,8)
    L=scene.E.L; F=m.FIG
    L.setbody(F['boxes'],0,m.vp(F['tex']),m.vp(F['bc']),m.ctypes.c_float(F['br']))
    L.restrict_region(998,320,1920,1080)
    start=time.monotonic()
    for i in ground_frames():
        f=frames/f'{i:03d}.rgb'
        scene.A.glow.fill(0)
        scene.A.img.fill(0)
        scene.A.dep.fill(400)
        scene.A.mask.fill(0)
        scene.mat.fill(0)
        im=scene.frame(i/30.)
        im[320:,998:].copy().tofile(f.with_suffix('.part'))
        os.replace(f.with_suffix('.part'),f)
        print(i,round(time.monotonic()-start,2),flush=True)
if __name__=='__main__': main()
