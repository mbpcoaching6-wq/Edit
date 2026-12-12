"""Low calorie finds (Reduced to Clear) reel builder.
usage: python3 -I lcf_build.py <name> [hook=C006] [outro=C010] [title=1|0] [hooktext=...]
"""
import sys, os, re, subprocess, json
from PIL import Image, ImageDraw, ImageFont
S = '/tmp/claude-0/s/471695945480/scratchpad'; D = S + '/lcf_dl'; WK = S + '/lcf/work'; OUT = S + '/out/lcf'
os.makedirs(WK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 30
args = dict(a.split('=', 1) for a in sys.argv[2:]); name = sys.argv[1]
HOOK = args.get('hook', 'C006'); OUTRO = args.get('outro', 'C010'); SP = float(args.get('sp', '1.08'))
TITLE = args.get('title', '1') == '1'
HOOKTXT = args.get('hooktext', 'Low calorie finds at|Reduced to Clear 🥗').split('|')
SUB = args.get('sub', '(coach approved)')

def words(path):
    out = []
    for m in re.finditer(r'(\S+)\[([\d.]+)-([\d.]+)\]', open(path).read()):
        out.append([m.group(1), float(m.group(2)), float(m.group(3))])
    return out
# face clip transcripts (tx3 medium.en) – fixed wording
FACE = {
 'C004': ("Here's how I'm getting lean for summer on a budget.", 2.48),
 'C005': ("If you're locking in for summer, here are some low calorie finds from Reduced to Clear.", 4.00),
 'C006': ("If you're locking in for summer, these are the best low calorie finds from Reduced to Clear.", 4.26),
 'C007': ("Send this to someone who needs the lock-in.", 2.78),
 'C008': ("Follow for some more low calorie finds.", 3.34),
 'C009': ("Follow for part two.", 1.84),
 'C010': ("You're welcome, follow for more low calorie finds.", 2.94),
 'C011': ("Send this to someone who needs to lock in on their diet.", 2.44),
}
FACE_START = {'C007': 0.62, 'C008': 0.80}
VO = words(S + '/lcf/vo_tx3.txt')
# voiceover segments (vo time) with b-roll plan: list of (clip, src_in, share)  share=None -> rest
SEGS = [
 (1.50, 8.10, 6.48, [('IMG_2017', 0.3, (2.98 - 1.50)), ('IMG_1998', 0.8, None)]),
 (9.24, 16.70, 14.16, [('IMG_2012', 0.0, None)]),
 (18.34, 24.85, 22.36, [('IMG_2013', 0.4, None)]),
 (26.66, 34.45, 32.04, [('IMG_2015', 0.2, (28.62 - 26.66)), ('IMG_2006', 0.2, None)]),
 (36.50, 43.95, 41.84, [('IMG_2015', 1.8, (37.48 - 36.50) + 0.6), ('IMG_2001', 0.0, None)]),
]
KCAL = ['4,000', '1,980', '2,600', '1,350', '7,250']

def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
def src(c): return f'{D}/{c}.mov' if c.startswith('C') else f'{D}/{c}.MOV'
def piece(c, a, out_d, idx):
    sd = dur(src(c)); avail = sd - a; take = min(avail, out_d)
    f = out_d / take  # >1 slows down
    p = f'{WK}/{name}_{idx:02d}.mp4'
    vf = f"setpts={f:.5f}*(PTS-STARTPTS),scale={W}:{H}:flags=lanczos,fps={FPS},format=yuv420p"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{a:.3f}', '-t', f'{take:.3f}', '-i', src(c), '-vf', vf, '-t', f'{out_d:.3f}',
                    '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'fast', p], check=True)
    return p

# ---------- timeline ----------
pieces = []; caps = []; pops = []; t = 0.0; idx = 0
hs = FACE_START.get(HOOK, 0.0); htext, hend = FACE[HOOK]; hd = hend - hs + 0.18
pieces.append(piece(HOOK, hs, hd, idx)); idx += 1
aud = [('face', HOOK, hs, hd)]
caps.append(('face', htext, t, t + hd)); t_hook_end = t + hd; t += hd
for k, (a, b, num_t, plan) in enumerate(SEGS):
    od = (b - a) / SP; seg_t0 = t; used = 0.0
    for j, (c, si, share) in enumerate(plan):
        d = (share / SP) if share else od - used
        pieces.append(piece(c, si, d, idx)); idx += 1; used += d
    aud.append(('vo', None, a, b - a))
    for w, s, e in VO:
        if a <= s < num_t - 0.05: caps.append(('w', w, seg_t0 + (s - a) / SP, seg_t0 + (e - a) / SP))
    pops.append((KCAL[k], seg_t0 + (num_t - a) / SP, seg_t0 + od))
    t += od
os_ = FACE_START.get(OUTRO, 0.0); otext, oend = FACE[OUTRO]; od = oend - os_ + 0.45
pieces.append(piece(OUTRO, os_, od, idx)); idx += 1
aud.append(('face', OUTRO, os_, od)); caps.append(('face', otext, t, t + od)); t_out0 = t; t += od
TOTAL = t

# ---------- audio ----------
def lufs(p, ss, d):
    o = subprocess.run(['ffmpeg', '-nostats', '-ss', str(ss), '-t', str(d), '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', o)[-1])
parts = []
for i, (kind, c, a, d) in enumerate(aud):
    p = src(c) if kind == 'face' else f'{D}/vo.m4a'
    g = -16 - lufs(p, a, d)
    af = f"atrim={a:.3f}:{a + d:.3f},asetpts=PTS-STARTPTS,aformat=sample_rates=48000:channel_layouts=stereo,volume={g:.2f}dB"
    if kind == 'vo': af += f',atempo={SP}'
    af += ',afade=t=in:d=0.02,areverse,afade=t=in:d=0.04,areverse'
    wav = f'{WK}/{name}_a{i}.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', p, '-af', af, wav], check=True); parts.append(wav)
lst = f'{WK}/{name}_alist.txt'; open(lst, 'w').write(''.join(f"file '{x}'\n" for x in parts))
amix = f'{WK}/{name}_a.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-af', 'volume=2dB,alimiter=limit=0.89', amix], check=True)

# ---------- captions (ASS) ----------
def fmt(w):
    m = re.fullmatch(r'(\d{4})([.,?]?)', w)
    return (f"{int(m.group(1)):,}" + m.group(2)) if m else w
def ts(x):
    x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
items = []
for kind, w, s, e in caps:
    if kind == 'face':  # real word timings from tx3, wording fixed
        clip = HOOK if s < 1 else OUTRO; off = FACE_START.get(clip, 0.0)
        tw = words(f'{S}/lcf/face_{clip}.txt'); fixed = w.split()
        for i, (x, a0, e0) in enumerate(tw):
            x = fixed[i] if len(fixed) == len(tw) else x.replace('looking', 'locking')
            items.append([x, s + a0 - off, s + e0 - off])
    else: items.append([fmt(w), s, e])
for it in items:
    it[0] = it[0].replace('Jar', 'jar').replace('sized', 'size')
groups = []; cur = []
for i, (w, s, e) in enumerate(items):
    cur.append((w, s, e)); gap = items[i + 1][1] - e if i + 1 < len(items) else 9
    chars = len(' '.join(x[0] for x in cur)); nxt = len(items[i + 1][0]) if i + 1 < len(items) else 0
    if re.search(r'[.,?!]$', w) or gap > 0.3 or len(cur) >= 3 or chars + 1 + nxt > 20:
        groups.append(cur); cur = []
if cur: groups.append(cur)
def clean(s): return re.sub(r"[^A-Za-z0-9',? -]", '', s).replace(',', '§').strip()
ev = []
for n, g in enumerate(groups):
    st = g[0][1]; en = groups[n + 1][0][1] if n + 1 < len(groups) and groups[n + 1][0][1] - g[-1][2] < 0.6 else g[-1][2] + 0.2
    txt = ' '.join(x[0] for x in g).upper()
    txt = re.sub(r"[.?!]", '', txt).rstrip(',')
    txt = re.sub(r'(\d,\d{3})', r'{\\c&H00D4FF&}\1{\\c&HFFFFFF&}', txt)
    txt = re.sub(r'\bCALORIES\b', r'{\\c&H00D4FF&}CALORIES{\\c&HFFFFFF&}', txt)
    ev.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{{\\fscx92\\fscy92\\t(0,90,\\fscx100\\fscy100)}}{txt.replace(',', ',')}")
for k, s, e in pops:
    ev.append(f"Dialogue: 1,{ts(s)},{ts(e)},Pop,,0,0,0,,{{\\fscx40\\fscy40\\t(0,130,\\fscx118\\fscy118)\\t(130,240,\\fscx100\\fscy100)}}{k}\\N{{\\fs96}}CALORIES")
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter ExtraBold,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,6,2,2,60,60,520,1
Style: Pop,Inter Black,190,&H0000D4FF,&H0000D4FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,10,5,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n'
assp = f'{WK}/{name}.ass'; open(assp, 'w').write(ass)

# ---------- hook title PNG ----------
EMO = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
def emo(c, size):
    e = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((80, 80), c, font=ImageFont.truetype(EMO, 109), embedded_color=True, anchor='mm')
    e = e.crop(e.getbbox()); return e.resize((size, size), Image.LANCZOS)
tp = f'{WK}/{name}_title.png'
im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 70)
fs = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf', 46)
y = 0.085 * H
for line in HOOKTXT:
    e = None
    if line and ord(line[-1]) > 0x2000: e = line[-1]; line = line[:-1].rstrip()
    tw = d.textlength(line, font=f) + (82 if e else 0); x = W / 2 - tw / 2
    d.text((x, y), line, font=f, anchor='lm', fill='white', stroke_width=6, stroke_fill='black')
    if e: im.alpha_composite(emo(e, 68), (int(x + tw - 68), int(y - 36)))
    y += 86
if SUB: d.text((W / 2, y + 4), SUB, font=fs, anchor='mm', fill='white', stroke_width=5, stroke_fill='black')
im.save(tp)

# ---------- assemble ----------
vl = f'{WK}/{name}_vlist.txt'; open(vl, 'w').write(''.join(f"file '{p}'\n" for p in pieces))
vcat = f'{WK}/{name}_v.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', vl, '-c', 'copy', vcat], check=True)
en = f":enable='lte(t,{t_hook_end:.2f})'" if not TITLE else f":enable='lte(t,{t_hook_end:.2f})'"
fc = f"[0:v][1:v]overlay=0:0{en}[v1];[v1]ass={assp}:fontsdir=/usr/share/fonts/opentype/inter,format=yuv420p[v]"
out = f'{OUT}/{name}.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vcat, '-i', tp, '-i', amix, '-filter_complex', fc, '-map', '[v]', '-map', '2:a',
                '-c:v', 'libx264', '-crf', '17', '-preset', 'slow', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
print(name, f'{TOTAL:.2f}s', flush=True)
