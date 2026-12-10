import sys,subprocess,numpy as np
from PIL import Image
src=sys.argv[1]; W,H=180,320
raw=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf',f'scale={W}:{H},format=gray','-f','rawvideo','-'],capture_output=True).stdout
fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W)
y0,y1=int(H*.32),int(H*.95); x0,x1=int(W*.08),int(W*.92)
scales=np.exp(np.linspace(-0.06,0.06,121))
def sc(img,s):
    im=Image.fromarray(img); a=1/s; cx,cy=W/2,H/2
    return np.asarray(im.transform((W,H),Image.AFFINE,(a,0,cx-a*cx,0,a,cy-a*cy),resample=Image.BILINEAR),dtype=np.float32)
def shift_err(a,b):
    A=np.fft.fft2(a-a.mean());B=np.fft.fft2(b-b.mean());R=A*np.conj(B);R/=np.abs(R)+1e-9
    c=np.fft.ifft2(R).real; dy,dx=np.unravel_index(np.argmax(c),c.shape)
    if dy>a.shape[0]//2: dy-=a.shape[0]
    if dx>a.shape[1]//2: dx-=a.shape[1]
    bb=np.roll(np.roll(b,dy,0),dx,1); m=np.abs(a-bb)[8:-8,8:-8].mean(); return m,dx,dy
out=[]
for i in range(len(fr)-1):
    A=fr[i].astype(np.float32); best=None
    for s in scales:
        e,dx,dy=shift_err(sc(fr[i],s)[y0:y1,x0:x1],fr[i+1].astype(np.float32)[y0:y1,x0:x1])
        if best is None or e<best[0]: best=(e,s,dx,dy)
    out.append(best); print(f"{(i+1)/30:.3f} s={best[1]:.4f} dx={best[2]} dy={best[3]} err={best[0]:.1f}",flush=True)
