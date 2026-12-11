import sys,subprocess
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/471695945480/scratchpad'; SRC=S+'/ed_dl/energy.mov'; O=S+'/ed'
FONT=S+'/fonts/montserrat-600.woff'
W,H=2160,3840; T0=0.70; T1=22.10
CY=float(sys.argv[2]) if len(sys.argv)>2 else 0.17   # caption block centre, fraction of height
# (text lines, on, off) in source time
CAPS=[(['if you need an energy drink to','get through your day'],0.69,3.27),
(['I need you to stop for a second'],3.27,4.71),
(['and think'],4.71,6.04),
(['imagine how productive you','would be'],7.03,9.03),
(['if you had two energy drinks'],9.03,11.58),
(['and if you think two is good'],12.41,14.19),
(['imagine if you had three','energy drinks'],14.19,17.04),
(['just imagine how productive','you would be'],17.59,20.15)]
def font():
    # fit so 'if you need an energy drink to' spans 66.7% of width, as in the original
    f=ImageFont.truetype(FONT,100); w=f.getlength('if you need an energy drink to')
    return ImageFont.truetype(FONT,round(100*0.667*W/w))
def cap_png(lines,path):
    f=font(); im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    asc,desc=f.getmetrics(); lh=round((asc+desc)*1.0)
    top=CY*H-lh*len(lines)/2
    for k,t in enumerate(lines):
        tw=d.textlength(t,font=f)
        d.text((W/2-tw/2,top+k*lh),t,font=f,fill=(255,255,255,255),stroke_width=6,stroke_fill=(0,0,0,255))
    im.save(path)
step=sys.argv[1]
if step=='test':
    subprocess.run(['ffmpeg','-v','error','-y','-ss','1.5','-i',SRC,'-frames:v','1','-update','1',f'{O}/test_bg.png'],check=True)
    bg=Image.open(f'{O}/test_bg.png').convert('RGBA'); cap_png(CAPS[0][0],f'{O}/test_cap.png')
    bg.alpha_composite(Image.open(f'{O}/test_cap.png')); bg.convert('RGB').resize((540,960)).save(f'{O}/test.jpg')
elif step=='render':
    ins=['-ss',f'{T0}','-t',f'{T1-T0:.3f}','-i',SRC]; fc=''; last='0:v'
    fc=f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps=30,format=yuv420p[b];"; last='b'
    for k,(lines,a,b) in enumerate(CAPS):
        p=f'{O}/cap{k}.png'; cap_png(lines,p); ins+=['-loop','1','-framerate','30','-i',p]
        fc+=f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a-T0:.3f},{b-T0-0.001:.3f})':shortest=1[v{k}];"; last=f'v{k}'
    gain=sys.argv[3] if len(sys.argv)>3 else '0'
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc.rstrip(';')+f";[0:a]volume={gain}dB,alimiter=limit=0.84:level=false[a]",
        '-map',f'[{last}]','-map','[a]','-t',f'{T1-T0:.3f}','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',
        f'{S}/out/energy_drink_4k.mp4'],check=True); print('ok')
