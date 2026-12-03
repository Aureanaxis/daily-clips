"""Text-over-B-roll montage (Jun Yuh "when God wants to make you successful..." format).
One line of white lowercase sans text per shot, upper-middle third, hard cuts, slow push-in, music lifts on the last shot.

usage: python3 montage.py spec.json out.mp4
spec: {"shots":[{"src":path,"start":s,"dur":d,"text":"..."} ...], "music": wav/m4a (optional), "music_start": 0}
A src that is a photo (jpg/heic/png) is shown with a slow zoom.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H = 1080, 1920
FONT = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'


def text_png(text, path, ypos=0.36):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    f = ImageFont.truetype(FONT, 58)
    d = ImageDraw.Draw(im)
    words = text.split()
    lines = [text]
    if d.textlength(text, font=f) > 860:
        best = None
        for k in range(1, len(words)):
            a, b = ' '.join(words[:k]), ' '.join(words[k:])
            m = max(d.textlength(a, font=f), d.textlength(b, font=f))
            if best is None or m < best[0]: best = (m, [a, b])
        lines = best[1]
    lh = 74
    y0 = int(H * ypos) - lh * len(lines) // 2
    band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
    bh = lh * len(lines)
    for y in range(y0 - 140, y0 + bh + 140):
        dist = max(0, (y0 - y) if y < y0 else (y - (y0 + bh)) if y > y0 + bh else 0)
        bd.line([(0, y), (W, y)], fill=(0, 0, 0, int(95 * max(0, 1 - dist / 140))))
    im = Image.alpha_composite(im, band)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        sd.text(((W - tw) / 2, y0 + i * lh + 2), ln, font=f, fill=(0, 0, 0, 230))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    im = Image.alpha_composite(im, sh); d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y0 + i * lh), ln, font=f, fill=(255, 255, 255, 255))
    im.save(path)


def is_photo(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    try:
        return float(r.stdout.strip() or 0) < 1.0
    except ValueError:
        return True


def shot(s, i, tmp):
    out = os.path.join(tmp, f's{i}.mp4')
    tp = os.path.join(tmp, f't{i}.png'); text_png(s['text'], tp, s.get('ypos', 0.36))
    dur = s['dur']
    grade = "eq=contrast=1.05:saturation=0.85:brightness=-0.04"
    zoom = f"zoompan=z='1+0.0016*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps=30"
    if is_photo(s['src']):
        try:
            import pillow_heif; pillow_heif.register_heif_opener()
        except Exception:
            pass
        im = ImageOps.exif_transpose(Image.open(s['src'])).convert('RGB')
        im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.4))
        jp = os.path.join(tmp, f'p{i}.png'); im.save(jp)
        inp = ['-loop', '1', '-t', str(dur), '-i', jp]
        v = f"[0:v]fps=30,{zoom},{grade}[b]"
    else:
        inp = ['-ss', str(s['start']), '-t', str(dur), '-i', s['src']]
        v = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30,{zoom},{grade}[b]"
    fc = v + ";[1:v]format=rgba[t];[b][t]overlay=0:0,format=yuv420p[v]"
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-loop', '1', '-t', str(dur), '-i', tp, '-filter_complex', fc,
                    '-map', '[v]', '-t', str(dur), '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-an', out], check=True)
    return out


def main(spec, out):
    s = json.load(open(spec))
    tmp = tempfile.mkdtemp()
    parts = [shot(x, i, tmp) for i, x in enumerate(s['shots'])]
    lst = os.path.join(tmp, 'l.txt')
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts))
    total = sum(x['dur'] for x in s['shots'])
    cmd = ['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
    if s.get('music'):
        cmd += ['-ss', str(s.get('music_start', 0)), '-i', s['music'], '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k']
    cmd += ['-t', str(total), '-vf', f"fade=out:st={total - 0.6}:d=0.6", '-c:v', 'libx264', '-preset', 'medium', '-crf', '19',
            '-pix_fmt', 'yuv420p', '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print(out, total)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
