import re,sys,os
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps,ImageEnhance
S='/tmp/claude-0/s/471695945480/scratchpad'; T=S+'/npm3/node_modules/@fontsource/inter-tight/files/inter-tight-latin-'
PHOTO=sys.argv[1]; OUT=S+'/carousel2'; os.makedirs(OUT,exist_ok=True)
W,H=1080,1440
FN={'n':T+'500-normal.woff','b':T+'800-italic.woff','h':T+'800-normal.woff','arrow':'/usr/share/fonts/opentype/inter/Inter-Medium.otf'}
def font(k,s): return ImageFont.truetype(FN[k],s)
photo=ImageOps.exif_transpose(Image.open(PHOTO)).convert('RGB')
pw,ph=photo.size; th=int(pw*4/3)
photo=photo.crop((0,(ph-th)//2,pw,(ph-th)//2+th)) if th<=ph else photo
BG=ImageEnhance.Brightness(photo.resize((W,H),Image.LANCZOS)).enhance(0.45)

def toks_of(text,base='n'):
    out=[]
    for part in re.split(r'(\*\*.+?\*\*|__.+?__)',text):
        if not part: continue
        st=base
        if part.startswith(('**','__')): st='b'; part=part[2:-2]
        if part[:1].isspace() and out: out[-1]=(out[-1][0]+' ',out[-1][1])
        out+= [(w,st) for w in re.findall(r'\S+\s*',part)]
    return out
def track(d,t,fnt): return d.textlength(t,font=fnt)
def layout(d,toks,size,maxw,trk):
    lines=[[]];cw=0
    for w,st in toks:
        f=font(st,size); ww=d.textlength(w.rstrip(),font=f)*(1+trk)
        if cw+ww>maxw and lines[-1]: lines.append([]);cw=0
        lines[-1].append((w,st)); cw+=d.textlength(w,font=f)*(1+trk)
    return lines
def draw_line(d,ln,y,size,trk,prefix=None):
    # width with tracking applied by per-char drawing
    items=[]
    if prefix: items.append((prefix,'arrow'))
    items+=[(w if i<len(ln)-1 else w.rstrip(),st) for i,(w,st) in enumerate(ln)]
    def wid(t,st):
        f=font(st,size); return sum(f.getlength(c) for c in t)+trk*size*max(len(t)-1,0) if False else f.getlength(t)+trk*size*len(t)
    tot=sum(wid(t,st) for t,st in items)-trk*size
    x=W/2-tot/2
    for t,st in items:
        f=font(st,size)
        for c in t:
            d.text((x,y),c,font=f,fill='white'); x+=f.getlength(c)+trk*size
def block(paras):
    """paras: list of (kind,text). kind: h(headline), s(sub), p(body), a(arrow line), gap"""
    lay=Image.new('L',(W,H),0); d=ImageDraw.Draw(lay); rows=[]
    for kind,text in paras:
        if kind=='gap': rows.append(('gap',text)); continue
        size,trk,lh,base={'h':(98,-0.045,94,'h'),'k':(58,-0.03,70,'h'),'s':(40,-0.02,50,'n'),'p':(51,-0.035,61,'n'),'a':(51,-0.035,61,'n'),'t':(32,-0.01,42,'n'),'u':(56,-0.035,64,'b')}[kind]
        maxw=900 if kind!='h' else 960
        for i,ln in enumerate(layout(d,toks_of(text,base),size,maxw-(50 if kind=='a' else 0),trk)):
            rows.append((ln,size,trk,lh,'→ ' if (kind=='a' and i==0) else None))
    tot=sum(r[1] if r[0]=='gap' else r[3] for r in rows)
    y=H*0.48-tot/2
    for r in rows:
        if r[0]=='gap': y+=r[1]; continue
        ln,size,trk,lh,pre=r; draw_line(d,ln,y,size,trk,pre); y+=lh
    return lay
def compose(lay,extra=None):
    im=BG.copy().convert('RGBA')
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); a=lay.filter(ImageFilter.GaussianBlur(7)).point(lambda v:min(255,int(v*0.85)))
    sh.putalpha(a); im.alpha_composite(sh,(0,3))
    wt=Image.new('RGBA',(W,H),(255,255,255,0)); wt.putalpha(lay); im.alpha_composite(wt)
    return im.convert('RGB')

slides=[
 [('u','The Science Behind'),('h','Quality Sleep'),('gap',14),('s','(SIMPLE HABITS FOR DEEPER, BETTER SLEEP)'),('gap',60),('t','Written by **Myles**'),('t','(Swipe left)')],
 [('k','#1'),('h','Get morning light'),('gap',18),('p','Get outdoors within **30–60 minutes of waking up.**'),('gap',30),('a','Sunny day: 5–10 min'),('a','Cloudy: 10–15 min'),('a','Overcast: up to 30 min'),('gap',30),('p','__Morning sunlight__ helps reset your body clock.')],
 [('k','#2'),('h','Keep a consistent wake-up time'),('gap',18),('p','**Wake up at nearly the same time** every day, even after a bad night’s sleep.'),('gap',30),('p','A steady routine helps **regulate your body clock.**'),('gap',30),('p','__Consistency beats catching__ up on sleep.')],
 [('k','#3'),('h','Stop caffeine early'),('gap',18),('p','**Avoid caffeine for at least 8–10 hours** before bed.'),('gap',30),('p','The energy boost you get now could affect your recovery later.'),('gap',30),('p','__Better sleep starts__ with an earlier last coffee.')],
 [('k','#4'),('h','Lower the lights at night'),('gap',18),('p','Reduce bright lights and **limit harsh screen exposure** in the evening.'),('gap',30),('p','Too much light at night can delay melatonin release.'),('gap',30),('p','Let __darkness prepare your body__ for sleep.')],
 [('k','#5'),('h','Keep your room cool and dark'),('gap',18),('p','**Make your bedroom dark** and comfortably cool.'),('gap',30),('p','**Around 19°C works** well for many people.'),('gap',30),('p','__A cooler room__ can help you sleep better.')],
 [('k','#6'),('h','Be mindful of alcohol'),('gap',18),('p','Alcohol might make you feel sleepy, but it can **interrupt your sleep** and reduce its overall quality.'),('gap',30),('p','__Falling asleep faster__ doesn’t mean sleeping better.')],
 [('k','#7'),('h','Nap wisely or skip it'),('gap',18),('p','If you need a nap, **take it earlier in the day** and keep it short (10–30 minutes).'),('gap',30),('p','**Long or late naps** may make nighttime sleep harder.'),('gap',30),('p','__Don’t sacrifice tonight’s sleep__ to recover today.')],
 [('p','**Want help fixing your sleep, training and diet?**'),('gap',20),('p','Comment “SLEEP” and I’ll send you a message.')],
]
for i,s in enumerate(slides): compose(block(s)).save(f'{OUT}/{i+1:02d}.jpg',quality=95)
print('ok')
