# An original piece for the short film, made from sine waves:  trailer_music.py <seconds> <out.wav>
import sys, wave, numpy as np
R = 44100; T = float(sys.argv[1]); N = int(R * T); out = np.zeros((N + R * 4, 2)); rng = np.random.default_rng(7)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def add(at, sig, pan):
    i = int(at * R); sig = sig[:len(out) - i]
    out[i:i + len(sig)] += sig[:, None] * [np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)]
def pad(m, d):
    t = np.arange(int((d + 1.5) * R)) / R
    e = np.clip(t / 1.2, 0, 1) * np.clip((d + 1.5 - t) / 1.5, 0, 1)
    return e * sum(np.sin(2 * np.pi * hz(m) * h * (1 + .0015 * k) * t + k) / h ** 2 for h in (1, 2, 3) for k in (-1, 0, 1)) / 3
def bell(m):
    t = np.arange(int(2.5 * R)) / R
    return np.clip(t / .008, 0, 1) * sum(a * np.exp(-t * q) * np.sin(2 * np.pi * hz(m) * h * t) for h, a, q in ((1, 1, 2.2), (2.01, .35, 3.5), (3.02, .12, 5)))
chords = [(50, 57, 62, 66), (47, 54, 59, 62), (43, 50, 55, 59), (45, 52, 57, 61)]      # D, B minor, G, A
bar = 4.0; beat = bar / 8
for b in range(int(T / bar) + 1):
    c = chords[b % 4] if b * bar < T - 6 else chords[0]
    for m in c: add(b * bar, pad(m, bar) * .05, .3 + .4 * rng.random())
    add(b * bar, pad(c[0] - 12, bar) * .09, .5)
    if 1 <= b and b * bar < T - 5:
        for i, k in enumerate([1, 2, 3, 2, 3, 1, 2, 3]):
            if i % 2 == 0 or b >= 3: add(b * bar + i * beat, bell(c[k] + 12) * (.07 if i % 4 == 0 else .045), .25 + .5 * (i % 3) / 2)
for d, g in ((.173, .28), (.311, .22), (.523, .17), (.887, .11)):      # room
    k = int(d * R); out[k:] += out[:-k, ::-1] * g
out = out[:N]; fade = np.clip(np.arange(N) / (R * 1.0), 0, 1) * np.clip((N - np.arange(N)) / (R * 3.0), 0, 1)
out *= fade[:, None] * .8 / np.abs(out).max()
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((out * 32767).astype('<i2').tobytes()); w.close()
