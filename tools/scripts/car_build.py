import re,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
S='/tmp/claude-0/s/471695945480/scratchpad'; F=S+'/npm3/node_modules/@fontsource/'
PHOTO=sys.argv[1]; OUT=S+'/carousel'
import os; os.makedirs(OUT,exist_ok=True)
W,H=1080,1440; BG=(249,248,246); INK=(17,17,17); CARD=(213,213,213)
def f(name,size): return ImageFont.truetype(name,size)
GAR=F+'eb-garamond/files/eb-garamond-latin-400-normal.woff'; GARB=F+'eb-garamond/files/eb-garamond-latin-700-normal.woff'
TITLE=F+'playfair-display/files/playfair-display-latin-800-normal.woff'; DISP=F+'dm-serif-display/files/dm-serif-display-latin-400-normal.woff'
INTER='/usr/share/fonts/opentype/inter/Inter-Regular.otf'; INTERB='/usr/share/fonts/opentype/inter/Inter-Bold.otf'; INTERSB='/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'

def dots(d,active):
    fnt=f(INTERSB,21); xs=[346+i*56 for i in range(8)]
    for i,x in enumerate(xs):
        t=f'{i+1:02d}'; tw=d.textlength(t,font=fnt)
        if i+1==active: d.ellipse((x-21,75-21,x+21,75+21),fill=(222,222,222),outline=(150,150,150),width=2)
        d.text((x-tw/2,75),t,font=fnt,fill=INK,anchor='lm')
def brand(d):
    t='MYLES  |  ONLINE COACHING'; fnt=f(INTERB,22); tw=d.textlength(t,font=fnt)
    d.text((W/2-tw/2,1378),t,font=fnt,fill=INK)
def rich(d,x,y,text,size,maxw,lh):
    """**bold**, __underline__. returns y after the paragraph"""
    toks=[]
    for part in re.split(r'(\*\*.+?\*\*|__.+?__)',text):
        if not part: continue
        st='b' if part.startswith('**') else 'u' if part.startswith('__') else 'n'
        if st!='n': part=part[2:-2]
        if part[:1].isspace() and toks: toks[-1]=(toks[-1][0]+' ',toks[-1][1])
        for w in re.findall(r'\S+\s*',part): toks.append((w,st))
    fn={'n':f(GAR,size),'u':f(GAR,size),'b':f(GARB,size)}
    lines=[[]]; cw=0
    for w,st in toks:
        ww=d.textlength(w.rstrip(),font=fn[st])
        if cw+ww>maxw and lines[-1]: lines.append([]); cw=0
        lines[-1].append((w,st)); cw+=d.textlength(w,font=fn[st])
    for ln in lines:
        cx=x
        for i,(w,st) in enumerate(ln):
            t=w if i<len(ln)-1 else w.rstrip()
            d.text((cx,y),t,font=fn[st],fill=INK)
            tw=d.textlength(t,font=fn[st])
            if st=='u':
                ul=tw if (i==len(ln)-1 or ln[i+1][1]!='u') else d.textlength(t,font=fn[st])
                ul=d.textlength(t.rstrip(),font=fn[st]) if (i==len(ln)-1 or ln[i+1][1]!='u') else tw
                d.line((cx,y+size*1.02,cx+ul,y+size*1.02),fill=INK,width=2)
            cx+=tw
        y+=lh
    return y
def emoji_img(ch,size):
    e=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(e).text((80,80),ch,font=f(EMO,109),embedded_color=True,anchor='mm')
    return e.crop(e.getbbox()).resize((size,size),Image.LANCZOS)
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,*im.size),r,fill=255); im.putalpha(m); return im

def tip(n,emos,head,paras,bullets=None):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); dots(d,n+1)
    card=Image.new('RGBA',(850,405),CARD+(255,))
    k=len(emos); sz=230 if k==1 else 190
    for i,ch in enumerate(emos):
        e=emoji_img(ch,sz); cx=425+(i-(k-1)/2)*260
        card.alpha_composite(e,(int(cx-sz/2),int(202-sz/2)))
    im.paste(rounded(card,28),(115,145),rounded(card.copy(),28))
    # #n label
    lab=f'#{n}'; lf=f(DISP,50); tw=d.textlength(lab,font=lf)
    d.rectangle((140,520,140+tw+16,578),fill=INK); d.text((148,549),lab,font=lf,fill='white',anchor='lm')
    hf=f(GARB,66); y=600
    # heading wrap
    words=head.split(); line=''; hl=[]
    for w in words:
        if d.textlength((line+' '+w).strip(),font=hf)>820: hl.append(line); line=w
        else: line=(line+' '+w).strip()
    hl.append(line)
    for l in hl: d.text((140,y),l,font=hf,fill=INK); y+=70
    y+=12
    for i,p in enumerate(paras):
        if p=='BULLETS':
            for b in bullets:
                d.ellipse((152,y+26,166,y+40),fill=INK); rich(d,192,y,b,56,720,64); y+=64
            y+=40; continue
        y=rich(d,140,y,p,56,770,64)+44
    brand(d); return im

TIPS=[
 (['☀️'],'Get morning light',['Get outdoors within **30–60 minutes of waking up.**','BULLETS','__Morning sunlight__ helps reset your body clock.'],['Sunny day: 5–10 min','Cloudy: 10–15 min','Overcast: up to 30 min']),
 (['⏰'],'Keep a consistent wake-up time',['**Wake up at nearly the same time** every day, even after a bad night’s sleep.','A steady routine helps **regulate your body clock.**','__Consistency beats catching__ up on sleep.']),
 (['☕','🚫'],'Stop caffeine early',['**Avoid caffeine for at least 8–10 hours** before bed.','The energy boost you get now could affect your recovery later.','__Better sleep starts__ with an earlier last coffee.']),
 (['💡','📱'],'Lower the lights at night',['Reduce bright lights and **limit harsh screen exposure** in the evening.','Too much light at night can delay melatonin release.','Let __darkness prepare your body__ for sleep.']),
 (['❄️','🌙'],'Keep your room cool and dark',['**Make your bedroom dark** and comfortably cool.','**Around 19°C works** well for many people.','__A cooler room__ can help you sleep better.']),
 (['🍺','🍷'],'Be mindful of alcohol',['Alcohol might make you feel sleepy, but it can **interrupt your sleep** and reduce its overall quality.','__Falling asleep faster__ doesn’t mean sleeping better.']),
 (['😴'],'Nap wisely or skip it',['If you need a nap, **take it earlier in the day** and keep it short (10–30 minutes).','**Long or late naps** may make nighttime sleep harder.','__Don’t sacrifice tonight’s sleep__ to recover today.']),
]
photo=ImageOps.exif_transpose(Image.open(PHOTO)).convert('RGB')

# ---- cover
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im); dots(d,1)
pw=980; ph=int(pw*photo.height/photo.width)   # photo panel
p=photo.resize((pw,ph),Image.LANCZOS).crop((0,int(ph*0.34),pw,int(ph*0.34)+880))
m=Image.new('L',p.size,255); md=ImageDraw.Draw(m)
for yy in range(260):  # fade bottom into page
    md.line((0,880-yy,pw,880-yy),fill=int(255*yy/260))
p=rounded(p.convert('RGBA'),34); a=p.getchannel('A'); from PIL import ImageChops; p.putalpha(ImageChops.multiply(a,m))
im.paste(p,(50,560),p)
t1='The Science Behind'; t1f=f(TITLE,62); d.text((W/2,170),t1,font=t1f,fill=INK,anchor='mm')
t2f=f(DISP,158); d.text((W/2,315),'Quality Sleep',font=t2f,fill=INK,anchor='mm')
d.text((W/2,456),'(SIMPLE HABITS FOR DEEPER, BETTER SLEEP)',font=f(INTER,33),fill=INK,anchor='mm')
# swipe button
d.rectangle((852,1236,932,1316),fill=(60,60,60)); d.line((881,1256,903,1276,881,1296),fill='white',width=5)
d.text((892,1345),'(Swipe left)',font=f(GAR,24),fill=INK,anchor='mm')
d.text((54,1330),'Written by',font=ImageFont.truetype(F+'eb-garamond/files/eb-garamond-latin-400-italic.woff',24),fill=INK)
d.text((54,1360),'Myles',font=f(GAR,32),fill=INK)
im.save(f'{OUT}/01.jpg',quality=95)
for i,t in enumerate(TIPS): tip(i+1,*t).save(f'{OUT}/{i+2:02d}.jpg',quality=95)

# ---- slide 9: CTA on the photo
c=photo.copy(); cw,ch=c.size; th=int(cw*4/3)
if th>ch: tw=int(ch*3/4); c=c.crop(((cw-tw)//2,0,(cw-tw)//2+tw,ch))
else: c=c.crop((0,(ch-th)//2,cw,(ch-th)//2+th))
c=c.resize((W,H),Image.LANCZOS); d=ImageDraw.Draw(c)
def pill(y,text,size):
    fnt=f(GAR,size); tw=d.textlength(text,font=fnt)
    d.rounded_rectangle((W/2-tw/2-18,y-size*0.75,W/2+tw/2+18,y+size*0.75),12,fill=(30,30,30))
    d.text((W/2,y),text,font=fnt,fill='white',anchor='mm')
pill(215,'Want help fixing your sleep, training and diet?',40)
pill(285,'Comment “SLEEP” and I’ll send you a message.',40)
c.save(f'{OUT}/09.jpg',quality=95); print('ok')
