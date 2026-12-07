#!/usr/bin/env python3
"""Glow-style animated reels (Aurean Axis gold / Opal iridescent) - the Maciej Letek look:
pitch-black background, ONE glowing object per beat, a 2-6 word caption on top (key word coloured),
a new beat every ~1.9 s, gold/opal dust + floor glow, ending on logo + a glowing CTA box.

USAGE
  Promo / Opal / any object-based reel (spec JSON, see glow_promo.html OBJ library):
    python3 make.py promo spec.json out.mp4 [--music FILE] [--music-start S]
  Bespoke HTML (e.g. chart lessons; copy lesson_golden_pocket.html and edit CAPS/data/annotations):
    python3 make.py html lesson.html out.mp4 --dur 28 [--repl '{"__LIGHT__":"true",...}'] [--events ev.json] [--music FILE]
  Always writes out.mp4 (music + sound effects, for TikTok/preview) and out_ig.mp4 (sound effects only,
  for Instagram where the library song is added with audioConfiguration videoVolume 35).
  Omit --music to get SFX only in both.

SPEC (promo)
  {"palette":"gold"|"opal", "logo":"logo_gold.png", "logoLight":"...", "logoW":300, "kicker":"GOLD 101 · LESSON 31",
   "light":{"title":"What is the<br><span style='color:#A97B2C'>golden pocket?</span>","sub":"..."}   # optional: ivory opener 0-1.5 s = LIGHT cover (videoCoverMilliseconds 1300). Omit for a dark tile (cover ~2000).
   "scenes":[{"cap":"Build <b>trust</b>.","obj":"shield","p":"optional text for coin/text","sub":"optional small line","dur":1.9}, ...],
   "end":{"icon":"chat"|"send","l1":"DM","l2":"“GOLD”"}, "risk":"risk line shown under the box"}
  objects: shield funnel laptop phone coin(p) bulb target chart clock chat lock grid calendar orb text(p) users
"""
import json, os, subprocess, sys, tempfile, argparse, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx

def render_frames(html_text, outdir, dur, w=1080, h=1920):
    from playwright.sync_api import sync_playwright
    tmp = os.path.join(HERE, '_render_%d.html' % os.getpid())
    open(tmp, 'w').write(html_text)
    os.makedirs(outdir, exist_ok=True)
    n = int(round(dur * 30))
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--allow-file-access-from-files'])
            pg = b.new_page(viewport={'width': w, 'height': h})
            pg.goto('file://' + tmp); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(300)
            for i in range(n):
                pg.evaluate('t => render(t)', i / 30)
                pg.screenshot(path=f'{outdir}/{i:05d}.jpg', type='jpeg', quality=92)
            b.close()
    finally:
        os.remove(tmp)
    return n

def promo_events(spec):
    t = 1.55 if spec.get('light') else 0.2
    ev = [[0.0, 'whoosh', .3]] + ([[1.35, 'whoosh', .6, .5], [1.5, 'bass', .5]] if spec.get('light') else [[0.1, 'bass', .5]])
    for s in spec['scenes']:
        d = s.get('dur', 1.9)
        ev += [[t, 'whoosh', .35], [t + .08, 'pop', .6]]
        if s.get('obj') in ('coin', 'text'): ev += [[t + .1, 'chime', .25]]
        if s.get('obj') in ('shield', 'lock', 'calendar', 'target'): ev += [[t + .45, 'click']]
        t += d
    ev += [[t, 'whoosh', .5], [t + .1, 'bass', .6], [t + .6, 'pop', .8], [t + .65, 'chime', .3]]
    return ev, t + 3.6

def encode(frames, dur, events, music, mstart, out):
    wav = out + '.sfx.wav'
    x = sfx.build(events, dur); x = x / max(1e-9, abs(x).max()) * 0.8; sfx.write(wav, x)
    fade = f'fade=t=out:st={dur-0.35:.2f}:d=0.35'
    if music:
        fc = (f'[2:a]atrim={mstart}:{mstart+dur},asetpts=PTS-STARTPTS,volume=0.5,afade=t=in:d=0.4,afade=t=out:st={dur-1.2:.2f}:d=1.2[m];'
              f'[1:a]volume=0.9[s];[m][s]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5[a];[0:v]{fade}[v]')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{frames}/%05d.jpg', '-i', wav, '-i', music,
                        '-filter_complex', fc, '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                        '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(dur), out], check=True)
    else:
        shutil.copy(wav, wav + '.tmp.wav')
    ig = out[:-4] + '_ig.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '30', '-i', f'{frames}/%05d.jpg', '-i', wav,
                    '-filter_complex', f'[1:a]loudnorm=I=-16:TP=-1.5[a];[0:v]{fade}[v]', '-map', '[v]', '-map', '[a]',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-t', str(dur), ig], check=True)
    if not music: shutil.copy(ig, out)
    for f in (wav, wav + '.tmp.wav'):
        if os.path.exists(f): os.remove(f)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('mode', choices=['promo', 'html']); ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--music'); ap.add_argument('--music-start', type=float, default=0)
    ap.add_argument('--dur', type=float); ap.add_argument('--repl', default='{}'); ap.add_argument('--events')
    a = ap.parse_args()
    frames = tempfile.mkdtemp(prefix='glowfr_')
    if a.mode == 'promo':
        spec = json.load(open(a.src))
        html = open(os.path.join(HERE, 'glow_promo.html')).read().replace('__SPEC__', json.dumps(spec))
        ev, dur = promo_events(spec)
    else:
        html = open(a.src).read()
        for k, v in json.loads(a.repl).items(): html = html.replace(k, v)
        dur = a.dur; ev = json.load(open(a.events)) if a.events else [[0, 'whoosh', .4]]
    # html lives next to assets in HERE (logos, base.css, common.js)
    render_frames(html, frames, dur)
    encode(frames, dur, ev, a.music, a.music_start, os.path.abspath(a.out))
    shutil.rmtree(frames)
    print(json.dumps({'out': a.out, 'ig': a.out[:-4] + '_ig.mp4', 'duration': round(dur, 2),
                      'cover_ms': 1300 if (a.mode == 'promo' and json.load(open(a.src)).get('light')) or ('"__LIGHT__": "true"' in a.repl or '"__LIGHT__":"true"' in a.repl) else 2000}))
