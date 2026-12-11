# Habit-grid reel (recreation of instagram.com/reel/De3C__TR-cq)

## Reference (measured)
- 10.2 s, one static full-body shot, spoken line "Once a day, once a week, once a month" (0–2.8 s).
- 3×3 grid overlay: headers "every day" / "once a week" / "once a month", each with 3 photos + a 2–3 word label.
- The grid switches to 9 new habits twice (3.63 s, 7.17 s), each time just after he throws his hands up. 3 pages, 27 habits.
- No other cuts. Audio is mono.

## Your version
- Source: IMG_1902.mov (4K, 60 fps, 11.7 s, standing in a supplement shop).
- Hand-raise peaks detected at 0.77 s, 4.40 s, 8.20 s, so the pages switch at **4.40 s** and **8.20 s**.
- Layout moved up to fit your framing. Your head sits at 22–39% of frame height vs 33–48% in the reference:
  "every day" row above your head, "once a week" across your chest, "once a month" at your waist.
- Text: Inter Display (SemiBold headers, Medium labels), white with a dark glow and faint edge for readability over the bright windows.
- Pictures: 27 images made with Higgsfield (default model, 0.75 credits each, about 20 credits in total).
- Audio: your voice raised +13.9 dB to about −14 LUFS, limiter at −1.5 dBTP. No music (add it in Instagram).
- Export: 2160×3840, 30 fps, H.264 CRF 18.

## Habits
| Page | every day | once a week | once a month |
|---|---|---|---|
| 1 (0–4.4 s) | move your body · hit your protein · drink 3L water | meal prep · full rest day · long walk outside | progress photos · test a new PR · review your goals |
| 2 (4.4–8.2 s) | 10k steps · sleep 7+ hours · stretch 10 minutes | try a new workout · weigh in · cook something new | take measurements · fill out calendar · book a massage |
| 3 (8.2 s–end) | morning sunlight · train with intent · no phone in bed | sauna or ice bath · check in with your coach · plan your training | reset your routine · try a new sport · celebrate a win |

## Rebuild
`python3 grid.py <tiles_dir with t00.png…t26.png> <out_dir>` writes page1.png–page3.png (2160×3840 transparent overlays). Edit the `pages` list to change habits.

## Trial-reel versions
Five versions for Instagram trial reels. Each uses a different font and puts a different page first, so the opening frame (the hook) differs between them. Text is sized so every font matches the original's text width (widest label line 480–499 px out of the 550 px between columns).

| Version | Font (headers SemiBold, labels Medium) | Page order (first page = opening frame) |
|---|---|---|
| v1 | Poppins | 1 → 2 → 3 (starts on "move your body / meal prep / progress photos") |
| v2 | Montserrat | 2 → 3 → 1 (starts on "10k steps / try a new workout / take measurements") |
| v3 | DM Sans | 3 → 1 → 2 (starts on "morning sunlight / sauna or ice bath / reset your routine") |
| v4 | Outfit | 1 → 3 → 2 |
| v5 | Nunito | 2 → 1 → 3 |

Fonts are free Google Fonts (Open Font License), taken from the @fontsource npm packages.
Build: `python3 grid.py <tiles_dir> <out_dir> <header_font> <label_font> <order e.g. 2,3,1>`
