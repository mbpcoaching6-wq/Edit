import sys,json,subprocess,os,re
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/471695945480/scratchpad'; BASE=S+'/var/base.mov'; OUT=S+'/out/variants'; os.makedirs(OUT,exist_ok=True)
W,H,FPS=1080,1920,30
MONT=S+'/fonts/montserrat-600.woff'; BLACK='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
BOLD='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
WORDS=[(w['w'].strip(),w['s'],w['e']) for s in json.load(open(S+'/ed/tx.json'))['segments'] for w in s['words']]
CAPS=[(['if you need an energy drink to','get through your day'],0.69,3.27),(['I need you to stop for a second'],3.27,4.71),(['and think'],4.71,6.04),
(['imagine how productive you','would be'],7.03,9.03),(['if you had two energy drinks'],9.03,11.58),(['and if you think two is good'],12.41,14.19),
(['imagine if you had three','energy drinks'],14.19,17.04),(['just imagine how productive','you would be'],17.59,20.15)]
FULL=[(0.70,22.10)]
TIGHT=[(0.66,5.62),(6.96,11.20),(12.36,16.62),(17.52,22.10)]

# ---------- text renderers: each returns (RGBA image, (x,y)) ----------
def phrase_layer(lines,cy=0.19):
    f=ImageFont.truetype(MONT,100); f=ImageFont.truetype(MONT,round(100*0.667*W/f.getlength('if you need an energy drink to')))
    a,dsc=f.getmetrics(); lh=a+dsc; im=Image.new('RGBA',(W,lh*len(lines)+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k,t in enumerate(lines): d.text((W/2,10+k*lh),t,font=f,fill='white',stroke_width=3,stroke_fill='black',anchor='ma')
    return im,(0,int(cy*H-im.height/2))
def shadowed(im,r=8,op=0.8,dy=4):
    a=im.getchannel('A').filter(ImageFilter.GaussianBlur(r)).point(lambda v:int(v*op))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(a); out=Image.new('RGBA',im.size,(0,0,0,0)); out.alpha_composite(sh,(0,dy)); out.alpha_composite(im); return out
HI={'two','three','energy','drink','drinks','productive','stop'}
def word_layer(ws,cy=0.62,size=96,hl=True):
    f=ImageFont.truetype(BLACK,size); txt=[re.sub(r'[^\w\']','',w).upper() for w in ws]
    im=Image.new('RGBA',(W,size*2),(0,0,0,0)); d=ImageDraw.Draw(im)
    tot=sum(d.textlength(t,font=f) for t in txt)+d.textlength(' ',font=f)*(len(txt)-1); x=W/2-tot/2
    for t in txt:
        col=(255,222,0) if (hl and t.lower() in HI) else (255,255,255)
        d.text((x,size*0.4),t,font=f,fill=col,stroke_width=8,stroke_fill='black'); x+=d.textlength(t+' ',font=f)
    return shadowed(im,6,0.6,3),(0,int(cy*H-im.height/2))
def is_emo(c): return ord(c)>=0x1F000 or c in '⚠⚡\ufe0f'
def runs(t):
    out=[]
    for c in t:
        e=is_emo(c)
        if c=='\ufe0f': continue
        if out and out[-1][1]==e and not e: out[-1][0]+=c
        else: out.append([c,e])
    return out
def emo_glyph(c,size):
    e=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(e).text((80,80),c,font=ImageFont.truetype(EMO,109),embedded_color=True,anchor='mm')
    e=e.crop(e.getbbox()); k=size/e.height; return e.resize((max(1,int(e.width*k)),size),Image.LANCZOS)
def box_layer(lines,cy,size=50,font=BOLD,fg='black',bg='white'):
    f=ImageFont.truetype(font,size); pad=22; lh=int(size*1.42); es=int(size*0.95)
    im=Image.new('RGBA',(W,lh*len(lines)+30),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k,t in enumerate(lines):
        rs=runs(t); widths=[(emo_glyph(c,es).width if e else d.textlength(c,font=f)) for c,e in rs]
        tw=sum(widths); y=10+k*lh; x=W/2-tw/2
        d.rounded_rectangle((x-pad,y,x+tw+pad,y+lh),14,fill=bg)
        for (c,e),w in zip(rs,widths):
            if e: g=emo_glyph(c,es); im.alpha_composite(g,(int(x),int(y+lh/2-es/2)))
            else: d.text((x,y+lh/2),c,font=f,fill=fg,anchor='lm')
            x+=w
    return im,(0,int(cy*H-im.height/2))
def emoji_row(n,cy=0.72,sz=150):
    e=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(e).text((80,80),'⚡',font=ImageFont.truetype(EMO,109),embedded_color=True,anchor='mm')
    e=e.crop(e.getbbox()).resize((sz,sz),Image.LANCZOS); im=Image.new('RGBA',(W,sz+40),(0,0,0,0))
    for i in range(n): im.alpha_composite(e,(int(W/2-(n*sz+(n-1)*20)/2+i*(sz+20)),20))
    return shadowed(im,10,0.7,4),(0,int(cy*H-im.height/2))
def word_chunks(maxn=3):
    out=[];cur=[]
    for w,s,e in WORDS:
        cur.append((w,s,e))
        if len(cur)>=maxn or w[-1] in ',.' or w.lower().strip('.,') in ('think','drinks','be','day','good','second'):
            out.append(cur);cur=[]
    if cur: out.append(cur)
    return [([w for w,_,_ in c],c[0][1],c[-1][2]) for c in out]

# ---------- variant definitions ----------
def ph(cy=0.19): return [(phrase_layer(l,cy),a,b,'src',False) for l,a,b in CAPS]
def wd(cy=0.62,hl=True):
    ch=word_chunks(); out=[]
    for i,(ws,a,b) in enumerate(ch):
        nb=ch[i+1][1] if i+1<len(ch) and ch[i+1][1]-b<0.6 else b+0.15
        out.append((word_layer(ws,cy,hl=hl),a,nb,'src',True))
    return out
def boxcaps(cy):
    return [(box_layer(l,cy),a,b,'src',False) for l,a,b in CAPS]
V={
 'v01_control':dict(segs=FULL,speed=1.0,layers=ph()),
 'v02_tight_cut':dict(segs=TIGHT,speed=1.0,layers=ph()),
 'v03_tight_1.15x':dict(segs=TIGHT,speed=1.15,layers=ph()),
 'v04_word_captions':dict(segs=TIGHT,speed=1.0,layers=wd()),
 'v05_punch_zooms':dict(segs=[(0.66,3.25,1.0),(3.25,5.62,1.16),(6.96,9.06,1.0),(9.06,11.20,1.2),(12.36,14.10,1.0),(14.10,16.62,1.25),(17.52,22.10,1.0)],speed=1.0,layers=ph()),
 'v06_cold_open':dict(segs=[(20.05,21.35)]+TIGHT,speed=1.0,layers=ph()+[(box_layer(['me after my 3rd energy drink of the day 💀'],0.19,46),0,1.30,'out',False)]),
 'v07_pov_hook':dict(segs=TIGHT,speed=1.0,layers=ph(0.25)+[(box_layer(['POV: you need 3 energy drinks','to get through the day 💀'],0.10,46),0,99,'out',False)]),
 'v08_counter':dict(segs=TIGHT,speed=1.0,layers=ph()+[(emoji_row(1),1.66,9.82,'src',True),(emoji_row(2),9.82,14.96,'src',True),(emoji_row(3),14.96,19.9,'src',True)]),
 'v09_question':dict(segs=TIGHT,speed=1.0,layers=boxcaps(0.24)+[(box_layer(['be honest… how many do you have a day? 👇'],0.10,44,BOLD,'white',(20,20,20)),0,99,'out',False),(box_layer(['comment your number 👇'],0.62,60),99,99,'end',False)]),
 'v10_fast_loop':dict(segs=[(0.66,5.62),(6.96,11.20),(12.36,16.62),(17.52,21.20)],speed=1.1,layers=wd(0.66,hl=False)+[(box_layer(['energy drink addicts watch this ⚠️'],0.12,48),0,2.0,'out',False)]),
}

def build(name):
    v=V[name]; sp=v['speed']; segs=[(s[0],s[1],s[2] if len(s)>2 else 1.0) for s in v['segs']]
    cum=[];t=0
    for a,b,z in segs: cum.append(t); t+=(b-a)/sp
    dur=t; nfr=int(round(dur*FPS))
    def s2o(ts):  # source time -> output time (first matching segment, skipping cold-open if dup)
        for (a,b,z),c in zip(segs,cum):
            if a<=ts<b and not (name=='v06_cold_open' and c==0): return c+(ts-a)/sp
        # clamp into nearest following segment start
        for (a,b,z),c in zip(segs,cum):
            if ts<a and not (name=='v06_cold_open' and c==0): return c
        return dur
    # resolve layers to output windows
    L=[]
    for (img,pos),a,b,mode,pop in v['layers']:
        if mode=='src': oa,ob=s2o(a),s2o(min(b,segs[-1][1]-0.001))
        elif mode=='end': oa,ob=dur-1.2,dur
        else: oa,ob=a,min(b,dur)
        if ob>oa: L.append((img,pos,oa,ob,pop))
    # ffmpeg: trim+concat+speed
    fc='';n=len(segs)
    for i,(a,b,z) in enumerate(segs):
        fc+=f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{sp}[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS"+(f",atempo={sp}" if sp!=1 else '')+f"[a{i}];"
    fc+=''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[v][a]'
    tmpa=f'{OUT}/{name}_a.wav'
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',BASE,'-filter_complex',fc,'-map','[v]','-r',str(FPS),'-f','rawvideo','-pix_fmt','rgb24','-','-map','[a]',tmpa,'-y'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',f'{OUT}/{name}_v.mp4'],stdin=subprocess.PIPE)
    fs=W*H*3; i=0
    while True:
        buf=dec.stdout.read(fs)
        if len(buf)<fs: break
        t=i/FPS; fr=Image.frombuffer('RGB',(W,H),buf)
        # zoom for this segment
        z=1.0
        for (a,b,zz),c in zip(segs,cum):
            if c<=t: z=zz
        if z!=1.0:
            cw,ch=W/z,H/z; x0=(W-cw)/2; y0=(H-ch)*0.30
            fr=fr.transform((W,H),Image.AFFINE,(cw/W,0,x0,0,ch/H,y0),Image.BICUBIC)
        fr=fr.convert('RGBA')
        for img,pos,oa,ob,pop in L:
            if oa<=t<ob:
                if pop and t-oa<0.1:
                    k=0.82+0.18*((t-oa)/0.1); im2=img.resize((int(img.width*k),int(img.height*k)),Image.BILINEAR)
                    fr.alpha_composite(im2,(int(pos[0]+(img.width-im2.width)/2),int(pos[1]+(img.height-im2.height)/2)))
                else: fr.alpha_composite(img,pos)
        enc.stdin.write(fr.convert('RGB').tobytes()); i+=1
    enc.stdin.close(); enc.wait(); dec.wait()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{OUT}/{name}_v.mp4','-i',tmpa,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{OUT}/{name}.mp4'],check=True)
    os.remove(tmpa); os.remove(f'{OUT}/{name}_v.mp4'); print(name,f'{dur:.2f}s',i,'frames',flush=True)
names=sys.argv[1:] or list(V)
for nm in names: build(nm)
