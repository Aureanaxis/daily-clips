"""Emotional build score for text montages (no loops): quiet piano arpeggios -> riser -> full chords + bass + soft kick at the drop.
usage: python3 score.py out.wav total_secs drop_secs [bar_secs=2.4]
"""
import sys, numpy as np, wave

SR = 44100


def note(freq, dur, amp=0.3, decay=2.2):
    t = np.arange(int(dur * SR)) / SR
    env = np.exp(-t * decay) * (1 - np.exp(-t * 300))
    sig = sum(a * np.sin(2 * np.pi * freq * k * t * (1 + 0.0007 * (k - 1))) for k, a in [(1, 1), (2, .45), (3, .2), (4, .1), (5, .05)])
    return amp * env * sig


def pad(freqs, dur, amp=0.08):
    t = np.arange(int(dur * SR)) / SR
    env = np.minimum(1, t / 0.8) * np.minimum(1, (dur - t) / 0.6)
    s = sum(np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.003 * t) + 0.3 * np.sin(2 * np.pi * f * 2 * t) for f in freqs)
    return amp * env * s / len(freqs)


def add(buf, sig, at):
    i = int(at * SR)
    n = min(len(sig), len(buf) - i)
    if n > 0:
        buf[i:i + n] += sig[:n]


def m2f(m): return 440 * 2 ** ((m - 69) / 12)


def main():
    out, total, drop = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    bar = float(sys.argv[4]) if len(sys.argv) > 4 else 2.4
    L = np.zeros(int((total + 3) * SR)); R = np.zeros_like(L)
    # Am - F - C - G  (midi roots)
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (55, [55, 59, 62])]
    step = bar / 8
    b = 0; t0 = 0.0
    while t0 < total:
        root, ch = prog[b % 4]
        after = t0 >= drop - 1e-6
        # arpeggio (8ths), up an octave
        pat = [0, 1, 2, 1, 0, 2, 1, 2]
        for k, idx in enumerate(pat):
            f = m2f(ch[idx] + 12 + (12 if after and k % 2 else 0))
            amp = (0.10 if not after else 0.13) * (1.0 if k % 4 == 0 else 0.75)
            s = note(f, 1.6, amp, 2.6)
            add(L, s * (0.8 if k % 2 else 1.0), t0 + k * step); add(R, s * (1.0 if k % 2 else 0.8), t0 + k * step)
        # left hand
        if t0 >= bar * 2 or after:
            s = note(m2f(root - 12), bar * 1.1, 0.16 if not after else 0.22, 1.2)
            add(L, s, t0); add(R, s, t0)
        if t0 >= bar * 4 and not after:
            s = pad([m2f(n) for n in ch], bar + 0.3, 0.05 + 0.012 * (b - 4))
            add(L, s, t0); add(R, s, t0)
        if after:
            s = pad([m2f(n) for n in ch] + [m2f(ch[0] + 12)], bar + 0.4, 0.13)
            add(L, s, t0); add(R, s, t0)
            st = sum(note(m2f(n), 2.0, 0.12, 1.0) for n in ch + [ch[0] + 12, ch[1] + 12])
            add(L, st, t0); add(R, st, t0)
            sub = note(m2f(root - 24), bar, 0.35, 0.8)
            add(L, sub, t0); add(R, sub, t0)
            for q in range(4):  # soft kick each beat
                tk = np.arange(int(0.25 * SR)) / SR
                kick = 0.45 * np.sin(2 * np.pi * (50 + 90 * np.exp(-tk * 30)) * tk) * np.exp(-tk * 14)
                add(L, kick, t0 + q * bar / 4); add(R, kick, t0 + q * bar / 4)
        t0 += bar; b += 1
    # riser into the drop
    rl = bar * 1.0
    tr = np.arange(int(rl * SR)) / SR
    noise = np.random.default_rng(1).standard_normal(len(tr))
    noise = np.convolve(noise, np.ones(6) / 6, 'same')
    riser = 0.10 * (tr / rl) ** 2.5 * noise
    add(L, riser, drop - rl); add(R, riser, drop - rl)
    # reverb: convolve with decaying noise
    ir_t = np.arange(int(1.8 * SR)) / SR
    rng = np.random.default_rng(7)
    for ch_ in (L, R):
        ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t * 3.2) * 0.012
        ir[0] = 1.0
        wet = np.fft.irfft(np.fft.rfft(ch_, len(ch_) + len(ir)) * np.fft.rfft(ir, len(ch_) + len(ir)))[:len(ch_)]
        ch_[:] = wet
    n = int(total * SR)
    st = np.stack([L[:n], R[:n]], 1)
    fade = int(1.5 * SR)
    st[-fade:] *= np.linspace(1, 0, fade)[:, None]
    st /= np.abs(st).max() / 0.85
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == '__main__':
    main()
