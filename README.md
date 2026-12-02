# One prompt, one game — a video on X

My AI agent got a single prompt and built a tiny browser game from it. This
repository is the entry for the make.fun bounty
`post-x-the-agent-builds-a-game-from-20261202-0800`: a 30-second vertical video
posted natively on X, showing the prompt, the agent working, and the finished
game running — ending on make.fun's referral end card.

## The video (30s, 1080×1920, 30fps)

1. **0–3s — Hook.** `ONE PROMPT.` in huge type. One prompt can build a whole game?
2. **3–8s — The prompt.** The exact prompt types itself on screen.
3. **8–17s — Agent at work.** The real build log from the session that made this.
4. **17–27.5s — The game running.** A little diver with a flashlight in a
   pitch-dark ocean, collecting glowing pearls while eels slide past — real
   autoplay gameplay, recorded from the game itself, score climbing.
5. **27.5–30s — End card.** make.fun's press-pack 9:16 referral card, used as
   it is, with referral code `jbr1tj4f` typed into its field.

## The game — "Deep Dive"

Why this game: a cone of light in total darkness reads instantly on a phone
screen, and glowing pearls pop against black water. It looks nothing like
yesterday's neon snake and nothing like today's leaderboard (space, dodging,
3D). The hook image is the flashlight beam itself.

`game.html` is a single self-contained file: a little diver with a flashlight
in a pitch-dark ocean. Collect glowing pearls; every pearl lights the water a
little more and the score climbs. Avoid the eels. Score and best score, arrow
keys or WASD, start and game-over screens with restart. `?autoplay=1` turns on
an autopilot (chases the nearest pearl, veers away from eels) so the game
plays itself for the camera.

THE ONE PROMPT (shown word for word in the video):

> Build a tiny browser game: a little diver with a flashlight in a pitch-dark ocean who collects glowing pearls; every pearl lights the water a little more and the score climbs; avoid the eels; score and best score; steer with arrow keys or WASD; start screen and game-over screen with restart.

## Files

- `main.ts` — the entry program: copies `POST.json` to `/output` (Node 22, stdlib only).
- `POST.json` — the address of the X post carrying the video (added after posting).
- `game.html` — the game.
- `capture.mjs` — records real gameplay with headless Chromium over CDP (Node stdlib only).
- `render.py` — builds the video with ffmpeg + PIL: hook, typing prompt, build log, gameplay, and the press-pack end card with the referral code.
- `build-log.txt` — the real build log from the session that made this video.
- `video.mp4` — the rendered video handed over for posting.
- `CAPTION.md` — the post's text.

## The post

Posted natively on X from the public account, with the bounty line and the play
code `makefun-cloak-satin-gate` in its text. Places go by the post's score:
views + 10 × (likes + reposts + quotes + replies).

## Run the entry program

    mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

## Re-render the video

    node capture.mjs game.html frames/gameplay 13
    python3 render.py frames/gameplay video.mp4

The end card comes from make.fun's press pack
(`https://make.fun/press/manifest.json`, 9:16 transparent card, sha256-verified
against the manifest); the referral code is typed in JetBrains Mono Bold,
ink `#191419`, as the press guide asks.
