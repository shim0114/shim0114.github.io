"""Verify the decoded movie's seam, timing, and alignment to the source."""
from pathlib import Path
from character import VIDEO
import numpy as np,os,json,csv,subprocess as sp,hashlib
os.chdir(Path(__file__).resolve().parent.parent)
H,W=1080,1920
size=W*H*3//2
def movie(f):
    q=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,duration,avg_frame_rate,nb_frames:packet=pts','-of','json',f]))
    a=q['streams'][0]; times=sorted(int(p['pts']) for p in q['packets'])
    assert [a[k] for k in ('width','height','duration','avg_frame_rate','nb_frames')]==[1920,1080,'14.000000','30/1','420']
    assert times==[i*times[1] for i in range(420)]
    return sp.Popen(['ffmpeg','-v','error','-threads','2','-i',f,'-map','0:v:0','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1','-f','rawvideo','-'],stdout=sp.PIPE)
a=movie('source/nohead.mp4')
b=movie(VIDEO)
def err(u,v):
    return float(np.mean(np.abs(np.subtract(u,v,dtype=np.int16))))
def sample(q):
    return q[32:1040:4,30:980:4]
def plane(p):
    return np.frombuffer(p,np.uint8,count=W*H).reshape(H,W)
stats=[]
with open('verification.csv','w',newline='') as logfile:
    writer=csv.writer(logfile)
    writer.writerow(['frame','left_aligned_MAE','best_one_px_shift_MAE','luma_change_previous_frame','luma_change_previous_face_area'])
    for n in range(420):
        src=a.stdout.read(size); clip=b.stdout.read(size)
        assert len(src)==len(clip)==size
        if n==0: first=prev=clip
        if n==419: assert first==clip
        u=plane(src);v=plane(clip);c=plane(prev)
        k=err(sample(u),sample(v))
        alt=min(err(sample(u),v[32+y:1040+y:4,30+x:980+x:4]) for x,y in ((1,0),(-1,0),(0,1),(0,-1)))
        assert k<alt,(n,k,alt)
        d=err(v,c);e=err(v[360:1000,1150:1860],c[360:1000,1150:1860])
        writer.writerow([n,round(k,5),round(alt,5),round(d,5),round(e,5)])
        stats.append([k,alt,d,e])
        prev=clip
    for p in (a,b):
        if p.stdout.read() or p.wait(): raise ValueError('Unexpected decoder output')
print('Verified 420 frames. First and final frames match on all planes.',hashlib.sha256(first).hexdigest())
s=np.array(stats)
print('Mean direct vs. 1px offsets',s[:,0].mean(),s[:,1].mean())
print('Seam MAE last 5, first 5',s[-5:,2].round(4),s[0:5,2].round(4))
print('Head motion',s[::10,3].round(2))
