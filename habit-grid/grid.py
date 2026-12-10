import sys, textwrap
from PIL import Image, ImageDraw, ImageFont, ImageFilter
tiles_dir, out_dir = sys.argv[1], sys.argv[2]
W, H, K = 2160, 3840, 2.0          # canvas at 4K; K scales the 1080-based layout
FH = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf", int(60*K))
FL = ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Medium.otf", int(36*K))
pages = [
 [["move your body","hit your protein","drink 3L water"],["meal prep","full rest day","long walk outside"],["progress photos","test a new PR","review your goals"]],
 [["10k steps","sleep 7+ hours","stretch 10 minutes"],["try a new workout","weigh in","cook something new"],["take measurements","fill out calendar","book a massage"]],
 [["morning sunlight","train with intent","no phone in bed"],["sauna or ice bath","check in with your coach","plan your training"],["reset your routine","try a new sport","celebrate a win"]],
]
headers = ["every day","once a week","once a month"]
# layout in 1080x1920 units: header centre y, image top y
rows = [(120,155),(800,840),(1170,1210)]
cols = [265,540,815]; S = 190
for p, page in enumerate(pages):
    img = Image.new("RGBA",(W,H),(0,0,0,0))
    shadow = Image.new("RGBA",(W,H),(0,0,0,0)); sd = ImageDraw.Draw(shadow)
    text = Image.new("RGBA",(W,H),(0,0,0,0)); td = ImageDraw.Draw(text)
    pics = []
    for r,(hy,iy) in enumerate(rows):
        for d in (sd,td):
            d.text((W/2, hy*K), headers[r], font=FH, anchor="mm", fill=(0,0,0,235) if d is sd else (255,255,255,255), stroke_width=int(3*K) if d is sd else int(1*K), stroke_fill=(0,0,0,235) if d is sd else (40,40,40,140))
        for c,cx in enumerate(cols):
            idx = p*9 + r*3 + c
            x0, y0, s = int((cx-S/2)*K), int(iy*K), int(S*K)
            pics.append((idx,x0,y0,s))
            sd.rectangle([x0+6,y0+10,x0+s+6,y0+s+10], fill=(0,0,0,110))
            lines = textwrap.wrap(page[r][c], width=13)
            ly = (iy+S+12)*K
            for i,l in enumerate(lines):
                for d in (sd,td):
                    d.text((cx*K, ly+i*38*K), l, font=FL, anchor="ma", fill=(0,0,0,235) if d is sd else (255,255,255,255), stroke_width=int(3*K) if d is sd else int(1*K), stroke_fill=(0,0,0,235) if d is sd else (40,40,40,140))
    shadow = shadow.filter(ImageFilter.GaussianBlur(9))
    img = Image.alpha_composite(img, shadow)
    for idx,x0,y0,s in pics:
        t = Image.open(f"{tiles_dir}/t{idx:02d}.png").convert("RGBA").resize((s,s), Image.LANCZOS)
        img.alpha_composite(t,(x0,y0))
    img = Image.alpha_composite(img, text)
    img.save(f"{out_dir}/page{p+1}.png")
print("ok")
