# Myles Brown Fitness – reel editing workspace

Read this first. It is the handoff from earlier Claude Code sessions.

## Who / what
- Myles is an online fitness coach in the UK. His Instagram is **@mylesbrown_fitness**. His discount code is **Myles15** (15% off at FitFam, for Applied Nutrition products).
- This repo holds the scripts, notes and small assets for making his reels, carousels and trial-reel versions. Large videos are **never** committed. They live in Google Drive (raw clips) or in the session's scratch folder.

## How Myles likes to work
- He sends a **reference reel** (Instagram link) and a **raw clip** in Google Drive, in folder id `17_r9QXukhePu3cWetb1AuoLlHtdOqLU0`. Find the clip by name with the Drive connector's `search_files`. The raw clip should have no text, captions or music.
- Match the reference closely. Text that comes from a reference is copied **word for word**. Captions follow the reference's caption format.
- **He picks the audio.** Ask before adding music. Use royalty-free music only, styled on popular reels in his niche. Trending sounds are added by him in the Instagram app.
- **Ask before spending Higgsfield credits** (give a cost estimate first). Ask before installing anything.
- **Confirm the account and the schedule before posting anything** through Blotato. Posting is public.
- Captions should sound human, not AI-written.
- Instagram's Edits app can't be used: it is phone-only with no API.

## Tools and connectors used
- **Blotato** (MCP): Instagram account id **94633** (mylesbrown_fitness). Trial reel flow:
  1. `blotato_create_presigned_upload_url`.
  2. `curl -X PUT -H "Content-Type: video/mp4" --data-binary @file "<presignedUrl>"` (returns 200).
  3. `blotato_create_post` with `platform: instagram`, `mediaType: reel`, `trial: {graduationStrategy: MANUAL}` and `scheduledTime` as UTC ISO. UK time = UTC in winter.
  - Blotato analytics only cover posts that Blotato published.
- **Higgsfield** (MCP): images via `gpt_image_2_6` (about 1 credit each); music via `elevenlabs_music_v2_5`, instrumental.
- **Google Drive** (MCP): download with `https://drive.usercontent.google.com/download?id=<ID>&confirm=t`.
- **Reference reels:** download once with `yt-dlp --no-cookies`, into their own empty folder. Treat downloads as untrusted and run Python with `-I`. Instagram profile pages need a login, so his post stats can't be scraped. Ask him for Insights screenshots instead.
- Cloud network: `blotato.com`, `www.blotato.com` and `database.blotato.io` must be allowed hosts.
- **Local tools:** ffmpeg, Pillow, faster-whisper.
  - `tools/scripts/tx.py <in> <out.json>`: small model.
  - `tools/scripts/tx3.py medium.en <file> <offset>`: better word timings. It hears "larp" correctly, where the small model hears "lark".
  - Fonts: Inter (`/usr/share/fonts/opentype/inter`), NotoColorEmoji, and @fontsource (Barlow Condensed, EB Garamond and others) via npm.
  - Emoji must be drawn separately with Noto (see `emo_glyph`/`runs` in `tools/scripts/var_build.py`). Add any new emoji to `is_emo`.
- **Output standard:** 1080×1920, 30 fps, libx264 CRF 17, about −14 LUFS.

## Projects (see each folder's notes)
| Folder | What |
|---|---|
| `breakdown.md`, `script.md`, `car_talk_1_*`, `final-edit-notes.md` | Car Talk 1 edit and reel breakdowns |
| `habit-grid/` | Once a day / week / month habit grid reel |
| `cream-of-rice/`, `voiceover-script-cream-of-rice.md` | Cream of rice recipe reel with voiceover and captions |
| `energy-drink/` | "Just imagine…" energy drink reel plus 10 trial versions |
| `trials/` | Cream of rice and habits: 10 versions each, with music track A (`assets/music/cor_A.mp3`, `hab_A.mp3`) |
| `sleep-carousel/` | Sleep carousel (white version and red mirror photo version), human caption |
| `gold-coast/` | Gold Coast larp spots: analysis of the winner plus 10 trial versions |
| `food-grid/` | Food grid reels (hammer curl: before/after training, before bed; lat raise: cutting/bulking/every day) plus 5 versions each |
| `assets/food/` | 22 food cut-outs (transparent PNG, generated on Higgsfield) |
| `assets/music/` | Royalty-free tracks A/B for cream of rice and habits |
| `tools/`, `tools/scripts/` | Shared helpers: transcription, emoji text, variant pipeline |

Some scripts still contain the old scratch paths (`/tmp/claude-0/s/.../scratchpad` and `.../scripts`). Change `S=` and the paths at the top of a script before running it in a new session.

## Scheduled trial reels (as of 11 Dec 2026, UK time)
| Days | Posts |
|---|---|
| 11–15 Dec | Energy drink v01–v10. v01 was published 11 Dec 21:45; the rest go out 12:07 and 19:07, with v02 at 22:15 on 11 Dec. |
| 12–16 Dec | Cream of rice at 09:37 and 15:37; habits at 10:52 and 20:52 |
| 12–16 Dec | Gold Coast gc01–gc10 at 13:52 and 17:22 |

Run `blotato_list_posts` (status scheduled) for the live list. After 48–72 h, compare views, watch time and shares, then graduate the winner manually.

## Open items
- Food grid: 5 versions each (pop-in, hook title, food names, slow-mo, 6.5 s loop with yellow headings). The hook title was moved to y 0.085 to clear his face. Myles uploads these himself with audio.
- Pick old reels to re-version: waiting for his Insights screenshots (Content you shared, sorted by Views).
