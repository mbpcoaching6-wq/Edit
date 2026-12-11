import sys, json, re
src, out, t0, t1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
MAXW = int(sys.argv[5]) if len(sys.argv) > 5 else 3
FS = int(sys.argv[6]) if len(sys.argv) > 6 else 112
j = json.load(open(src))
w = [dict(t=x['w'].strip(), s=x['s'], e=x['e']) for s in j['segments'] for x in s['words']]
# corrections (Whisper mishearings / script wording)
def merge(i, n, text):
    w[i:i+n] = [dict(t=text, s=w[i]['s'], e=w[i+n-1]['e'])]
i = 0
while i < len(w):
    a = w[i]['t'].lower().strip('.,?'); b = w[i+1]['t'].lower().strip('.,?') if i+1 < len(w) else ''
    if a == '10': w[i]['t'] = 'ten'
    if a == 'and' and b == 'sit': merge(i, 2, 'instead.'); 
    elif a == 'read' and b == 'learning': merge(i, 2, 'relearning')
    elif a == 'that' and b == 'will': merge(i, 2, "they'd")
    i += 1
# group 1-3 words, break after punctuation or before a pause
caps = []; cur = []
for k, x in enumerate(w):
    cur.append(x)
    end_punct = bool(re.search(r'[.,?!]$', x['t']))
    gap = (w[k+1]['s'] - x['e']) if k+1 < len(w) else 9
    chars = len(' '.join(c['t'] for c in cur))
    nxt = len(w[k+1]['t']) if k+1 < len(w) else 0
    if end_punct or gap > 0.3 or len(cur) >= MAXW or chars + 1 + nxt > 22:
        caps.append(cur); cur = []
if cur: caps.append(cur)
def clean(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9'? ]", '', s)
    return s.strip()
def ts(t):
    t = max(0, t); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
lines = []
for n, c in enumerate(caps):
    st = c[0]['s'] - t0
    en = (caps[n+1][0]['s'] - t0) if n+1 < len(caps) else (t1 - t0)
    lines.append(f"Dialogue: 0,{ts(st)},{ts(en)},Cap,,0,0,0,,{clean(' '.join(x['t'] for x in c))}")
hdr = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 2160
PlayResY: 3840
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,{FS},&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,-1,0,1,0,3,2,100,100,900,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
open(out, 'w').write(hdr + '\n'.join(lines) + '\n')
print(len(caps), "captions; words per caption avg", round(sum(len(c) for c in caps)/len(caps), 2))
for l in lines: print(l.split(',,')[-1], '|', l.split(',')[1])
