import glob,os
from PIL import Image,ImageDraw,ImageFilter,ImageChops
S='/tmp/claude-0/s/471695945480/scratchpad'; os.makedirs(S+'/food_cut',exist_ok=True)
for f in sorted(glob.glob(S+'/food_img/*.png')):
    im=Image.open(f).convert('RGB'); w,h=im.size
    r,g,b=im.split()
    mn=ImageChops.darker(ImageChops.darker(r,g),b); mx=ImageChops.lighter(ImageChops.lighter(r,g),b)
    sat=ImageChops.subtract(mx,mn)
    white=Image.eval(mn,lambda v:255 if v>=238 else 0); low=Image.eval(sat,lambda v:255 if v<14 else 0)
    m=ImageChops.multiply(white,low)  # 255 = near white
    for x in range(0,w,16):
        for y in (0,h-1):
            if m.getpixel((x,y))==255: ImageDraw.floodfill(m,(x,y),128)
    for y in range(0,h,16):
        for x in (0,w-1):
            if m.getpixel((x,y))==255: ImageDraw.floodfill(m,(x,y),128)
    a=Image.eval(m,lambda v:0 if v==128 else 255).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    o=im.convert('RGBA'); o.putalpha(a); o=o.crop(a.getbbox()); o.save(S+'/food_cut/'+os.path.basename(f))
