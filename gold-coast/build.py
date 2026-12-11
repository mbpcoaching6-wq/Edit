import sys,os,re,subprocess
from PIL import Image,ImageDraw,ImageFont
S='/tmp/claude-0/s/471695945480/scratchpad'; SRC=S+'/gc_dl/gc.mp4'; OUT=S+'/out/gold_coast'; os.makedirs(OUT,exist_ok=True)
src=open('/tmp/claude-0/s/471695945480/scripts/var_build.py').read().split('# ---------- variant definitions')[0]
src=src.replace("WORDS=[(w['w'].strip(),w['s'],w['e']) for s in json.load(open(S+'/ed/tx.json'))['segments'] for w in s['words']]","WORDS=[]")
ns={}; exec(src,ns); ns['is_emo']=lambda c: ord(c)>=0x1F000 or c in '⚠⚡☕✅❌🏆\ufe0f'; shadowed,runs,emo_glyph,word_layer,box_layer=ns['shadowed'],ns['runs'],ns['emo_glyph'],ns['word_layer'],ns['box_layer']
W,H,FPS=1080,1920,30
COND=S+'/npm3/node_modules/@fontsource/barlow-condensed/files/barlow-condensed-latin-'
WORDS=[(m.group(1),float(m.group(2)),float(m.group(3))) for m in re.finditer(r'(\S+)\[([\d.]+)-([\d.]+)\]',open(S+'/gc/raw_tx3.txt').read())]
ns['WORDS']=WORDS; ns['HI']={'larp','larping','larpers','three','two','one','oxley','paradox','dingo','black','mclarens'}
END=36.766
def outline(lines,cy,size,weight='600',stroke=None,maxw=1000):
    f=ImageFont.truetype(COND+f'{weight}-normal.woff',size); st=stroke if stroke is not None else max(3,size//16)
    lh=int(size*1.08); es=int(size*0.85)
    im=Image.new('RGBA',(W,lh*len(lines)+2*st+20),(0,0,0,0)); d=ImageDraw.Draw(im)
    for k,t in enumerate(lines):
        rs=runs(t); wd=[(emo_glyph(c,es).width if e else d.textlength(c,font=f)) for c,e in rs]
        x=W/2-sum(wd)/2; y=10+st+k*lh
        for (c,e),w in zip(rs,wd):
            if e: im.alpha_composite(emo_glyph(c,es),(int(x),int(y+lh/2-es/2)))
            else: d.text((x,y+lh/2),c,font=f,fill='white',stroke_width=st,stroke_fill='black',anchor='lm')
            x+=w
    return im,(0,int(cy*H-im.height/2))
TITLE=['Best Larp Spots in','Gold Coast']
LAB=[(['Black Dingo'],2.13,12.17),(['Paradox'],12.17,23.53),(['The Oxley'],23.53,99)]
def title(lines=TITLE,size=112): return [(outline(lines,0.215,size,'600'),0,2.13,'src')]
def labels(L=LAB,size=74): return [(outline(l,0.115,size,'500',stroke=0),a,b,'src') for l,a,b in L]
RANK=[(['#3 Black Dingo'],2.13,12.17),(['#2 Paradox, Broadbeach'],12.17,23.53),(['#1 The Oxley 🏆'],23.53,99)]
def wordcaps():
    ch=ns['word_chunks'](3); out=[]
    for i,(ws,a,b) in enumerate(ch):
        nb=ch[i+1][1] if i+1<len(ch) and ch[i+1][1]-b<0.6 else b+0.15
        out.append((word_layer(ws,0.905,78),a,nb,'src'))
    return out
PROS=[(['✅ the view & the sun','❌ getting work done'],2.13,12.17),(['✅ city vibes & cool faces','✅ actually get things done'],12.17,23.53),(['✅ the most larpers on the Coast','✅ McLarens parked outside'],23.53,99)]
def pros(): return [(box_layer(l,0.905,44),a,b,'src') for l,a,b in PROS]
def tight():
    segs=[];a=WORDS[0][1];b=WORDS[0][2]
    for w,s,e in WORDS[1:]:
        if s-b>0.12: segs.append((max(0,a-0.06),b+0.06)); a=s
        b=e
    segs.append((max(0,a-0.06),min(END,b+0.25))); return segs
FULL=[(0,END)]
V={
 'gc01_tight_cut':dict(segs=tight(),sp=1.0,L=title()+labels()),
 'gc02_1.1x':dict(segs=FULL,sp=1.1,L=title()+labels()),
 'gc03_hook_pov':dict(segs=FULL,sp=1.0,L=title(["POV: you're a","Gold Coast larper 💻"])+labels()),
 'gc04_hook_cafes':dict(segs=FULL,sp=1.0,L=title(["Rating Gold Coast's","best laptop cafés ☕"],104)+labels()),
 'gc05_ranked_labels':dict(segs=FULL,sp=1.0,L=title()+labels(RANK)),
 'gc06_word_captions':dict(segs=FULL,sp=1.0,L=title()+labels()+wordcaps()),
 'gc07_pros_cons':dict(segs=FULL,sp=1.0,L=title()+labels()+pros()),
 'gc08_last_is_best':dict(segs=FULL,sp=1.0,L=title()+labels()+[(box_layer(['last one is the best 🤓'],0.905,48),0,2.13,'src'),(box_layer(['where should I go next? 👇'],0.905,48),33.4,99,'src')]),
 'gc09_stacked':dict(segs=tight(),sp=1.1,L=title()+labels(RANK)+wordcaps()),
 'gc10_progress_bar':dict(segs=FULL,sp=1.0,L=title()+labels(),bar=True),
}
def build(name):
    v=V[name]; sp=v['sp']; segs=v['segs']; cum=[];t=0
    for a,b in segs: cum.append(t); t+=(b-a)/sp
    dur=t
    def s2o(ts):
        for (a,b),c in zip(segs,cum):
            if a<=ts<b: return c+(ts-a)/sp
        for (a,b),c in zip(segs,cum):
            if ts<a: return c
        return dur
    L=[]
    for (img,pos),a,b,mode in v['L']:
        oa,ob=s2o(a),s2o(min(b,segs[-1][1]-0.001))
        if ob>oa: L.append((img,pos,oa,ob))
    fc='';n=len(segs)
    for i,(a,b) in enumerate(segs):
        fc+=f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{sp}[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS"+(f",atempo={sp}" if sp!=1 else '')+f"[a{i}];"
    fc+=''.join(f'[v{i}][a{i}]' for i in range(n))+f'concat=n={n}:v=1:a=1[v][araw];[araw]volume=3.6dB,alimiter=limit=0.84:level=false[a]'
    tmpa=f'{OUT}/{name}_a.wav'
    dec=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-filter_complex',fc,'-map','[v]','-r',str(FPS),'-s',f'{W}x{H}','-f','rawvideo','-pix_fmt','rgb24','-','-map','[a]',tmpa,'-y'],stdout=subprocess.PIPE)
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',f'{OUT}/{name}_v.mp4'],stdin=subprocess.PIPE)
    fs=W*H*3;i=0
    while True:
        buf=dec.stdout.read(fs)
        if len(buf)<fs: break
        tt=i/FPS; fr=Image.frombuffer('RGB',(W,H),buf).convert('RGBA')
        for img,pos,oa,ob in L:
            if oa<=tt<ob: fr.alpha_composite(img,pos)
        if v.get('bar'):
            ImageDraw.Draw(fr).rectangle((0,1622,int(W*tt/dur),1634),fill=(255,255,255,255))
        enc.stdin.write(fr.convert('RGB').tobytes()); i+=1
    enc.stdin.close(); enc.wait(); dec.wait()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{OUT}/{name}_v.mp4','-i',tmpa,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'{OUT}/{name}.mp4'],check=True)
    os.remove(tmpa); os.remove(f'{OUT}/{name}_v.mp4'); print(name,f'{dur:.2f}s',flush=True)
for nm in (sys.argv[1:] or list(V)): build(nm)
