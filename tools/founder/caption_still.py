"""Static caption reel ("Need a girl so locked in that..." trend, oli.7ward style):
ONE static photo, full screen, with a short centred white serif caption - no zoom, no movement, no branding.

usage: python3 caption_still.py photo.jpg "caption text" out.mp4 [seconds=4.0] [ypos=0.53] [music.m4a music_start]

- photo: any orientation/format Pillow can open (HEIC needs pillow-heif); it is cropped to fill 1080x1920.
- caption: one sentence, ~10-22 words; wrapped automatically, centred around the middle of the frame.
- ypos: vertical centre of the caption as a fraction of the height (0.53 = just below middle).
  Move it (0.40-0.72) so the text never sits on his face - check the frame.
- seconds: match the trending sound (martinn.bk original audio is 4 s).
- music: optional baked bed for safety (Instagram replaces it with the library audio via audioConfiguration).
"""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920


def font(size):
    f = ImageFont.truetype(os.path.join(HERE, 'fonts', 'LibreCaslonText.ttf'), size)
    try:
        f.set_variation_by_axes([400])
    except Exception:
        pass
    return f


def wrap(d, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines


def frame(photo, text, out_png, ypos=0.53):
    try:
        import pillow_heif; pillow_heif.register_heif_opener()
    except Exception:
        pass
    im = ImageOps.exif_transpose(Image.open(photo)).convert('RGB')
    im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(0.5, 0.45))
    # very light darkening so white text always reads
    im = Image.blend(im, Image.new('RGB', (W, H), (0, 0, 0)), 0.12)
    f = font(62)
    d = ImageDraw.Draw(im)
    lines = wrap(d, text, f, 760)
    lh = 76
    y0 = int(H * ypos) - lh * len(lines) // 2
    shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        sd.text(((W - tw) / 2 + 2, y0 + i * lh + 3), ln, font=f, fill=(0, 0, 0, 170))
    shadow = shadow.filter(ImageFilter.GaussianBlur(4))
    im = Image.alpha_composite(im.convert('RGBA'), shadow)
    d = ImageDraw.Draw(im)
    for i, ln in enumerate(lines):
        tw = d.textlength(ln, font=f)
        d.text(((W - tw) / 2, y0 + i * lh), ln, font=f, fill=(255, 255, 255, 255))
    im.convert('RGB').save(out_png)


def main():
    photo, text, out = sys.argv[1], sys.argv[2], sys.argv[3]
    secs = float(sys.argv[4]) if len(sys.argv) > 4 else 4.0
    ypos = float(sys.argv[5]) if len(sys.argv) > 5 else 0.53
    music = sys.argv[6] if len(sys.argv) > 6 else None
    mstart = sys.argv[7] if len(sys.argv) > 7 else '0'
    png = os.path.join(tempfile.mkdtemp(), 'f.png')
    frame(photo, text, png, ypos)
    cmd = ['ffmpeg', '-y', '-v', 'error', '-loop', '1', '-framerate', '30', '-i', png]
    if music:
        cmd += ['-ss', mstart, '-i', music, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k',
                '-af', f'afade=t=out:st={secs - 0.5}:d=0.5']
    cmd += ['-t', str(secs), '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-tune', 'stillimage',
            '-movflags', '+faststart', out]
    subprocess.run(cmd, check=True)
    print(out)


if __name__ == '__main__':
    main()
