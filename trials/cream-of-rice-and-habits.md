# Trial reel versions: cream of rice and habit grid

1080×1920, 30 fps. The cream of rice voiceover runs the whole way through, so those versions don't cut shots
(that would cut words). They test speed, an opening hook line and a progress bar instead.

## Cream of rice (25.9 s base)
| # | File | What changes | Length |
|---|---|---|---|
| 1 | cor01_control | Finished edit as delivered | 25.9 s |
| 2 | cor02_1.1x | 10% faster | 23.6 s |
| 3 | cor03_1.2x | 20% faster | 21.6 s |
| 4 | cor04_hook_dessert | "300 cal dessert for breakfast? 🍯" for the first 3 s | 25.9 s |
| 5 | cor05_hook_only_recipe | "the only cream of rice recipe you need 🍚" | 25.9 s |
| 6 | cor06_hook_cereal_bar | "tastes like a cereal bar… only 300 cals 🤤" | 25.9 s |
| 7 | cor07_progress_bar | Thin white bar fills along the bottom | 25.9 s |
| 8 | cor08_save_hook | "save this for your next sweet craving 📌" (dark box) | 25.9 s |
| 9 | cor09_fast_hook_bar | 1.1× + dessert hook + progress bar (the "stack everything" version) | 23.6 s |
| 10 | cor10_preworkout_hook | 1.15× + "my go-to pre-workout breakfast ⚡ / 70g carbs, 300 cals" | 22.6 s |

## Habit grid (11.7 s base)
| # | File | What changes |
|---|---|---|
| 1 | hab01_control | Finished edit as delivered |
| 2 | hab02_montserrat_p2 | Montserrat font, opens on page 2 (10k steps…) |
| 3 | hab03_dmsans_p3 | DM Sans font, opens on page 3 (morning sunlight…) |
| 4 | hab04_outfit_p132 | Outfit font, pages 1 → 3 → 2 |
| 5 | hab05_nunito_p213 | Nunito font, pages 2 → 1 → 3 |
| 6 | hab06_1.1x | 10% faster (10.7 s) |
| 7 | hab07_screenshot | "screenshot this 📸" at the bottom the whole time |
| 8 | hab08_which_skip | "which one do you skip? 👇" (built for comments) |
| 9 | hab09_progress_bar | Progress bar along the bottom |
| 10 | hab10_save_2027 | "save this for 2027 📌" |

## Captions
Cream of rice: the full breakdown caption (macros, ingredients with code Myles15, method).

Habit grid:
```
Once a day, once a week, once a month 📅

The small stuff done consistently beats any 30-day challenge. Pick one from each row and start this week.

Save this so you've got it for the new year 📌

Which one do you skip the most? 👇
```

## Music (track A for both, made with Higgsfield / ElevenLabs Music, royalty-free, about 13 credits)
- Cream of rice: warm light lo-fi, 80 BPM, about 13 dB under the voiceover with extra dip while speaking, 0.6 s fade-out.
  Based on the reference reel, which measured as a steady quiet music bed only a few dB under the voice.
- Habits: bright house-pop, measured 120.1 BPM, sped up about 5% so a beat lands on both page changes
  (4.4 s and 8.2 s; recalculated for the 1.1× version). Ducks under the spoken line, about 3 dB under voice level after.
- Rebuild: `trials/music_mix.py` (mix(video, track, 'cor'|'hab', speed, out)).

## Trial reel schedule (@mylesbrown_fitness, UK time, share to followers manually)
| Day | Cream of rice 09:37 | Habits 10:52 | Cream of rice 15:37 | Habits 20:52 |
|---|---|---|---|---|
| Sat 12 Dec | cor01_control | hab01_control | cor02_1.1x | hab02_montserrat_p2 |
| Sun 13 Dec | cor03_1.2x | hab03_dmsans_p3 | cor04_hook_dessert | hab04_outfit_p132 |
| Mon 14 Dec | cor05_hook_only_recipe | hab05_nunito_p213 | cor06_hook_cereal_bar | hab06_1.1x |
| Tue 15 Dec | cor07_progress_bar | hab07_screenshot | cor08_save_hook | hab08_which_skip |
| Wed 16 Dec | cor09_fast_hook_bar | hab09_progress_bar | cor10_preworkout_hook | hab10_save_2027 |
