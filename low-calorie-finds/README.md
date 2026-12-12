# Low calorie finds at Reduced to Clear (joke reel)

Deadpan "coach approved low calorie finds", where every item is thousands of calories.

**Footage** (Drive folder "Low calorie finds 1", id `1uSFNRYwr3QGRa4nz6VZOxQubBZAy7giT`):
- Face takes in the car:
  - hooks: C004 "Here's how I'm getting lean for summer on a budget", C005 "…here are some low calorie finds…", C006 "…these are the best low calorie finds from Reduced to Clear";
  - endings: C007/C011 "Send this to someone who needs to lock in…", C008 "Follow for some more low calorie finds", C009 "Follow for part two", C010 "You're welcome, follow for more low calorie finds".
- Food clips:
  - IMG_2017 shopfront and selfie;
  - IMG_2015 aisle walk;
  - IMG_1998 Dubai spread (4,000);
  - IMG_2012 Heinz spaghetti (1,980);
  - IMG_2013 bite-size cookies (2,600);
  - IMG_2006 cream cheese spread (1,350);
  - IMG_2001 bubblegum shake syrup (7,250).
- Voiceover `9 Hinton Pl.m4a`: the five food lines (word timings are in `voiceover_words.txt`).

**Edit:**
- Face hook with the title "Low calorie finds at Reduced to Clear 🥗 (coach approved)".
- Voiceover at 1.08× over the food clips.
- Big yellow calorie number pops on the spoken number.
- White word captions, with numbers and "calories" in yellow.
- Face ending.
- Every part is levelled to −16 LUFS, then the whole thing is limited, ending up about −13 LUFS.

`python3 -I build.py <name> hook=C006 outro=C010` (paths at the top point to the session scratch folder).

| Version | Hook | Ending |
|---|---|---|
| lcf_main | C006 | C010 |
| lcf_v2_hook_budget | C004 | C010 |
| lcf_v3_hook_here_are | C005 | C010 |
| lcf_v4_end_send_diet | C006 | C011 |
| lcf_v5_end_part_two | C006 | C009 |
