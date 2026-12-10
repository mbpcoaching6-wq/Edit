import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
S='/tmp/claude-0/s/471695945480/scratchpad'; D=S+'/cor_dl'; O=S+'/cor'
F=S+'/npm2/'
HEAD=F+'pkg_fontsource-poppins/files/poppins-latin-800-normal.woff'
SUB=F+'pkg_fontsource-poppins/files/poppins-latin-500-normal.woff'
EMO='/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
W,H=2160,3840; FPS=30
SEG=[(0, 0.067, '1942', [(1.5, 1, 0.067)], None),
(0.067, 1.267, '1942', [(0.0, 3, 0.3), (0.9, 1, 0.9)], None),
(1.267, 2.367, '1945', [(1.4, 1, 1.1)], (1.0, 1.085, 0)),
(2.367, 3.767, '1945', [(3.2, 1, 1.4)], (1.15, 1.18, 0)),
(3.767, 5.934, '1947', [(10.9, 1, 2.167)], None),
(5.934, 7.234, '1912', [(2.57, 1, 1.3)], (1.0, 1.06, 0.33)),
(7.234, 7.734, '1916', [(2.0, 1, 0.5)], None),
(7.734, 8.267, '1916', [(4.6, 1, 0.533)], None),
(8.267, 8.7, '1917', [(2.0, 1, 0.433)], None),
(8.7, 9.3, '1917', [(3.2, 1, 0.6)], None),
(9.3, 9.767, '1918', [(4.5, 1, 0.467)], None),
(9.767, 10.4, '1919', [(9.4, 1, 0.633)], None),
(10.4, 11.0, '1920', [(5.2, 1, 0.6)], None),
(11.0, 11.6, '1921', [(1.4, 1, 0.6)], None),
(11.6, 12.2, '1925', [(2.4, 1, 0.6)], None),
(12.2, 12.533, '1927', [(0.87, 1, 0.333)], None),
(12.533, 13.3, '1928', [(4.9, 1, 0.767)], None),
(13.3, 14.267, '1930', [(0.0, 1, 0.967)], None),
(14.267, 15.067, '1933', [(0.4, 1, 0.8)], None),
(15.067, 16.067, '1930', [(2.5, 1, 1.0)], None),
(16.067, 17.267, '1935', [(1.2, 1, 1.2)], None),
(17.267, 17.9, '1936', [(2.0, 1, 0.633)], None),
(17.9, 18.7, '1936', [(7.6, 1, 0.8)], None),
(18.7, 19.367, '1937', [(2.9, 1, 0.667)], None),
(19.367, 20.067, '1937', [(6.0, 1, 0.7)], None),
(20.067, 20.834, '1946', [(0.0, 1, 0.767)], None),
(20.834, 21.934, '1945', [(1.4, 1, 1.1)], (1.0, 1.085, 0)),
(21.934, 23.334, '1945', [(3.2, 1, 1.4)], (1.15, 1.18, 0)),
(23.334, 25.434, '1945', [(7.5, 1, 2.1)], None),
(25.434, 25.934, '1946', [(1.0, 1, 0.5)], None)]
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
    import numpy as np
    only=[int(x) for x in sys.argv[2:]] or None
    for i,(a,b,c,pcs,z) in enumerate(SEG):
        if only and i not in only: continue
        n=round(b*FPS)-round(a*FPS)
        outp=f'{O}/segs/s{i:02d}.mp4'
        if z is None and len(pcs)==1:
            src=pcs[0][0]
            subprocess.run(['ffmpeg','-v','error','-y','-ss',f'{src:.3f}','-i',f'{D}/IMG_{c}.MOV','-an','-vf',f'scale={W}:{H}:flags=lanczos,setsar=1,fps=30,format=yuv420p','-frames:v',str(n),
                '-c:v','libx264','-preset','veryfast','-crf','12','-r','30',outp],check=True); print(i,c,n,flush=True); continue
        # gather frames as raw via ffmpeg per piece
        parts=[]
        for src,sp,od in pcs:
            k=round(od*FPS) if len(pcs)>1 else n
            vf=f'setpts=PTS/{sp},fps=30,scale={W}:{H}:flags=lanczos,format=rgb24'
            raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{src:.3f}','-i',f'{D}/IMG_{c}.MOV','-an','-vf',vf,'-frames:v',str(k),'-f','rawvideo','-'],capture_output=True,check=True).stdout
            parts.append(np.frombuffer(raw,np.uint8).reshape(-1,H,W,3))
        fr=np.concatenate(parts)[:n]
        if len(fr)<n: fr=np.concatenate([fr]+[fr[-1:]]*(n-len(fr)))
        enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p',outp],stdin=subprocess.PIPE)
        for j in range(n):
            f=fr[j]
            if z:
                z0,z1,r=z; u=j/max(1,n-1)
                zz=z0 if u<r else z0+(z1-z0)*(u-r)/(1-r)
                im=Image.fromarray(f); ia=1/zz
                f=np.asarray(im.transform((W,H),Image.AFFINE,(ia,0,W/2-ia*W/2,0,ia,H/2-ia*H/2),resample=Image.BICUBIC))
            enc.stdin.write(f.tobytes())
        enc.stdin.close(); enc.wait()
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
