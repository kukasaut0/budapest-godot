"""The Ministry of Agriculture's front from one photograph taken from the Parliament, 30 pixels a metre, p southwards from the middle.
Bare trees cross the wings, so a wing bay is the median of the repeated ones; the middle's left half is mirrored onto its right."""
import numpy as np
from PIL import Image
import atlas
D = atlas.photos('agrar'); S, TOPH, U = 30, 28.0, 64.5
a = np.array(Image.open(D/'front.jpg').convert('RGB'))
s = a.astype(int); sky = (s[..., 2] > s[..., 0]+28) & (s[..., 2] > 130); a[sky] = (176, 168, 150)

def flat(p0, p1, x_at, x_per_m, y_per_m):
    """the photograph's stretch p0..p1 as the sheet has it: x = x_at+x_per_m*p, the main cornice (19 m) on row 1850"""
    w, h = int(round((p1-p0)*S)), int(TOPH*S)
    x = x_at+x_per_m*(p0+(np.arange(w)+.5)/S); y = 1850+(19-(TOPH-(np.arange(h)+.5)/S))*y_per_m
    return a[np.clip(y.astype(int), 0, a.shape[0]-1)[:, None], np.clip(x.astype(int), 0, a.shape[1]-1)[None, :]]

sheet = flat(-U, U, 1900, 23.9, 22.9)
# the wings' bay, built of clean parts: for each storey the window least crossed by twigs, and an arch of the middle
def cell(c, y0, y1): return a[y0:y1, int(round(c))-34:int(round(c))+35].astype(float)
def cleanest(y0, y1):
    at = [1028+68.6*(k+.5) for k in range(-6, 4)]+[2720+68.6*k for k in range(8)]
    def fit(c, to): return min((np.abs(cell(c+d, y0, y1)-to).mean(), c+d) for d in range(-10, 11))[1]
    med = cell(at[6], y0, y1)
    for _ in range(2): at = [fit(c, med) for c in at]; med = np.median([cell(c, y0, y1) for c in at], 0)
    return cell(min(at, key=lambda c: np.abs(cell(c, y0, y1)-med).mean()), y0, y1).astype(np.uint8)
def scaled(img, w, h): return np.array(Image.fromarray(img).resize((w, h), Image.LANCZOS))
H = int(TOPH*S); W = (53.0-25.1)/5; w = int(round(W*S)); row = lambda y: int(round((TOPH-(19-(y-1850)/22.9))*S))
half = flat(-25.1, 0, 1934, 24.3, 24.8)
clean = np.zeros((H, w, 3), np.uint8)
clean[:row(1708)] = sheet[:row(1708), int((U-37)*S):int((U-37)*S)+w]      # the roof
mirror = lambda a: np.concatenate([a, a[:, ::-1]], 1)      # hide what only one side of a window has
win = scaled(mirror(cleanest(1708, 1854)[:, :35]), w//2, row(1854)-row(1708))      # the attic storey is above the trees
clean[row(1708):row(1854), :w//2] = win; clean[row(1708):row(1854), w//2:w//2*2] = win; clean[row(1708):row(1854), w//2*2:] = win[:, -1:]
# the two storeys below: the window between two of the middle's columns, out of the trees' reach
c = int((25.1-4.8)*S); n = w//4; y0, y1 = int((TOPH-17.7)*S), int((TOPH-10.3)*S)
win = half[y0:y1, c-n:c+n]
band = np.concatenate([win, win, win[:, -1:].repeat(w-4*n, 1)], 1)
top, bottom = row(1854), row(2078)
clean[top:bottom] = scaled(band, w, bottom-top)
c = int((25.1-4.8)*S); n = int(2.4*S); arch = mirror(half[row(2078):, c:c+n][:, ::-1])      # its left side has a lamp's shadow
pad = w-arch.shape[1]; clean[row(2078):] = np.pad(arch, ((0, 0), (pad//2, pad-pad//2), (0, 0)), 'edge')
for x in range(sheet.shape[1]):
    p = -U+(x+.5)/S
    if 25.1 <= abs(p) < 53.8: sheet[:, x] = clean[:, int((abs(p)-25.1) % W*S) % w]
# the end pavilions are twins of the middle's own two, a little wider
pav = scaled(half[:, :int(8.6*S)], int(10*S), H)
x0 = int((U-63.8)*S); x1 = sheet.shape[1]-x0-pav.shape[1]
sheet[:, x0:x0+pav.shape[1]] = pav; sheet[:, x1:x1+pav.shape[1]] = pav[:, ::-1]
sheet[:, :x0] = sheet[:, x0:x0+1]; sheet[:, x1+pav.shape[1]:] = sheet[:, x1+pav.shape[1]-1:x1+pav.shape[1]]
x = int((U-25.1)*S)
sheet[:, x:x+half.shape[1]] = half; sheet[:, x+half.shape[1]:x+2*half.shape[1]] = half[:, ::-1]
Image.fromarray((sheet*.82).astype(np.uint8)).save(D/'front_flat.png')
