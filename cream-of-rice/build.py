import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/471695945480/scratchpad'; D=S+'/cor_dl'; O=S+'/cor'
F=S+'/npm2/'
HEAD=F+'pkg_fontsource-poppins/files/poppins-latin-800-normal.woff'
SUB=F+'pkg_fontsource-poppins/files/poppins-latin-500-normal.woff'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W,H=2160,3840; FPS=30
SEG=[(0.000,1.267,'1942',0.90,0),
(1.267,2.367,'1945',1.40,0),
(2.367,3.767,'1945',3.20,1),
(3.767,5.934,'1947',10.90,0),
(5.934,7.234,'1912',2.57,0),
(7.234,7.734,'1916',2.00,0),
(7.734,8.267,'1916',4.60,0),
(8.267,8.700,'1917',2.00,0),
(8.700,9.300,'1917',3.20,0),
(9.300,9.767,'1918',4.50,0),
(9.767,10.400,'1919',9.40,0),
(10.400,11.000,'1920',5.20,0),
(11.000,11.600,'1921',1.40,0),
(11.600,12.200,'1925',2.40,0),
(12.200,12.533,'1927',0.87,0),
(12.533,13.300,'1928',4.90,0),
(13.300,14.267,'1930',0.00,0),
(14.267,15.067,'1933',0.40,0),
(15.067,16.067,'1930',2.50,0),
(16.067,17.267,'1935',1.20,0),
(17.267,17.900,'1936',2.00,0),
(17.900,18.700,'1936',7.60,0),
(18.700,19.367,'1937',2.90,0),
(19.367,20.067,'1937',6.00,0),
(20.067,20.834,'1946',0.00,0),
(20.834,21.934,'1945',12.50,0),
(21.934,23.334,'1945',15.30,1),
(23.334,25.434,'1945',7.50,0),
(25.434,25.934,'1942',2.20,0)]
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
('title',0.0,5.933,[('HONEY CRUNCH','head',63,271,ORANGE),('CREAM OF RICE','head',65,364,WH),('300 Cals | 70g Carbs','sub',37,462,WH)]),
('code',6.367,7.233,[('Code: Myles15','sub',47,296,WH),('15% off at FitFam','sub',47,362,WH)]),
('rice',7.233,8.267,[('60 GRAMS','head',51,240,WH),('Applied Nutrition Cream of Rice','sub',38,318,WH)]),
('water',8.267,9.300,[('225 ML','head',51,240,WH),('Water','sub',44,318,WH)]),
('salt',9.300,10.400,[('Good amount of','sub',36,297,WH),('SALT & CINNAMON','head',46,369,WH)]),
('mins',11.600,12.533,[('2:00 MINS','head',51,445,WH)]),
('micro',13.967,16.567,[('MICROWAVE','head',60,288,WH),('IN 45 SEC INCREMENTS','head',32,359,WH)]),
('pops',17.267,18.700,[('15 GRAMS','head',51,240,WH),('Rice Pops','sub',44,318,WH)]),
('honey',18.700,20.067,[('10 GRAMS','head',51,240,WH),('Honey','sub',44,318,WH)]),
('cals',20.067,23.333,[('300 CALS','head',56,307,WH),('5g P | 70g C | 1g F','sub',40,389,WH)]),
('save',23.400,25.933,[('SAVE THIS','head',47,300,WH),('✅','emoji',58,372,None)]),
('comment',24.100,25.933,[('COMMENT OTHER IDEAS','head',38,1205,WH),('⬇️⬇️','emoji',50,1268,None)]),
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
