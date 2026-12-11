import sys,json,subprocess,numpy as np
SR=22050
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32)
def analyse(p,js=None,name=''):
    x=load(p); n=1024;h=512
    fr=np.lib.stride_tricks.sliding_window_view(x,n)[::h]*np.hanning(n)
    S=np.abs(np.fft.rfft(fr,axis=1)); t=np.arange(len(S))*h/SR
    rms=np.sqrt((fr**2).mean(1))+1e-9; db=20*np.log10(rms)
    speech=np.zeros(len(t),bool)
    if js:
        for s in json.load(open(js))['segments']:
            for w in s.get('words',[]):
                a,b=(w.get('s',w.get('start')),w.get('e',w.get('end'))); speech|=(t>=a)&(t<=b)
    flux=np.maximum(np.diff(np.log1p(S),axis=0),0).sum(1); flux=flux-flux.mean()
    ac=np.correlate(flux,flux,'full')[len(flux)-1:]
    lags=np.arange(len(ac))*h/SR; bpm=60/np.maximum(lags,1e-9); m=(bpm>70)&(bpm<180)
    best=bpm[m][np.argmax(ac[m])]; strength=ac[m].max()/ac[0]
    f=np.fft.rfftfreq(n,1/SR); cent=(S*f).sum(1)/(S.sum(1)+1e-9)
    bass=S[:,f<150].sum(1)/(S.sum(1)+1e-9)
    gap=~speech if js else np.ones(len(t),bool)
    print(f"{name:28s} dur {len(x)/SR:5.1f}s | speech {np.median(db[speech]) if speech.any() else float('nan'):6.1f} dB | gaps {np.median(db[gap]):6.1f} dB (10th pct {np.percentile(db,10):6.1f}) | tempo {best:5.1f} BPM (pulse {strength:.2f}) | centroid gaps {np.median(cent[gap]):5.0f} Hz | bass share gaps {np.median(bass[gap]):.2f}")
S='/tmp/claude-0/s/471695945480/scratchpad'
for p,j,nm in [(S+'/dl4/reel.mp4',S+'/r4/full.json','cream of rice ref'),(S+'/dl3/ref.mp4',S+'/ref_work/full.json','habit grid ref'),(S+'/dl5/reel.mp4',S+'/r5/full.json','energy drink ref'),(S+'/dl/reel.mp4',None,'car talk ref'),(S+'/dl2/insp.mp4',None,'inspiration reel 2')]:
    try: analyse(p,j,nm)
    except Exception as e: print(nm,'ERR',e)
