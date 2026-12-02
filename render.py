# Build the 30s vertical video from the pieces this session produced:
#   - hook frames (PIL): "ONE PROMPT." on dark water
#   - prompt frames (PIL): the one prompt typing itself out
#   - terminal frames (PIL): the real build log scrolling
#   - gameplay frames: real autoplay captures from capture.mjs
# Then concat, lay the press-pack 9:16 card over the last 2.5s (held last
# frame), and type the referral code into its field, per make.fun's guide.
#
#   python3 render.py <frames-dir> <out.mp4>
import os
import subprocess
import sys
import textwrap

from PIL import Image, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.abspath(__file__))
FRAMES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'frames', 'gameplay')
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, 'video.mp4')
WORK = os.path.join(REPO, 'frames', 'render')
os.makedirs(WORK, exist_ok=True)

W, H, FPS = 1080, 1920, 30
CARD = '/home/hatch/workspace/makefun/postx-work/makefun-card-9x16-transparent.webm'
FONT_JB = '/home/hatch/workspace/makefun/postx-work/JetBrainsMono-Bold.ttf'
FONT_SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONT_SANS_REG = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONT_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
CODE = 'jbr1tj4f'

PROMPT = ("Build a tiny browser game: a little diver with a flashlight in a "
          "pitch-dark ocean who collects glowing pearls; every pearl lights "
          "the water a little more and the score climbs; avoid the eels; "
          "score and best score; steer with arrow keys or WASD; start screen "
          "and game-over screen with restart.")

DEEP_TOP = (2, 16, 31)
DEEP_BOT = (0, 4, 12)


def _make_bg():
    grad = Image.new('RGB', (1, H))
    px = grad.load()
    for y in range(H):
        t = y / H
        px[0, y] = (int(DEEP_TOP[0] + (DEEP_BOT[0] - DEEP_TOP[0]) * t),
                    int(DEEP_TOP[1] + (DEEP_BOT[1] - DEEP_TOP[1]) * t),
                    int(DEEP_TOP[2] + (DEEP_BOT[2] - DEEP_TOP[2]) * t))
    return grad.resize((W, H))


_BG = _make_bg()


def ocean_bg():
    return _BG.copy()


def save_frames(name, painter, count):
    d = os.path.join(WORK, name)
    os.makedirs(d, exist_ok=True)
    for i in range(count):
        img = painter(i, count)
        img.save(os.path.join(d, 'f%04d.png' % i))
    return d


# --- scene 1: hook, 3s -------------------------------------------------------
def hook_frame(i, n):
    img = ocean_bg()
    dr = ImageDraw.Draw(img, 'RGBA')
    # A soft glow behind the headline, like a lamp in dark water.
    for r in range(420, 0, -12):
        a = int(26 * (1 - r / 420))
        dr.ellipse([W // 2 - r, 760 - r // 2, W // 2 + r, 760 + r // 2],
                   fill=(255, 233, 168, a))
    big = ImageFont.truetype(FONT_SANS, 148)
    dr.text((W // 2, 700), 'ONE', font=big, fill='white', anchor='mm')
    dr.text((W // 2, 860), 'PROMPT.', font=big, fill='white', anchor='mm')
    dr.line([W // 2 - 180, 980, W // 2 + 180, 980], fill=(255, 233, 168), width=8)
    sub = ImageFont.truetype(FONT_SANS_REG, 52)
    dr.text((W // 2, 1080), 'My AI agent got one sentence.', font=sub,
            fill=(210, 225, 235), anchor='mm')
    dr.text((W // 2, 1150), 'It built a whole game from it.', font=sub,
            fill=(210, 225, 235), anchor='mm')
    return img


# --- scene 2: the prompt typing itself, 5s ----------------------------------
WRAPPED = textwrap.wrap(PROMPT, width=34)


def prompt_frame(i, n):
    img = ocean_bg()
    dr = ImageDraw.Draw(img)
    label = ImageFont.truetype(FONT_SANS, 44)
    dr.text((80, 190), 'THE PROMPT', font=label, fill=(255, 233, 168))
    dr.line([80, 260, 1000, 260], fill=(255, 233, 168, 90), width=3)
    mono = ImageFont.truetype(FONT_JB, 47)
    # Typing finishes at 80% of the scene so the full prompt holds readable.
    shown = int(len(PROMPT) * min(1.0, (i + 1) / (n * 0.8)))
    typed = PROMPT[:shown]
    # Re-wrap the typed prefix so words never jump lines mid-word.
    lines = textwrap.wrap(typed, width=34) if typed else []
    y = 340
    for ln in lines:
        dr.text((80, y), ln, font=mono, fill='white')
        y += 66
    # Blinking caret at the end of the typed text.
    if (i // 12) % 2 == 0 and lines:
        cx = 80 + mono.getlength(lines[-1])
        dr.rectangle([cx + 8, y - 66 + 6, cx + 16, y - 6], fill=(255, 233, 168))
    small = ImageFont.truetype(FONT_SANS_REG, 40)
    dr.text((80, 1780), 'One sentence. No edits. No help.', font=small,
            fill=(160, 180, 195))
    return img


# --- scene 3: the real build log scrolling, 9s -------------------------------
with open(os.path.join(REPO, 'build-log.txt')) as f:
    LOG_LINES = [ln.rstrip('\n') for ln in f if ln.strip()]


def term_frame(i, n):
    img = Image.new('RGB', (W, H), (4, 10, 16))
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, W, 110], fill=(10, 22, 34))
    dr.ellipse([52, 40, 76, 64], fill=(80, 220, 130))
    hdr = ImageFont.truetype(FONT_MONO, 36)
    dr.text((100, 36), '$ agent — deep-dive build', font=hdr, fill=(220, 235, 245))
    mono = ImageFont.truetype(FONT_MONO, 30)
    lh = 46
    visible = (H - 160) // lh
    # Scroll through the log, then hold on the last screen.
    total_scroll = max(0, len(LOG_LINES) - visible)
    prog = min(1.0, i / max(1, n * 0.82))
    off = int(total_scroll * prog)
    y = 150
    for ln in LOG_LINES[off:off + visible]:
        col = (150, 230, 170) if ln.startswith('$') else (205, 220, 230)
        if 'score' in ln or 'captured' in ln:
            col = (255, 233, 168)
        dr.text((56, y), ln[:64], font=mono, fill=col)
        y += lh
    return img


def run(cmd):
    print('+ ' + ' '.join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def seg_from_frames(frames_dir, out, fps=FPS):
    run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(fps),
         '-i', os.path.join(frames_dir, 'f%04d.png'),
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(fps), out])


def main():
    hook_d = save_frames('hook', hook_frame, 3 * FPS)
    prompt_d = save_frames('prompt', prompt_frame, 5 * FPS)
    term_d = save_frames('term', term_frame, 9 * FPS)
    seg_from_frames(hook_d, os.path.join(WORK, 'seg_hook.mp4'))
    seg_from_frames(prompt_d, os.path.join(WORK, 'seg_prompt.mp4'))
    seg_from_frames(term_d, os.path.join(WORK, 'seg_term.mp4'))

    # Gameplay: pick the best death-free window from states.json — the
    # longest run where the score only climbs — 10.5s of it.
    import json
    with open(os.path.join(FRAMES, 'states.json')) as f:
        states = json.load(f)
    # Split into runs: a run ends when the score drops (death) or phase flips.
    runs = []
    run_start = 0
    for i in range(1, len(states)):
        if states[i].get('score', 0) < states[i - 1].get('score', 0):
            runs.append((run_start, i - 1))
            run_start = i
    runs.append((run_start, len(states) - 1))
    runs = [(a, b) for (a, b) in runs if b - a >= 30]
    runs.sort(key=lambda r: (states[r[1]].get('score', 0) - states[r[0]].get('score', 0),
                             r[1] - r[0]), reverse=True)
    a, b = runs[0]
    take = 315  # 10.5s
    start = a if b - a + 1 >= take else max(a, b - take + 1)
    print('gameplay window: frames %d..%d, score %s -> %s (run %d..%d)' % (
        start, start + take - 1, states[start].get('score'),
        states[min(start + take - 1, b)].get('score'), a, b), flush=True)
    run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS),
         '-start_number', str(start), '-i',
         os.path.join(FRAMES, 'f%04d.jpg'),
         '-frames:v', str(take),
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS),
         os.path.join(WORK, 'seg_game.mp4')])

    # Concat the four scenes + silent audio = 27.5s clip.
    lst = os.path.join(WORK, 'concat.txt')
    with open(lst, 'w') as f:
        for s in ('seg_hook.mp4', 'seg_prompt.mp4', 'seg_term.mp4', 'seg_game.mp4'):
            f.write("file '%s'\n" % os.path.join(WORK, s))
    run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0',
         '-i', lst, '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo',
         '-map', '0:v', '-map', '1:a', '-t', '27.5',
         '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-r', str(FPS),
         '-c:a', 'aac', '-shortest', os.path.join(WORK, 'clip.mp4')])

    # End card over the last 2.5s, holding the last frame (HOLD=2.5 -> 30.0s).
    # Numbers from make.fun press guide (9:16): REST=1.433, field x210 y1232,
    # caret 5x78, code centred on y1271 at 62px, ink #191419.
    clip = os.path.join(WORK, 'clip.mp4')
    T = 27.5
    REST = 1.433
    fc = (
        "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=2.5,"
        "format=yuva420p,split[clip][soft];"
        "[soft]gblur=sigma=28,eq=saturation=0.35,fade=t=in:st=27.5:d=0.8:alpha=1[soft];"
        "[clip][soft]overlay[bg];"
        "[1:v]format=yuva420p,setpts=PTS-STARTPTS+27.5/TB[card];"
        "[bg][card]overlay=eof_action=pass,"
        "drawbox=x=208:y=1230:w=9:h=82:color=white:t=fill:enable='gte(t,28.933)',"
        "drawtext=fontfile=" + FONT_JB + ":text=" + CODE + ":fontsize=62:"
        "fontcolor=0x191419:x=210:y=1271-(ascent-descent)/2:enable='gte(t,28.933)'[v]"
    )
    run(['ffmpeg', '-y', '-v', 'error', '-i', clip, '-c:v', 'libvpx-vp9',
         '-i', CARD, '-filter_complex', fc,
         '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
         '-r', str(FPS), '-crf', '18', '-c:a', 'aac',
         '-movflags', '+faststart', OUT])
    print('wrote ' + OUT, flush=True)


if __name__ == '__main__':
    main()
