"""All sounds of the city, made by code (no recordings) -> city/sounds/*.wav, 32 kHz mono, and sounds.json with what loops. usage: sounds.py [names]
Beds are shaped noise that closes on itself (made in the frequency domain, so a loop has no seam); bells, birds, voices and steps are put together from partials."""
import json, sys, wave
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve, lfilter
R = 32000; OUT = Path(__file__).resolve().parents[2]/'city'/'sounds'; TAU = 2*np.pi
rng = np.random.default_rng(11)


def noise(T, shape):      # shape(f) = loudness over frequency; the result closes on itself
    n = int(T*R); f = np.fft.rfftfreq(n, 1/R); a = shape(np.maximum(f, 1.))*np.exp(1j*rng.uniform(0, TAU, len(f))); a[0] = 0; x = np.fft.irfft(a, n); return x/np.std(x)
def band(lo, hi, s=.35): return lambda f: np.exp(-.5*(np.maximum(np.log(lo/f), 0)/s)**2-.5*(np.maximum(np.log(f/hi), 0)/s)**2)/np.sqrt(f)
def slow(T, rate, lo, hi, p=1.):      # a slow wandering between lo and hi, closed as well
    n = int(T*R); k = np.fft.rfftfreq(n, 1/R); x = np.fft.irfft(np.exp(-(k/rate)**2)*np.exp(1j*rng.uniform(0, TAU, len(k)))*(k > 0), n); x = (x-x.min())/(x.max()-x.min()); return lo+(hi-lo)*x**p
def put(x, y, t):      # adds y at second t, what runs over the end comes in at the start
    i = (np.arange(len(y))+int(t*R)) % len(x); np.add.at(x, i, y)
def env(n, a, d): t = np.arange(n)/R; return np.minimum(t/a, 1)*np.exp(-np.maximum(t-a, 0)/d)
def tone(f, amp=1., ph=0.): return amp*np.sin(TAU*np.cumsum(np.asarray(f))/R+ph)
def formant(x, F, B):
    y = np.zeros_like(x)
    for f, b in zip(F, B): r = np.exp(-np.pi*b/R); y += lfilter([1-r], [1, -2*r*np.cos(TAU*f/R), r*r], x)
    return y


# ---------------------------------------------------------------- beds
def hum(): T = 14; return noise(T, lambda f: 1/(1+(f/95)**2)**.62*(f > 28))*slow(T, .25, .75, 1.)+.10*noise(T, band(500, 1400))*slow(T, .4, .3, 1.)
def wind(): T = 14; return noise(T, band(90, 240))*slow(T, .3, .25, 1.)+.55*noise(T, band(320, 620, .25))*slow(T, .35, .05, 1., 2)
def leaves(): T = 11; return noise(T, band(2200, 6200, .4))*slow(T, .5, .12, 1., 1.6)*(.7+.3*np.abs(noise(T, band(9, 22))))
def rain():
    T = 9; x = noise(T, band(900, 7000, .6))*.8+.35*noise(T, band(180, 700))
    for _ in range(1500): f = rng.uniform(1500, 6500); n = int(R*.012); put(x, env(n, .0006, .0028)*tone(np.full(n, f), rng.uniform(.3, 2.2)), rng.uniform(0, T))
    return x
def river():
    T = 13; x = .5*noise(T, band(180, 900))*slow(T, .7, .25, 1., 1.5)+.18*noise(T, band(1200, 3800))*slow(T, 1.1, .1, 1., 2)
    for _ in range(260):      # bubbles and slaps at the quay
        f = rng.uniform(320, 1100); n = int(R*rng.uniform(.03, .09)); put(x, env(n, .004, .018)*tone(f*(1+.6*np.linspace(0, 1, n)), rng.uniform(.1, .7)), rng.uniform(0, T))
    return x
def fountain(): T = 8; return noise(T, band(700, 5200, .5))*slow(T, 2.5, .75, 1.)+.5*noise(T, band(250, 700))*slow(T, 2., .5, 1.)
def crickets():
    T = 10; x = np.zeros(T*R)
    for k in range(9):
        f = rng.uniform(3900, 5100); rep = T/round(T/rng.uniform(.42, .95)); a = rng.uniform(.25, 1)
        for t in np.arange(rng.uniform(0, rep), T, rep):
            for j in range(3): n = int(.017*R); put(x, a*np.sin(np.pi*np.arange(n)/n)**2*tone(np.full(n, f*(1-.02*j))), t+j*.028)
    return x
def crowd():      # many voices at once, no words: pulses of a throat through changing vowels
    T = 12; x = np.zeros(T*R); V = [(730, 1090, 2440), (530, 1840, 2480), (270, 2290, 3010), (570, 840, 2410), (300, 870, 2240), (660, 1720, 2410), (440, 1020, 2240)]
    for k in range(30):
        f0 = rng.choice([rng.uniform(95, 140), rng.uniform(170, 240)]); t = rng.uniform(0, 1.5); far = rng.uniform(.25, 1)
        while t < T:
            for _ in range(rng.integers(4, 14)):
                n = int(R*rng.uniform(.09, .24)); g = np.linspace(rng.uniform(.95, 1.12), rng.uniform(.85, 1.), n)*f0; p = np.cumsum(g)/R; s = np.diff(np.floor(p), prepend=0)+.012*rng.standard_normal(n); y = formant(s, V[rng.integers(7)], (80, 110, 160)); put(x, far*y*np.sin(np.pi*np.arange(n)/n)**.6, t); t += n/R*rng.uniform(.9, 1.15)
                if rng.random() < .35: n = int(R*rng.uniform(.03, .08)); put(x, far*.03*rng.standard_normal(n)*np.hanning(n), t)
            t += rng.uniform(.3, 1.8)
    n = int(.7*R); echo = np.exp(-np.arange(n)/R/.16)*rng.standard_normal(n); echo[0] = 14; y = fftconvolve(np.concatenate([x[-n:], x]), echo)[n:n+len(x)]; return lfilter([.35], [1, -.65], y)


# ---------------------------------------------------------------- wheels
def car(): T = 6; return noise(T, band(420, 1700, .55))*slow(T, 2., .85, 1.)+.55*noise(T, band(60, 170))+sum(.16/k*tone(np.full(T*R, 62.*k)) for k in range(1, 7))
def bus():
    T = 6; f = np.full(T*R, 31.); x = sum(a*tone(f*k, ph=k) for k, a in ((1, .5), (2, 1.), (3, .45), (4, .7), (6, .4), (8, .25), (10, .15))); return .55*x*(1+.15*noise(T, band(4, 9)))+.6*noise(T, band(300, 1500, .5))+.5*noise(T, band(70, 200))
def tram():
    T = 8; x = noise(T, band(90, 420, .4))*slow(T, 2.2, .7, 1.)+.40*noise(T, band(700, 2300, .4))*slow(T, 3., .5, 1.); w = 1+.004*(slow(T, .8, -1, 1)); w /= np.mean(w)
    x += .30*tone(388*w)+.16*tone(776*w)+.09*tone(1164*w)+.05*tone(2328*w); return x      # the gears sing over the rolling steel
def train():
    T = 8; x = noise(T, band(55, 330, .4))+.35*noise(T, band(600, 1900, .4))
    for t in np.arange(0, T, 1.6):      # two axles over a rail joint, twice
        for d in (0, .13, .52, .65): n = int(.12*R); put(x, 3.*env(n, .002, .022)*noise(.12, band(110, 700)), t+d)
    return x
def metro(): T = 8; return noise(T, band(45, 180, .4))*slow(T, 1., .6, 1.)+.3*noise(T, band(400, 900, .3))+.12*tone(np.full(T*R, 510.))
def boat(): T = 6; f = np.full(T*R, 23.); return sum(a*tone(f*k, ph=k*k) for k, a in ((1, .4), (2, 1.), (3, .8), (4, .5), (5, .5), (7, .3), (9, .2)))*.5+.5*noise(T, band(120, 520))
def gong():      # the bell of a tram: two quick strokes
    x = np.zeros(int(1.5*R))
    for t0, a in ((0, 1.), (.19, .85)):
        n = len(x)-int(t0*R); y = sum(b*env(n, .001, d)*tone(np.full(n, f)) for f, b, d in ((1120, 1., .34), (1131, .6, .30), (2480, .7, .20), (3960, .45, .12), (5630, .25, .07))); x[-n:] += a*y
    return x
def horn(): n = int(.55*R); return (tone(np.full(n, 415.))+tone(np.full(n, 523.))+.5*tone(np.full(n, 830.))+.4*tone(np.full(n, 1046.)))*np.minimum(1, np.minimum(np.arange(n), np.arange(n)[::-1])/(.02*R))


# ---------------------------------------------------------------- bells: hum, prime, minor third, fifth, octave and the upper partials of a church bell
def bell(f, T):
    n = int(T*R); k = 196./f
    P = ((.5, .55, 1.), (.503, .25, .9), (1., .60, .55), (1.003, .3, .5), (1.2, .85, .42), (1.203, .4, .38), (1.5, .28, .25), (2., 1., .30), (2.006, .5, .27), (2.51, .35, .16), (2.67, .30, .14), (3.01, .45, .13), (4.17, .32, .08), (5.43, .22, .055), (6.8, .14, .04), (8.2, .08, .03))
    x = sum(a*env(n, .002, T*.42*d)*tone(np.full(n, f*r), ph=r*9) for r, a, d in P); m = int(.03*R); x[:m] += .8*env(m, .0008, .006)*noise(.03, band(900, 4200))[:m]; return x*np.minimum(1, np.arange(n)[::-1]/(.2*R))


# ---------------------------------------------------------------- birds
def whistle(points, T, amp=1., harm=.08):      # points: (share of the time, Hz)
    n = int(T*R); t = np.linspace(0, 1, n); f = np.interp(t, *zip(*points)); return amp*np.sin(np.pi*t)**.5*(tone(f)+harm*tone(2*f))
def song(parts): L = [np.zeros(1)]; [L.append(p if isinstance(p, np.ndarray) else np.zeros(int(p*R))) for p in parts]; return np.concatenate(L)
def blackbird(i):
    P = []
    for _ in range(rng.integers(3, 6)): f = rng.uniform(1700, 2700); P += [whistle([(0, f), (.4, f*rng.uniform(.85, 1.2)), (1, f*rng.uniform(.8, 1.25))], rng.uniform(.11, .30)), rng.uniform(.015, .07)]
    for _ in range(rng.integers(3, 8)): f = rng.uniform(4200, 6800); P += [whistle([(0, f), (.5, f*1.2), (1, f*.8)], rng.uniform(.025, .06), .35), .012]
    return song(P)
def tit(i): a, b = 4900*rng.uniform(.95, 1.05), 3700*rng.uniform(.95, 1.05); return song([whistle([(0, a), (1, a)], .11), .03, whistle([(0, b), (1, b*.98)], .15), .05]*rng.integers(3, 6))
def sparrow(i): return song(sum(([whistle([(0, 3300*k), (.35, 5200*k), (1, 3000*k)], rng.uniform(.07, .12), rng.uniform(.5, 1), .3), rng.uniform(.08, .4)] for k in rng.uniform(.85, 1.15, rng.integers(3, 9))), []))
def dove(i): return song([whistle([(0, 410), (.3, 470), (1, 430)], .26, .7, .15), .10, whistle([(0, 440), (.3, 520), (1, 470)], .52, 1., .15), .12, whistle([(0, 430), (1, 400)], .24, .7, .15), .55]*rng.integers(2, 4))      # collared dove: three notes, the middle one long
def pigeon(i):
    n = int(1.1*R); t = np.arange(n)/R; f = 330+60*np.sin(np.pi*t/1.1); return np.sin(np.pi*t/1.1)**.7*(tone(f)+.3*tone(2*f))*(.55+.45*np.sin(TAU*24*t))
def swift(i): n = int(.9*R); t = np.linspace(0, 1, n); f = 5400+700*np.sin(np.pi*t)-500*t; return np.sin(np.pi*t)**.6*tone(f+260*np.sin(TAU*85*t*.9))*(1+.06*rng.standard_normal(n))
def rook(i):
    P = []
    for _ in range(rng.integers(2, 5)): n = int(R*rng.uniform(.28, .42)); t = np.linspace(0, 1, n); s = np.diff(np.floor(np.cumsum(np.full(n, 1.)*(210-40*t))/R), prepend=0)+.10*rng.standard_normal(n); P += [formant(s, (1100, 1650, 2700), (160, 220, 300))*np.sin(np.pi*t)**.5*6, rng.uniform(.15, .5)]
    return song(P)
def step(kind):
    n = int(.26*R); q = dict(stone=(band(350, 2600, .5), .018, .5), grass=(band(700, 5200, .6), .05, .25), gravel=(band(1300, 7000, .5), .06, .3), snow=(band(900, 4200, .4), .075, .2))[kind]; x = np.zeros(n)
    for t0, a in ((0, 1.), (.085+rng.uniform(-.01, .01), .6)):
        m = n-int(t0*R); y = noise(m/R, q[0])[:m]*env(m, .003, q[1]); y = y*(1 if kind in ('stone', 'grass') else np.abs(np.repeat(rng.standard_normal(m//90+1), 90)[:m])); th = tone(np.full(m, 95.))*env(m, .002, .02)*q[2]*3; x[-m:] += a*(y+th)
    return x


LOOPS = dict(hum=hum, wind=wind, leaves=leaves, rain=rain, river=river, fountain=fountain, crickets=crickets, crowd=crowd, car=car, bus=bus, tram=tram, train=train, metro=metro, boat=boat)
ONCE = {'gong': gong, 'horn': horn, 'bell_g': lambda: bell(196., 13), 'bell_c': lambda: bell(262., 10), 'bell_e': lambda: bell(330., 8), 'bell_a': lambda: bell(440., 6.5), 'bell_d': lambda: bell(587., 5)}
for k, v in dict(blackbird=(blackbird, 5), tit=(tit, 3), sparrow=(sparrow, 5), dove=(dove, 2), pigeon=(pigeon, 2), swift=(swift, 3), rook=(rook, 3)).items():
    for i in range(v[1]): ONCE[f'{k}{i}'] = lambda f=v[0], i=i: f(i)
for k in ('stone', 'grass', 'gravel', 'snow'):
    for i in range(4): ONCE[f'step_{k}{i}'] = lambda k=k: step(k)


def points():      # churches with a tower, by the size of the building; fountains
    import blocks; from shapely.geometry import Polygon
    J = lambda n: json.loads((blocks.MAP/f'{n}.json').read_text())['elements']; B = {}; F = []
    for e in J('b'):
        t = e.get('tags') or {}; g = [blocks.proj(p['lat'], p['lon']) for p in e.get('geometry') or [] if p]
        if len(g) < 4: continue
        if t.get('religion', 'christian') != 'christian' or not (t.get('amenity') == 'place_of_worship' or t.get('building') in ('church', 'cathedral', 'basilica')) or t.get('building') in ('chapel', 'house', 'apartments', 'residential'): continue
        P = Polygon(g).buffer(0); c = P.centroid; a = P.area
        if a < 170: continue
        k = 0 if a > 2600 else 1 if a > 1300 else 2 if a > 750 else 3 if a > 380 else 4; top = float(str(t.get('height', 0)).split()[0].replace('m', '') or 0) if str(t.get('height', '0'))[0].isdigit() else 0; B[e['id']] = [round(c.x, 1), round(c.y, 1), round(max(top*.55, (44, 32, 26, 20, 13)[k])), k]
    for n in ('a', 'f', 'u'):
        for e in J(n):
            t = e.get('tags') or {}
            if t.get('amenity') != 'fountain': continue
            g = [blocks.proj(e['lat'], e['lon'])] if e['type'] == 'node' and 'lat' in e else [blocks.proj(p['lat'], p['lon']) for p in e.get('geometry') or [] if p]
            if g: F.append([round(float(v), 1) for v in np.mean(g, 0)])
    return dict(bells=list(B.values()), fountains=[list(v) for v in sorted({tuple(f) for f in F})])


def main(names):
    OUT.mkdir(parents=True, exist_ok=True); size = 0
    for i, (n, f) in enumerate({**LOOPS, **ONCE}.items()):
        globals()['rng'] = np.random.default_rng(1000+i)
        if names and n not in names: continue
        x = np.asarray(f(), float); x -= x.mean(); x = x/np.sqrt(np.mean(x**2))*.11 if n in LOOPS else x/np.abs(x).max()*.8; x = np.tanh(x*1.05) if n in LOOPS else x*.8
        with wave.open(str(OUT/f'{n}.wav'), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x*32000).astype('<i2').tobytes())
        size += len(x)*2
    (OUT/'.gdignore').write_text(''); [f.unlink() for f in OUT.glob('*.wav.import')]      # read as files, not as project resources
    P = points(); (OUT/'sounds.json').write_text(json.dumps(dict(loops=list(LOOPS), once=list(ONCE), points=P))); print('bells', len(P['bells']), 'fountains', len(P['fountains'])); print('sounds', len(LOOPS)+len(ONCE), f'{size/1e6:.1f} MB')
if __name__ == '__main__': main(sys.argv[1:])
