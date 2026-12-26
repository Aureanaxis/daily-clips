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

STORY (Opal "interactive" reels – one glowing phone that evolves beat by beat, like the Aurean Axis chart lessons):
    python3 make.py story spec.json out.mp4 [--music FILE]      (duration and sound effects come from the spec)
  {"kicker":"OPAL MARKETING", "light":{"title":"...<br><span style='color:#7C5CFF'>...</span>","sub":"..."}  (optional ivory opener = LIGHT tile, cover 1300; omit = DARK, cover 2000),
   "business":{"name":"Glow Aesthetics","handle":"@glowaesthetics","icon":"✦","posts0":3,"followers0":"412","tiles":["✦","♥",...]},
   "beats":[ {"t":"stale","cap":"Your page went <b>quiet</b>."},                 profile, 3 grey tiles, red "Last post: 19 days ago"
             {"t":"fill","cap":"We post <b>every day</b>.","dur":2.6},            9 checkered tiles drop in, posts count rises, pill turns green
             {"t":"reel","cap":"Reels that <b>stop the scroll</b>.","title":"3 signs…","line":"…"},  reel playing, hearts float
             {"t":"notifs","cap":"People <b>notice</b>.","items":["❤ liked your reel",...]},       banners drop over the current screen
             {"t":"dms","cap":"Views turn into <b>DMs</b>.","dms":[{"n":"Sophie","m":"Are you taking bookings?"},...]},  inbox
             {"t":"week","cap":"Every day. <b>Done for you.</b>","title":"This week"},  Mon–Sun calendar ticks
             {"t":"chart","cap":"Reach <b>grows</b>.","title":"Accounts reached","big":"97%","bigsub":"non-followers"},  line chart draws up
             {"t":"multi","cap":"On <b>every platform</b>."},                       pulls back: Instagram + TikTok + Facebook phones
             {"t":"site","cap":"A website that <b>sells</b>.","title":"…","button":"Book now","url":"…","toast":"New enquiry received"},  website builds up + scrolls, glowing button
             {"t":"app","cap":"Your own <b>app</b>.","title":"Hi, Sophie 👋","cards":["…","…","…"],"toast":"✓ Booking confirmed"},  app screen: cards pop in, chart, tab bar, toast
             {"t":"stat","cap":"…","p":"4.36M","sub":"Trading pages we run · Instagram Insights"} ],   big glowing number
   "end":{"l1":"DM","l2":"“OPAL”"}}
  ElevenLabs (preferred for the Opal ads, voice "Gee Louise" NPC1Rk3VsPo28KCMJFLI): put "vo" on EVERY beat, generate the
  joined script as ONE take with the ElevenLabs connector, download it, and add "vo_file": "<mp3>" and "vo_words": [<the
  take's word timings>] to the spec – beat lengths then follow the voice (see eleven_voice). Otherwise:
  Any beat may carry "vo": "<one short spoken line>" – then a British female voiceover (bf_emma, always) is added, the beat
  stretches to fit the line and the music ducks under it (needs: pip install kokoro-onnx soundfile, and kokoro-v1.0.onnx +
  voices-v1.0.bin from https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/ in $KOKORO_DIR).
  Default beat length 2.2 s ("dur" to change). 8–10 beats → 22–28 s + 3.6 s end card. Captions use <b> for the accent word.
"""
import json, os, subprocess, sys, tempfile, argparse, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sfx

VO_VOICE = 'bf_emma'   # Jakub: Opal voiceovers are ALWAYS the British female voice
VO_SR = 24000

def eleven_voice(spec):
    """ElevenLabs voiceover (Jakub, 24 Dec 2026: Opal ads use ElevenLabs voice "Gee Louise", voice_id NPC1Rk3VsPo28KCMJFLI).
    The whole script (every beat's "vo" joined in order, one take so it flows naturally) is generated with the ElevenLabs
    connector, downloaded as an mp3, and given here as spec["vo_file"] plus the take's word timings as spec["vo_words"]
    ([{"text","start","end"}, ...] exactly as creative_get_flow_run_status returns them under media[].words).
    Each beat then lasts from the start of its line to the start of the next one, so the picture follows the voice."""
    import numpy as np
    words = [w for w in spec['vo_words'] if w.get('type', 'word') == 'word']
    beats = [b for b in spec['beats'] if b.get('vo')]
    if len(beats) != len(spec['beats']):
        raise SystemExit('vo_file needs a "vo" line on every beat')
    starts, k = [], 0
    for b in beats:
        n = len(b['vo'].split())
        if k >= len(words):
            raise SystemExit('vo_words ran out at beat: ' + b['vo'])
        starts.append(words[k]['start']); k += n
    end = words[-1]['end']
    for i, b in enumerate(beats):
        nxt = starts[i + 1] if i + 1 < len(starts) else end + 0.6
        b['dur'] = max(1.6, nxt - starts[i])
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', spec['vo_file'], '-ac', '1', '-ar', str(VO_SR), '-f', 's16le', '-'],
                         check=True, capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    return {'__file__': a, '__lead__': starts[0]}

def voice_lines(spec):
    """Synthesize each beat's "vo" with Kokoro (model files in $KOKORO_DIR, default tools/opal/tts) and stretch beat
    durations so every line fits (+0.5 s). Returns {beat_index: samples} or {} when no beat has "vo"."""
    if spec.get('vo_file'):
        return eleven_voice(spec)
    idx = [i for i, b in enumerate(spec['beats']) if b.get('vo')]
    if not idx:
        return {}
    import numpy as np
    from kokoro_onnx import Kokoro
    kd = os.environ.get('KOKORO_DIR', os.path.join(HERE, '..', 'opal', 'tts'))
    k = Kokoro(os.path.join(kd, 'kokoro-v1.0.onnx'), os.path.join(kd, 'voices-v1.0.bin'))
    out = {}
    for i in idx:
        a, _ = k.create(spec['beats'][i]['vo'], voice=VO_VOICE, speed=1.0, lang='en-gb')
        a = a.astype(np.float32); nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(nz[0] - 240, 0): nz[-1] + 1200] if len(nz) else a
        out[i] = a
        spec['beats'][i]['dur'] = max(spec['beats'][i].get('dur', 2.2), len(a) / VO_SR + 0.5)
    return out

def mix_voice(spec, vo, out, dur):
    """Lay the voice lines at their beat starts and duck the music/SFX under them, in out.mp4 and out_ig.mp4."""
    import numpy as np, wave
    t = 1.55 if spec.get('light') else 0.25
    track = np.zeros(int((dur + 1) * VO_SR), np.float32)
    if '__file__' in vo:   # one ElevenLabs take: its first word lands 0.15 s into the first beat
        a = vo['__file__']; sh = int((t + 0.15 - vo['__lead__']) * VO_SR)
        if sh < 0:
            a, sh = a[-sh:], 0
        n = min(len(a), len(track) - sh); track[sh:sh + n] += a[:n]
        vo = {}
    for i, b in enumerate(spec['beats']):
        if i in vo:
            s0 = int((t + 0.15) * VO_SR); track[s0:s0 + len(vo[i])] += vo[i][:len(track) - s0]
        t += b.get('dur', 2.2)
    track = track[:int(dur * VO_SR)]; track /= max(np.abs(track).max(), 1e-6) / 0.9
    wav = out + '.vo.wav'
    with wave.open(wav, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(VO_SR); w.writeframes((track * 32767).astype(np.int16).tobytes())
    fc = ('[1:a]highpass=f=90,equalizer=f=180:t=q:w=1:g=2,equalizer=f=6500:t=q:w=1.5:g=-2,'
          'acompressor=threshold=-22dB:ratio=2.5:attack=10:release=150,aecho=0.8:0.5:28|46:0.10|0.06,'
          'loudnorm=I=-14:TP=-1.5:LRA=7,aresample=44100,asplit=2[v1][v2];'
          '[0:a]volume=0.6[m];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];'
          '[md][v2]amix=inputs=2:normalize=0:weights=1 1,alimiter=limit=0.95[a]')
    for f in (out, out[:-4] + '_ig.mp4'):
        tmp = f + '.tmp.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-i', wav, '-filter_complex', fc, '-map', '0:v', '-map', '[a]',
                        '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', tmp], check=True)
        os.replace(tmp, f)
    os.remove(wav)

def page_info(html_text):
    """Read window.DURATION / window.EVENTS computed by a self-timing page (opal_story.html)."""
    from playwright.sync_api import sync_playwright
    tmp = os.path.join(HERE, '_info_%d.html' % os.getpid()); open(tmp, 'w').write(html_text)
    try:
        with sync_playwright() as p:
            b = p.chromium.launch(args=['--allow-file-access-from-files']); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
            pg.goto('file://' + tmp); info = pg.evaluate('[window.DURATION, window.EVENTS]'); b.close()
    finally:
        os.remove(tmp)
    return info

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
    ap.add_argument('mode', choices=['promo', 'html', 'story']); ap.add_argument('src'); ap.add_argument('out')
    ap.add_argument('--music'); ap.add_argument('--music-start', type=float, default=0)
    ap.add_argument('--dur', type=float); ap.add_argument('--repl', default='{}'); ap.add_argument('--events')
    a = ap.parse_args()
    frames = tempfile.mkdtemp(prefix='glowfr_')
    if a.mode == 'promo':
        spec = json.load(open(a.src))
        html = open(os.path.join(HERE, 'glow_promo.html')).read().replace('__SPEC__', json.dumps(spec))
        ev, dur = promo_events(spec)
    elif a.mode == 'story':
        spec = json.load(open(a.src))
        vo = voice_lines(spec)  # beats with "vo" get a British female voiceover (Kokoro bf_emma); beat lengths stretch to fit
        html = open(os.path.join(HERE, 'opal_story.html')).read().replace('__SPEC__', json.dumps(spec))
        dur, ev = page_info(html)
    else:
        html = open(a.src).read()
        for k, v in json.loads(a.repl).items(): html = html.replace(k, v)
        dur = a.dur; ev = json.load(open(a.events)) if a.events else [[0, 'whoosh', .4]]
    # html lives next to assets in HERE (logos, base.css, common.js)
    render_frames(html, frames, dur)
    encode(frames, dur, ev, a.music, a.music_start, os.path.abspath(a.out))
    if a.mode == 'story' and vo:
        mix_voice(spec, vo, os.path.abspath(a.out), dur)
    shutil.rmtree(frames)
    print(json.dumps({'out': a.out, 'ig': a.out[:-4] + '_ig.mp4', 'duration': round(dur, 2),
                      'cover_ms': 1300 if (a.mode in ('promo', 'story') and json.load(open(a.src)).get('light')) or ('"__LIGHT__": "true"' in a.repl or '"__LIGHT__":"true"' in a.repl) else 2000}))
