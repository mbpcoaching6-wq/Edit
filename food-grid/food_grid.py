import sys,subprocess
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S='/tmp/claude-0/s/471695945480/scratchpad'; C=S+'/food_cut/'; W,H=1080,1920
FONT='/usr/share/fonts/opentype/inter/Inter-Bold.otf'
GRIDS={
 'hammer':[('Eat before training',['00_creamrice','01_honey','02_banana','03_ricecakes']),
           ('Eat after training',['04_chicken','05_rice','06_yoghurt','07_blueberries']),
           ('Eat before bed',['08_cottage','09_kiwi','10_chocolate','11_almonds'])],
 'lat':[('Eat when cutting',['04_chicken','12_eggwhites','13_strawberries','14_popcorn']),
        ('Eat when bulking',['15_bagels','16_granola','17_milk','18_mince']),
        ('Eat every day',['19_eggs','20_oats','06_yoghurt','21_berries'])]}
def overlay(rows,head_y=(0.424,0.604,0.776),gap=0.061,size=168,font=56):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype(FONT,font)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
    for (t,_),y in zip(rows,head_y): ds.text((W/2,y*H),t,font=f,anchor='mm',fill=(0,0,0,200),stroke_width=4,stroke_fill=(0,0,0,200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    d=ImageDraw.Draw(im)
    for (t,foods),y in zip(rows,head_y):
        d.text((W/2,y*H),t,font=f,anchor='mm',fill='white',stroke_width=2,stroke_fill=(20,20,20))
        cy=(y+gap)*H+size*0.15
        for k,fd in enumerate(foods):
            p=Image.open(C+fd+'.png'); p.thumbnail((size,size),Image.LANCZOS)
            cx=W/2+(k-1.5)*200
            ps=Image.new('RGBA',(p.width+30,p.height+30),(0,0,0,0)); a=p.split()[3].point(lambda v:v*0.45)
            ps.paste((0,0,0,255),(15,21),a); im.alpha_composite(ps.filter(ImageFilter.GaussianBlur(6)),(int(cx-p.width/2-15),int(cy-p.height/2-15)))
            im.alpha_composite(p,(int(cx-p.width/2),int(cy-p.height/2)))
    return im
if __name__=='__main__':
    name,start,dur,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
    ov=S+f'/food/{name}_ov.png'; overlay(GRIDS[name]).save(ov)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(start),'-t',str(dur),'-i',S+f'/food/{name}_base.mp4','-i',ov,
      '-filter_complex','[0:v][1:v]overlay=0:0,format=yuv420p','-c:v','libx264','-crf','17','-preset','slow','-r','30','-movflags','+faststart','-an',out],check=True)

# ---------- versions ----------
NAMES={'00_creamrice':'Cream of rice','01_honey':'Honey','02_banana':'Banana','03_ricecakes':'Rice cakes','04_chicken':'Chicken','05_rice':'White rice',
'06_yoghurt':'Greek yoghurt','07_blueberries':'Blueberries','08_cottage':'Cottage cheese','09_kiwi':'Kiwi','10_chocolate':'Dark choc','11_almonds':'Almonds',
'12_eggwhites':'Egg whites','13_strawberries':'Strawberries','14_popcorn':'Popcorn','15_bagels':'Bagels','16_granola':'Granola','17_milk':'Whole milk',
'18_mince':'Beef mince','19_eggs':'Eggs','20_oats':'Oats','21_berries':'Berries'}
HY=(0.424,0.604,0.776); GAP=0.061; SZ=168; FS=56
def layer_head(t,y,fill='white'):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype(FONT,FS)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((W/2,y*H),t,font=f,anchor='mm',fill=(0,0,0,200),stroke_width=4,stroke_fill=(0,0,0,200))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
    ImageDraw.Draw(im).text((W/2,y*H),t,font=f,anchor='mm',fill=fill,stroke_width=2,stroke_fill=(20,20,20)); return im
def layer_food(fd,k,y,name=False,size=SZ):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); p=Image.open(C+fd+'.png'); p.thumbnail((size,size),Image.LANCZOS)
    cx=W/2+(k-1.5)*200; cy=(y+GAP)*H+SZ*0.15-(14 if name else 0)
    ps=Image.new('RGBA',(p.width+30,p.height+30),(0,0,0,0)); ps.paste((0,0,0,255),(15,21),p.split()[3].point(lambda v:v*0.45))
    im.alpha_composite(ps.filter(ImageFilter.GaussianBlur(6)),(int(cx-p.width/2-15),int(cy-p.height/2-15))); im.alpha_composite(p,(int(cx-p.width/2),int(cy-p.height/2)))
    if name:
        f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',27)
        ImageDraw.Draw(im).text((cx,cy+size/2+20),NAMES[fd],font=f,anchor='mm',fill='white',stroke_width=3,stroke_fill=(15,15,15))
    return im
def layer_hook(lines):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); f=ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf',62); d=ImageDraw.Draw(im)
    emo=ns_emo()
    for i,t in enumerate(lines):
        y=0.085*H+i*80; txt,e=(t[:-2],t[-1]) if t.endswith(('🛒','👇','📌')) else (t,None)
        w=d.textlength(txt,font=f)+(70 if e else 0); x=W/2-w/2
        d.text((x,y),txt,font=f,anchor='lm',fill='white',stroke_width=5,stroke_fill='black')
        if e: im.alpha_composite(emo(e,60),(int(x+w-60),int(y-32)))
    return im
def ns_emo():
    EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
    import glob; EMO=(glob.glob('/usr/share/fonts/**/NotoColorEmoji*.ttf',recursive=True) or [EMO])[0]
    def g(c,size):
        e=Image.new('RGBA',(160,160),(0,0,0,0)); ImageDraw.Draw(e).text((80,80),c,font=ImageFont.truetype(EMO,109),embedded_color=True,anchor='mm')
        e=e.crop(e.getbbox()); return e.resize((size,size),Image.LANCZOS)
    return g
HOOK={'hammer':['Save this for your','next food shop 🛒'],'lat':['What to eat when','cutting vs bulking 👇']}
def version(name,v,out):
    rows=GRIDS[name]; L=[]  # (image, start_time)
    src=f'/tmp/claude-0/s/471695945480/scratchpad/food_dl/{name}.mov'; vf='scale=1080:1920:flags=lanczos,fps=30'; ss,dur=1.0,9.0
    for r,((t,foods),y) in enumerate(zip(rows,HY)):
        if v=='v1_pop_in':
            L.append((layer_head(t,y),r*0.9))
            for k,fd in enumerate(foods): L.append((layer_food(fd,k,y),r*0.9+0.15+k*0.15))
        else:
            L.append((layer_head(t,y,'#FFD400' if v=='v5_short_loop_yellow' else 'white'),0))
            for k,fd in enumerate(foods): L.append((layer_food(fd,k,y,name=(v=='v3_food_names')),0))
    if v=='v2_hook_title': L.append((layer_hook(HOOK[name]),0))
    if v=='v4_slow_mo': vf='setpts=PTS/0.75,'+vf; dur=9.0
    if v=='v5_short_loop_yellow': dur=6.5
    static=Image.new('RGBA',(W,H),(0,0,0,0)); timed=[]
    for im,t in L:
        if t==0: static.alpha_composite(im)
        else: timed.append((im,t))
    ins=['-ss',str(ss),'-i',src]; paths=[]
    p=S+f'/food/{name}_{v}_0.png'; static.save(p); paths.append((p,0))
    for i,(im,t) in enumerate(timed): p=S+f'/food/{name}_{v}_{i+1}.png'; im.save(p); paths.append((p,t))
    for p,_ in paths: ins+=['-i',p]
    fc=f'[0:v]{vf}[b0]'; last='b0'
    for i,(p,t) in enumerate(paths):
        en='' if t==0 else f":enable='gte(t,{t:.2f})'"
        fc+=f';[{last}][{i+1}:v]overlay=0:0{en}[b{i+1}]'; last=f'b{i+1}'
    fc+=f';[{last}]format=yuv420p[o]'
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc,'-map','[o]','-t',str(dur),'-c:v','libx264','-crf','17','-preset','slow','-r','30','-movflags','+faststart','-an',out],check=True)
