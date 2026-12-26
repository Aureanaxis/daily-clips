"""Founder-story reel: a short multi-scene STORY (4-5 scenes, ~15-18 s) told with real footage + big serif
headlines - the style of the Aurean Axis "MEET THE FOUNDER / BEFORE THE CHARTS, I WAS A WELDER." reel and the
original "4 years ago I was a welder" story reel (hook -> fab business -> £65k lost -> it clicked -> CTA).

usage: python3 founder.py spec.json out.mp4

spec:
{
  "brand": true,                 # true -> small gold "AUREAN AXIS" label on every scene + logo end card
  "theme": "light" | "dark",     # light = full-bleed footage scenes; dark = black tile, footage in a gold-framed window
                                 # (Aurean Axis grid: light reels use cover 1300 ms, dark reels cover 2600 ms)
  "scenes": [                    # 3-5 scenes, each ~3-3.8 s. Scene 1 is the hook (>= 3.2 s so the 1.3 s cover shows it)
     {"clip": "src/weld1.mp4", "start": 128, "dur": 3.6,
      "kicker": "MEET THE FOUNDER",                     # optional small spaced caps line
      "lines": [["BEFORE THE", 0], ["CHARTS,", 0], ["I WAS A WELDER.", 1]]},   # 1 = gold line
     ...
  ],
  "end": {"lines": [["NOW I TEACH THE", 0], ["STRATEGY I USE", 0], ["EVERY DAY.", 1]],
          "pill": "DM \\"GOLD\\"", "dur": 3.2},           # optional end card (Aurean Axis: logo + lines + pill;
                                                          #  TikTok copy: pill "FOLLOW @AUREANAXIS")
  "music": "track.m4a", "music_start": 0                 # optional baked music (TikTok/Facebook); must be longer than the reel
}
Text on each scene is fully on screen 0.6 s after the scene starts. Scenes cross-fade (0.35 s).
"""
import json, subprocess, sys, os, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
CREAM = (244, 236, 222, 255)
GOLD = (201, 162, 88, 255)
XF = 0.35  # crossfade


def font(size, wght=700, name='LibreCaslonText.ttf'):
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', name), size)
    try:
        f.set_variation_by_axes([wght])
    except Exception:
        pass
    return f


def spaced(d, xy, text, f, fill, track, center=False):
    widths = [d.textlength(c, font=f) for c in text]
    total = sum(widths) + track * (len(text) - 1)
    x, y = xy
    if center:
        x = (W - total) / 2
    for c, w in zip(text, widths):
        d.text((x, y), c, font=f, fill=fill)
        x += w + track


def layer(fn, path):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fn(ImageDraw.Draw(im))
    im.save(path)
    return path


def fit(lines, size, maxw):
    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    while size > 60 and max(probe.textlength(t, font=font(size)) for t, _ in lines) > maxw:
        size -= 4
    return size


def run(cmd):
    subprocess.run(cmd, check=True)


def scene(sc, brand, dark, tmp, k, out):
    lines, dur = sc['lines'], float(sc['dur'])
    x0 = 90
    size = fit(lines, sc.get('size', 124 if dark else 132), W - 2 * x0)
    hf = font(size)
    lh = int(size * 1.16)
    if dark:
        win = (90, 300, 990, 1300)
        ytop = min(1300 + 170, H - 170 - lh * len(lines))
    else:
        ytop = H - 300 - lh * len(lines)
    layers = []
    if brand:
        layers.append((layer(lambda d: spaced(d, (0, 176), 'AUREAN AXIS', font(40, 500), GOLD, 7, True),
                             os.path.join(tmp, f's{k}_brand.png')), 0.0, 0.01))
    if sc.get('kicker'):
        layers.append((layer(lambda d: spaced(d, (x0 + 4, ytop - 74), sc['kicker'], font(38, 600),
                                              (240, 233, 220, 255), 6), os.path.join(tmp, f's{k}_kick.png')), 0.05, 0.3))
    for i, (t, gold) in enumerate(lines):
        y = ytop + i * lh
        layers.append((layer(lambda d, t=t, y=y, gold=gold: d.text((x0, y), t, font=hf, fill=GOLD if gold else CREAM),
                             os.path.join(tmp, f's{k}_l{i}.png')), 0.1 + 0.12 * i, 0.3))
    if dark:
        ww, wh = win[2] - win[0], win[3] - win[1]
        frame = Image.new('RGBA', (W, H), (10, 10, 10, 255))
        fd = ImageDraw.Draw(frame)
        fd.rectangle([win[0] - 3, win[1] - 3, win[2] + 2, win[3] + 2], outline=GOLD, width=2)
        fd.rectangle(win, fill=(0, 0, 0, 0))
        fp = os.path.join(tmp, f's{k}_frame.png'); frame.save(fp)
        inputs = ['-f', 'lavfi', '-i', f'color=c=0x0a0a0a:s={W}x{H}:r=30:d={dur}',
                  '-ss', str(sc['start']), '-t', str(dur + 0.5), '-i', sc['clip'],
                  '-loop', '1', '-t', str(dur), '-i', fp]
        # QUALITY (Jakub, 13 Dec 2026: footage looked "extremely bad low quality"): zoom on a 2x oversampled
        # frame with lanczos, then scale down + light sharpen – never zoompan at output size (soft + jittery)
        fc = [f"[1:v]setpts=PTS-STARTPTS,fps=30,scale={ww*2}:{wh*2}:force_original_aspect_ratio=increase:flags=lanczos,crop={ww*2}:{wh*2},"
              f"zoompan=z='min(1+0.0025*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={ww*2}x{wh*2}:fps=30,"
              f"scale={ww}:{wh}:flags=lanczos,unsharp=5:5:0.5:5:5:0,"
              "eq=contrast=1.05:saturation=0.95:brightness=-0.01[clip]",
              f'[0:v][clip]overlay={win[0]}:{win[1]}:shortest=1[b0]', '[b0][2:v]overlay=0:0[v1]']
        first = 3
    else:
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for y in range(int(H * 0.42), H):
            a = int(245 * min(1, max(0, (y - H * 0.42) / (H * 0.45))) ** 1.1)
            gd.line([(0, y), (W, y)], fill=(8, 8, 8, a))
        for y in range(0, 330):
            a = int(150 * (1 - y / 330) ** 1.5)
            gd.line([(0, y), (W, y)], fill=(8, 8, 8, a))
        gp = os.path.join(tmp, f's{k}_grad.png'); g.save(gp)
        inputs = ['-ss', str(sc['start']), '-t', str(dur + 0.5), '-i', sc['clip'], '-loop', '1', '-t', str(dur), '-i', gp]
        fc = ["[0:v]setpts=PTS-STARTPTS,fps=30,scale=2160:3840:force_original_aspect_ratio=increase:flags=lanczos,crop=2160:3840,"
              "zoompan=z='min(1+0.0025*on,1.06)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=2160x3840:fps=30,"
              "scale=1080:1920:flags=lanczos,unsharp=5:5:0.5:5:5:0,"
              "eq=contrast=1.05:saturation=0.95:brightness=-0.02[v0]", '[v0][1:v]overlay=0:0[v1]']
        first = 2
    cur = 'v1'
    for j, (p, st, fd_) in enumerate(layers):
        inputs += ['-loop', '1', '-t', str(dur), '-i', p]
        fc.append(f"[{first + j}:v]format=rgba,fade=in:st={st}:d={fd_}:alpha=1[t{j}]")
        fc.append(f"[{cur}][t{j}]overlay=0:0[o{j}]")
        cur = f'o{j}'
    fc.append(f"[{cur}]trim=duration={dur},setpts=PTS-STARTPTS,format=yuv420p[vout]")
    run(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-an',
         '-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', out])


def end_card(e, brand, tmp, out):
    dur = float(e.get('dur', 3.2))
    bg = Image.new('RGB', (W, H), (10, 10, 10))
    bd = ImageDraw.Draw(bg)
    for y in range(H):  # soft gold glow in the middle
        a = max(0, 1 - abs(y - H * 0.45) / (H * 0.45))
        c = int(10 + 22 * a ** 2)
        bd.line([(0, y), (W, y)], fill=(c + 6, c + 2, max(10, c - 8)))
    bp = os.path.join(tmp, 'end_bg.png'); bg.save(bp)
    lines = e['lines']
    size = fit(lines, 104, W - 180)
    hf = font(size)
    lh = int(size * 1.18)
    ytop = 960 if brand else 760
    lays = []
    if brand:
        logo = Image.open('/home/claude/daily-clips/tools/aa/logo_gold.png').convert('RGBA')
        logo.thumbnail((380, 380))
        def dl(d, logo=logo):
            pass
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.alpha_composite(logo, ((W - logo.width) // 2, 470))
        lp = os.path.join(tmp, 'end_logo.png'); im.save(lp); lays.append((lp, 0.0))

    def dtext(d):
        for i, (t, gold) in enumerate(lines):
            tw = d.textlength(t, font=hf)
            d.text(((W - tw) / 2, ytop + i * lh), t, font=hf, fill=GOLD if gold else CREAM)
    lays.append((layer(dtext, os.path.join(tmp, 'end_text.png')), 0.15))
    if e.get('pill'):
        def dpill(d):
            pf = font(44, 700)
            tw = d.textlength(e['pill'], font=pf)
            x1, y1 = (W - tw) / 2 - 44, ytop + len(lines) * lh + 70
            d.rounded_rectangle([x1, y1, x1 + tw + 88, y1 + 92], radius=46, fill=GOLD)
            d.text((x1 + 44, y1 + 18), e['pill'], font=pf, fill=(16, 14, 10, 255))
        lays.append((layer(dpill, os.path.join(tmp, 'end_pill.png')), 0.5))
    inputs = ['-loop', '1', '-t', str(dur), '-i', bp]
    fc = ['[0:v]format=rgba[v0]']
    cur = 'v0'
    for j, (p, st) in enumerate(lays):
        inputs += ['-loop', '1', '-t', str(dur), '-i', p]
        fc.append(f"[{j + 1}:v]format=rgba,fade=in:st={st}:d=0.35:alpha=1[t{j}]")
        fc.append(f"[{cur}][t{j}]overlay=0:0[o{j}]")
        cur = f'o{j}'
    fc.append(f"[{cur}]fps=30,format=yuv420p[vout]")
    run(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-t', str(dur),
         '-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', out])
    return dur


def main(spec_path, out):
    s = json.load(open(spec_path))
    tmp = tempfile.mkdtemp()
    brand, dark = bool(s.get('brand')), s.get('theme', 'light') == 'dark'
    segs, durs = [], []
    for k, sc in enumerate(s['scenes']):
        p = os.path.join(tmp, f'seg{k}.mp4')
        scene(sc, brand, dark, tmp, k, p)
        segs.append(p); durs.append(float(sc['dur']))
    if s.get('end'):
        p = os.path.join(tmp, 'end.mp4')
        durs.append(end_card(s['end'], brand, tmp, p)); segs.append(p)
    inputs, fc = [], []
    for p in segs:
        inputs += ['-i', p]
    cur, off = '0:v', 0.0
    for k in range(1, len(segs)):
        off += durs[k - 1] - XF
        fc.append(f"[{cur}][{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{k}]")
        cur = f'x{k}'
        off = off  # running offset already accounts for overlap
    total = sum(durs) - XF * (len(segs) - 1)
    fc.append(f"[{cur}]fade=out:st={total - 0.35:.3f}:d=0.35,format=yuv420p[vout]")
    amap = []
    if s.get('music'):
        inputs += ['-ss', str(s.get('music_start', 0)), '-i', s['music']]
        fc.append(f"[{len(segs)}:a]atrim=0:{total:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,"
                  f"afade=t=out:st={total - 1.2:.3f}:d=1.2[aout]")
        amap = ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']
    run(['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]'] + amap +
        ['-t', f'{total:.3f}', '-r', '30', '-c:v', 'libx264', '-preset', 'slow', '-crf', '16', '-profile:v', 'high', '-maxrate', '20M', '-bufsize', '40M', '-pix_fmt', 'yuv420p',
         '-movflags', '+faststart', out])
    print(f'{out}: {total:.1f}s, {len(segs)} segments')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
