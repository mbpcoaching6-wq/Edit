import sys,subprocess,io
from PIL import Image,ImageDraw
out=sys.argv[1]; n=int(sys.argv[2]); files=sys.argv[3:]
W,H=135,240
rows=[]
for f in files:
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
    row=Image.new('RGB',(n*(W+2)+90,H),'black'); dr=ImageDraw.Draw(row)
    dr.text((4,4),f.split('/')[-1].replace('.MOV',''),fill='yellow'); dr.text((4,20),f'{d:.1f}s',fill='yellow')
    for i in range(n):
        t=d*(i+0.5)/n
        p=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',f,'-frames:v','1','-vf',f'scale={W}:{H}','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        im=Image.open(io.BytesIO(p)).convert('RGB'); row.paste(im,(90+i*(W+2),0))
        ImageDraw.Draw(row).text((92+i*(W+2),H-14),f'{t:.1f}',fill='yellow')
    rows.append(row)
sh=Image.new('RGB',(rows[0].width,len(rows)*(H+3)),'gray')
for i,r in enumerate(rows): sh.paste(r,(0,i*(H+3)))
sh.save(out,quality=85)
