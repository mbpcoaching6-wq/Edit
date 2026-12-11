import sys; sys.argv=['x']; exec(open('/tmp/claude-0/s/471695945480/scripts/food_grid.py').read().replace("if __name__=='__main__':","if False:"))
for name,lab in (('hammer','hammer_curl'),('lat','lat_raise')):
    for v in ('v1_pop_in','v2_hook_title','v3_food_names','v4_slow_mo','v5_short_loop_yellow'):
        version(name,v,f'/tmp/claude-0/s/471695945480/scratchpad/out/food5/{lab}_{v}.mp4'); print(lab,v,flush=True)
