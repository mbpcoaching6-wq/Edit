import sys,subprocess,numpy as np
SR=22050
def load(p):
    b=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.float32)
def beat_grid(p):
    x=load(p); n=1024;h=128
    fr=np.lib.stride_tricks.sliding_window_view(x,n)[::h]*np.hanning(n)
    S=np.log1p(np.abs(np.fft.rfft(fr,axis=1))); f=np.fft.rfftfreq(n,1/SR)
    fl=np.maximum(np.diff(S[:,f<200],axis=0),0).sum(1)  # low-band flux = kicks
    fl-=fl.mean(); ac=np.correlate(fl,fl,'full')[len(fl)-1:]
    lag=np.arange(len(ac))*h/SR; m=(lag>0.33)&(lag<0.86)
    i=np.argmax(np.where(m,ac,-1e9)); a,b,c=ac[i-1],ac[i],ac[i+1]; d=0.5*(a-c)/(a-2*b+c)
    period=(i+d)*h/SR
    t=np.arange(len(fl))*h/SR; ph=np.linspace(0,period,200,endpoint=False)
    score=[fl[(np.round(((t%period)-q)/ (h/SR))==0)].sum() if False else fl[np.abs(((t-q+period/2)%period)-period/2)<0.012].sum() for q in ph]
    return period, ph[int(np.argmax(score))]
if __name__=='__main__':
    for p in sys.argv[1:]: per,ph=beat_grid(p); print(p.split('/')[-1],f'period {per:.4f}s = {60/per:.2f} BPM, first beat phase {ph:.3f}s')

LUFS={'cor_A':-15.7,'cor_B':-15.1,'hab_A':-12.0,'hab_B':-14.2}
def mix(video,track,kind,sp,out):
    M='/tmp/claude-0/s/471695945480/scratchpad/music/'
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',video]))
    if kind=='hab':
        per,ph=beat_grid(M+track+'.mp3'); P2=3.8/(8*sp); k=per/P2; ph2=ph/k
        off=(ph2-4.4/sp)%P2
        mchain=f"atempo={k:.5f},atrim=start={off:.4f},asetpts=PTS-STARTPTS,volume={-19-LUFS[track]:.2f}dB"
        duck="sidechaincompress=threshold=0.03:ratio=8:attack=15:release=350:makeup=1"
    else:
        mchain=f"volume={-27-LUFS[track]:.2f}dB"
        duck="sidechaincompress=threshold=0.04:ratio=3:attack=20:release=400:makeup=1"
    fc=(f"[0:a]asplit=2[v1][key];[1:a]aresample=48000,aformat=channel_layouts=stereo,{mchain},atrim=0:{dur:.3f},afade=t=in:d=0.05,afade=t=out:st={dur-0.6:.3f}:d=0.6[m];"
        f"[m][key]{duck}[md];[v1][md]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.84:level=false[a]")
    subprocess.run(['ffmpeg','-v','error','-y','-i',video,'-i',M+track+'.mp3','-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',out],check=True)
