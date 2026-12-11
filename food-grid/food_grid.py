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
