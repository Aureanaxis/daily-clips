"""Founder-story reel: real footage + big serif headline
(the Aurean Axis 'MEET THE FOUNDER / BEFORE THE CHARTS, I WAS A WELDER.' style that did well on IG + TikTok).

usage: python3 founder.py spec.json out.mp4

spec keys:
  clip        path to a vertical source video (any size, scaled to fill)
  start       second in the clip to start from
  dur         length in seconds (default 10)
  brand       true -> small gold "AUREAN AXIS" at the top (Aurean Axis pages); false -> no branding (jakub.xau)
  theme       "light" (default) = full-bleed footage, headline over a dark bottom fade
              "dark"  = black tile, footage in a framed window, headline on black below it
              (Aurean Axis grid: light reels use cover 1300 ms, dark reels cover 2600 ms)
  kicker      small spaced caps line above the headline, e.g. "MEET THE FOUNDER" (optional)
  lines       [[text, gold], ...]  gold=1 draws the line in gold. Keep 2-4 lines, CAPS, last line(s) gold.
  music       optional audio file to bake in (TikTok/Facebook need it; Instagram gets library audio instead)
  music_start optional seconds into the music file
All text is fully on screen by 1.2 s and stays until the end.
"""
import json, subprocess, sys, os, tempfile
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
CREAM = (244, 236, 222, 255)
GOLD = (201, 162, 88, 255)
BG = (10, 10, 10)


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


def main(spec_path, out):
    s = json.load(open(spec_path))
    tmp = tempfile.mkdtemp()
    dark = s.get('theme', 'light') == 'dark'
    lines = s['lines']
    dur = float(s.get('dur', 10))
    x0 = 90
    probe = ImageDraw.Draw(Image.new('RGB', (10, 10)))
    size = s.get('size', 124 if dark else 132)
    while size > 64 and max(probe.textlength(t, font=font(size)) for t, _ in lines) > W - 2 * x0:
        size -= 4
    hf = font(size)
    lh = int(size * 1.02)
    if dark:
        win = (90, 300, 990, 1300)            # footage window
        ytop = 1300 + 150 + (s.get('kicker') and 20 or 0)
        ytop = min(ytop, H - 170 - lh * len(lines))
    else:
        ytop = H - 300 - lh * len(lines)

    layers = []
    if s.get('brand'):
        layers.append((layer(lambda d: spaced(d, (0, 176), 'AUREAN AXIS', font(40, 500), GOLD, 7, True),
                             os.path.join(tmp, 'brand.png')), 0.0))
    if s.get('kicker'):
        layers.append((layer(lambda d: spaced(d, (x0 + 4, ytop - 74), s['kicker'], font(38, 600),
                                              (240, 233, 220, 255), 6), os.path.join(tmp, 'kick.png')), 0.1))
    for i, (t, gold) in enumerate(lines):
        y = ytop + i * lh
        layers.append((layer(lambda d, t=t, y=y, gold=gold: d.text((x0, y), t, font=hf, fill=GOLD if gold else CREAM),
                             os.path.join(tmp, f'l{i}.png')), 0.2 + 0.18 * i))

    if dark:
        ww, wh = win[2] - win[0], win[3] - win[1]
        vid = (f"[0:v]trim=start={s['start']}:duration={dur},setpts=PTS-STARTPTS,"
               f"scale={ww}:{wh}:force_original_aspect_ratio=increase,crop={ww}:{wh},"
               f"zoompan=z='min(1+0.003*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={ww}x{wh}:fps=30,"
               "eq=contrast=1.06:saturation=0.9:brightness=-0.02[clip]")
        frame = Image.new('RGBA', (W, H), BG + (255,))
        fd = ImageDraw.Draw(frame)
        fd.rectangle([win[0] - 3, win[1] - 3, win[2] + 2, win[3] + 2], outline=GOLD, width=2)
        fd.rectangle(win, fill=(0, 0, 0, 0))
        fp = os.path.join(tmp, 'frame.png'); frame.save(fp)
        inputs = ['-f', 'lavfi', '-i', f'color=c=0x0a0a0a:s={W}x{H}:r=30:d={dur}', '-i', s['clip'],
                  '-loop', '1', '-t', str(dur), '-i', fp]
        vid = vid.replace('[0:v]', '[1:v]')
        fc = [vid, f'[0:v][clip]overlay={win[0]}:{win[1]}[b0]', '[b0][2:v]overlay=0:0[v1]']
        first = 3
    else:
        vid = (f"[0:v]trim=start={s['start']}:duration={dur},setpts=PTS-STARTPTS,"
               "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,"
               "zoompan=z='min(1+0.0035*on,1.12)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
               "eq=contrast=1.06:saturation=0.92:brightness=-0.03[v0]")
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for y in range(int(H * 0.42), H):
            a = int(245 * min(1, max(0, (y - H * 0.42) / (H * 0.45))) ** 1.1)
            gd.line([(0, y), (W, y)], fill=(8, 8, 8, a))
        for y in range(0, 330):
            a = int(150 * (1 - y / 330) ** 1.5)
            gd.line([(0, y), (W, y)], fill=(8, 8, 8, a))
        gp = os.path.join(tmp, 'grad.png'); g.save(gp)
        inputs = ['-i', s['clip'], '-loop', '1', '-t', str(dur), '-i', gp]
        fc = [vid, '[v0][1:v]overlay=0:0[v1]']
        first = 2

    cur = 'v1'
    for k, (p, st) in enumerate(layers):
        inputs += ['-loop', '1', '-t', str(dur), '-i', p]
        fc.append(f"[{first + k}:v]format=rgba,fade=in:st={st}:d=0.4:alpha=1[t{k}]")
        fc.append(f"[{cur}][t{k}]overlay=0:0[o{k}]")
        cur = f'o{k}'
    fc.append(f"[{cur}]fade=out:st={dur - 0.4}:d=0.4,format=yuv420p[vout]")
    amap = []
    if s.get('music'):
        inputs += ['-ss', str(s.get('music_start', 0)), '-i', s['music']]
        ai = first + len(layers)
        fc.append(f"[{ai}:a]atrim=0:{dur},asetpts=PTS-STARTPTS,afade=t=in:d=0.3,afade=t=out:st={dur - 1.2}:d=1.2[aout]")
        amap = ['-map', '[aout]', '-c:a', 'aac', '-b:a', '192k']
    cmd = ['ffmpeg', '-y', '-v', 'error'] + inputs + ['-filter_complex', ';'.join(fc), '-map', '[vout]'] + amap + \
          ['-t', str(dur), '-r', '30', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
           '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
