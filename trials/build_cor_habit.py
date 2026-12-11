import sys,os,subprocess,importlib.util
S='/tmp/claude-0/s/471695945480/scratchpad'
spec=importlib.util.spec_from_file_location('vb',S+'/../scripts/var_build.py')
# reuse text renderers from var_build without running its build loop
src=open('/tmp/claude-0/s/471695945480/scripts/var_build.py').read().split('# ---------- variant definitions')[0]
ns={}; exec(src,ns); box_layer=ns['box_layer']; BOLD=ns['BOLD']
W,H=1080,1920; O=S+'/out'
CR=O+'/cream_of_rice_4k_vo.mp4'; HG=O+'/habit_grid_4k_v2.mp4'
def hook(lines,cy=0.86,size=48,dark=False): return (lines,cy,size,dark)
V={
 'cor01_control':(CR,1.0,[],False),
 'cor02_1.1x':(CR,1.1,[],False),
 'cor03_1.2x':(CR,1.2,[],False),
 'cor04_hook_dessert':(CR,1.0,[(hook(['300 cal dessert for breakfast? 🍯']),0,3.2)],False),
 'cor05_hook_only_recipe':(CR,1.0,[(hook(['the only cream of rice recipe you need 🍚']),0,3.2)],False),
 'cor06_hook_cereal_bar':(CR,1.0,[(hook(['tastes like a cereal bar…','only 300 cals 🤤']),0,3.2)],False),
 'cor07_progress_bar':(CR,1.0,[],True),
 'cor08_save_hook':(CR,1.0,[(hook(['save this for your next sweet craving 📌'],0.86,46,True),0,3.2)],False),
 'cor09_fast_hook_bar':(CR,1.1,[(hook(['300 cal dessert for breakfast? 🍯']),0,3.0)],True),
 'cor10_preworkout_hook':(CR,1.15,[(hook(['my go-to pre-workout breakfast ⚡','70g carbs, 300 cals']),0,3.0)],False),
 'hab01_control':(HG,1.0,[],False),
 'hab02_montserrat_p2':(O+'/habit_grid_trial_v2.mp4',1.0,[],False),
 'hab03_dmsans_p3':(O+'/habit_grid_trial_v3.mp4',1.0,[],False),
 'hab04_outfit_p132':(O+'/habit_grid_trial_v4.mp4',1.0,[],False),
 'hab05_nunito_p213':(O+'/habit_grid_trial_v5.mp4',1.0,[],False),
 'hab06_1.1x':(HG,1.1,[],False),
 'hab07_screenshot':(HG,1.0,[(hook(['screenshot this 📸'],0.93,46),0,99)],False),
 'hab08_which_skip':(HG,1.0,[(hook(['which one do you skip? 👇'],0.93,46,True),0,99)],False),
 'hab09_progress_bar':(HG,1.0,[],True),
 'hab10_save_2027':(HG,1.0,[(hook(['save this for 2027 📌'],0.93,46),0,99)],False),
}
def build(name):
    src,sp,hooks,bar=V[name]
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))/sp
    ins=['-i',src]; fc=f"[0:v]setpts=PTS/{sp},scale={W}:{H}:flags=lanczos,fps=30,format=yuva420p[b0];"; last='b0'; k=1
    for (lines,cy,size,dark),a,b in hooks:
        im,pos=box_layer(lines,cy,size,BOLD,*(('white',(20,20,20)) if dark else ('black','white')))
        p=f'{O}/variants2/{name}_h{k}.png'; full=__import__('PIL.Image',fromlist=['Image']).new('RGBA',(W,H),(0,0,0,0)); full.alpha_composite(im,pos); full.save(p)
        ins+=['-loop','1','-framerate','30','-i',p]
        fc+=f"[{last}][{k}:v]overlay=0:0:enable='between(t,{a},{min(b,dur)})':shortest=1[b{k}];"; last=f'b{k}'; k+=1
    if bar:
        fc+=f"color=c=white@0.95:s={W}x10:r=30[bar];[{last}][bar]overlay=x='-{W}+{W}*t/{dur:.3f}':y={H-10}:shortest=1[b{k}];"; last=f'b{k}'
    af=f"atempo={sp}" if sp!=1 else 'anull'
    subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',fc+f"[0:a]{af}[a]",'-map',f'[{last}]','-map','[a]','-t',f'{dur:.3f}',
        '-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',f'{O}/variants2/{name}.mp4'],check=True)
    print(name,f'{dur:.2f}s',flush=True)
os.makedirs(O+'/variants2',exist_ok=True)
for n in (sys.argv[1:] or list(V)): build(n)
