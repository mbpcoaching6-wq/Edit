import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/471695945480/scratchpad'; D=S+'/cor_dl'; O=S+'/cor'
F=S+'/npm2/'
HEAD=F+'pkg_fontsource-poppins/files/poppins-latin-800-normal.woff'
SUB=F+'pkg_fontsource-poppins/files/poppins-latin-500-normal.woff'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W,H=2160,3840; FPS=30
SEG=[(0.000,1.267,'1942',0.90,0),(1.267,2.367,'1945',1.40,0),(2.367,3.767,'1945',3.20,1),(3.767,4.500,'1945',5.30,1),
(4.500,6.667,'1947',11.80,0),(6.667,7.967,'1912',2.57,0),(7.967,8.467,'1916',2.00,0),(8.467,9.000,'1916',4.60,0),
(9.000,9.433,'1917',2.00,0),(9.433,10.033,'1917',3.20,0),(10.033,10.500,'1918',4.50,0),(10.500,11.133,'1919',9.40,0),
(11.133,11.733,'1920',5.20,0),(11.733,12.333,'1921',1.40,0),(12.333,12.933,'1925',2.40,0),(12.933,13.267,'1927',0.87,0),(13.267,14.033,'1928',4.90,0),
(14.033,15.000,'1930',0.00,0),(15.000,16.000,'1933',0.40,0),(16.000,17.000,'1930',2.50,0),(17.000,18.600,'1935',0.90,0),
(18.600,19.233,'1936',2.00,0),(19.233,20.033,'1936',7.60,0),(20.033,20.700,'1937',2.90,0),(20.700,21.400,'1937',6.00,0),
(21.400,22.167,'1946',0.00,0),(22.167,23.267,'1945',12.50,0),(23.267,24.667,'1945',15.30,1),(24.667,26.767,'1945',7.50,0),
(26.767,27.267,'1942',2.20,0)]
ORANGE=(255,146,28)
def fit(path,cap):
    f=ImageFont.truetype(path,100); b=f.getbbox('H'); h=b[3]-b[1]
    return ImageFont.truetype(path,max(8,round(100*cap/h)))
def label(name,lines):
    # lines: (text,kind,cap1080,cy1080,color)  kind head/sub/emoji
    txt=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('RGBA',(W,H),(0,0,0,0))
    dt=ImageDraw.Draw(txt); ds=ImageDraw.Draw(sh); maxcap=0
    for text,kind,cap,cy,col in lines:
        cap*=2; cy*=2; maxcap=max(maxcap,cap)
        if kind=='emoji':
            ef=ImageFont.truetype(EMO,109); im=Image.new('RGBA',(400*len(text),160),(0,0,0,0))
            ImageDraw.Draw(im).text((0,0),text,font=ef,embedded_color=True); im=im.crop(im.getbbox())
            s=cap/im.height; im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
            txt.alpha_composite(im,(W//2-im.width//2,int(cy-im.height/2))); continue
        f=fit(HEAD if kind=='head' else SUB,cap)
        hb=f.getbbox('H'); tw=dt.textlength(text,font=f)
        x=W/2-tw/2; y=cy-(hb[1]+hb[3])/2
        ds.text((x,y),text,font=f,fill=(0,0,0,255),stroke_width=round(cap*0.14),stroke_fill=(0,0,0,255))
        dt.text((x,y),text,font=f,fill=col+(255,))
    sh=sh.filter(ImageFilter.GaussianBlur(maxcap*0.28))
    a=sh.getchannel('A').point(lambda v:min(255,int(v*1.6))); sh.putalpha(a)
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(sh); out.alpha_composite(txt)
    p=f'{O}/labels/{name}.png'; out.save(p); return p
WH=(255,255,255)
LAB=[ # name, t0, t1, lines
('title',0.0,6.667,[('HONEY CRUNCH','head',63,271,ORANGE),('CREAM OF RICE','head',65,364,WH),('300 Cals | 70g Carbs','sub',37,462,WH)]),
('code',7.1,7.967,[('Code: Myles15','sub',47,296,WH),('15% off at FitFam','sub',47,362,WH)]),
('rice',7.967,9.0,[('60 GRAMS','head',51,240,WH),('Applied Nutrition Cream of Rice','sub',38,318,WH)]),
('water',9.0,10.033,[('225 ML','head',51,240,WH),('Water','sub',44,318,WH)]),
('salt',10.033,11.133,[('Good amount of','sub',36,297,WH),('SALT & CINNAMON','head',46,369,WH)]),
('mins',12.333,13.267,[('2:00 MINS','head',51,445,WH)]),
('micro',14.7,17.9,[('MICROWAVE','head',60,288,WH),('IN 45 SEC INCREMENTS','head',32,359,WH)]),
('pops',18.6,20.033,[('15 GRAMS','head',51,240,WH),('Rice Pops','sub',44,318,WH)]),
('honey',20.033,21.4,[('10 GRAMS','head',51,240,WH),('Honey','sub',44,318,WH)]),
('cals',21.4,24.667,[('300 CALS','head',56,307,WH),('5g P | 70g C | 1g F','sub',40,389,WH)]),
('save',24.733,27.267,[('SAVE THIS','head',47,300,WH),('✅','emoji',58,372,None)]),
('comment',25.433,27.267,[('COMMENT OTHER IDEAS','head',38,1205,WH),('⬇️⬇️','emoji',50,1268,None)]),
]
step=sys.argv[1]
if step=='labels':
    for n,a,b,l in LAB: label(n,l)
    print('labels ok')
elif step=='segs':
    for i,(a,b,c,s,z) in enumerate(SEG):
        n=round(b*FPS)-round(a*FPS)
        vf=f'scale={W}:{H}:flags=lanczos'
        if z: vf=f'scale={round(W*1.15)}:{round(H*1.15)}:flags=lanczos,crop={W}:{H}'
        vf+=',setsar=1,fps=30,format=yuv420p'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{s:.3f}','-i',f'{D}/IMG_{c}.MOV','-an','-vf',vf,'-frames:v',str(n),
            '-c:v','libx264','-preset','veryfast','-crf','12','-r','30',f'{O}/segs/s{i:02d}.mp4'],check=True)
        print(i,c,n,flush=True)
elif step=='final':
    with open(f'{O}/segs/list.txt','w') as fh:
        for i in range(len(SEG)): fh.write(f"file 's{i:02d}.mp4'\n")
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{O}/segs/list.txt','-c','copy',f'{O}/joined.mp4'],check=True)
    ins=['-i',f'{O}/joined.mp4']; fc=''; last='0:v'
    for k,(n,a,b,l) in enumerate(LAB):
        ins+=['-loop','1','-framerate','30','-i',f'{O}/labels/{n}.png']
        fc+=f"[{last}][{k+1}:v]overlay=0:0:enable='between(t,{a:.3f},{b-0.001:.3f})':shortest=1[v{k}];"; last=f'v{k}'
    T=SEG[-1][1]
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-f','lavfi','-i','anullsrc=r=48000:cl=stereo','-filter_complex',fc.rstrip(';'),
        '-map',f'[{last}]','-map',f'{len(LAB)+1}:a','-t',f'{T:.3f}','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','128k','-movflags','+faststart',
        f'{S}/out/cream_of_rice_4k.mp4'],check=True)
    print('final ok')
