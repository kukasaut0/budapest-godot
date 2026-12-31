"""The Parliament close up: the stairs on Kossuth tér with two lions, and the flag. The house itself is tools/hybrid/parliament_model.py with
photographs on it. Called by build_data.py after landmarks.py, in the inner city only.
Mapped: the gate in the fence, the 33 m flagpole. Guessed: the size of the stairs; their height is measured on a photograph. The lions have no likeness."""
import json, math
from pathlib import Path
import numpy as np, shapely
from shapely.geometry import Point, Polygon, box
AREA = box(-800, -1215, -600, -920)
A, OUT = np.array([-623.95, -1059.05]), np.array([.9935, .1140])      # middle of the entrance front, and the way out of it
ALONG = np.array([-OUT[1], OUT[0]]); GATE = Polygon([A+OUT*s+ALONG*t for s, t in ((-1, -9.6), (13.5, -9.6), (13.5, 9.6), (-1, 9.6))])
PALE, WARM, DARK, BRONZE = (.83, .79, .69), (.76, .71, .60), (.05, .055, .06), (.40, .40, .33)


def build(g):
    beam, drum, dome, ground, sink = (g[k] for k in ('beam', 'drum', 'dome', 'ground', 'props')); n0 = len(sink.v)
    x, z = -571., -1054.; y = ground(x, z); drum(x, z, y-.2, 1.6, 1.6, .7, WARM, 16); drum(x, z, y+.5, .22, .09, 32.5, (.86, .87, .87), 10); dome(x, z, y+33, .16, .2, (.72, .56, .20))      # the national flag, 33 m as mapped
    for k, col in enumerate(((.70, .13, .14), (.93, .93, .90), (.16, .40, .24))):
        for w in range(8): K = [(x+.12+u*.8, y+h, z+.35*math.sin(u*.9)*u/8) for u, h in ((w, 30.9-k*1.35), (w+1, 30.9-k*1.35), (w+1, 32.25-k*1.35), (w, 32.25-k*1.35))]; sink.quad(*K, col); sink.quad(K[0], K[3], K[2], K[1], col)
    # the entrance: s out from the front, t along it, h above the square
    y0 = min(ground(*(A+OUT*13)), ground(*A)); at = lambda s, t, h: np.array([A[0]+OUT[0]*s+ALONG[0]*t, y0+h, A[1]+OUT[1]*s+ALONG[1]*t]); up = (OUT[0], 0, OUT[1])
    def block(s0, s1, t0, t1, h0, h1, col): beam(at((s0+s1)/2, (t0+t1)/2, h0), at((s0+s1)/2, (t0+t1)/2, h1), t1-t0, s1-s0, col, up)
    STEPS, RISE, TREAD, PORCH = 24, .16, .34, 3.2; H = STEPS*RISE
    for k in range(STEPS): block(PORCH, PORCH+(STEPS-k)*TREAD, -7., 7., k*RISE-(.6 if k == 0 else 0), (k+1)*RISE, WARM if k % 2 else (.73, .68, .57))
    block(-.4, PORCH, -8.4, 8.4, -.6, H, WARM)
    for sd in (-1, 1):
        t0, t1 = sorted((sd*7., sd*9.2)); block(PORCH, PORCH+4.2, t0, t1, -.6, H+.9, PALE); block(PORCH+4.2, PORCH+7.6, t0, t1, -.6, 1.7, PALE); block(PORCH+4.1, PORCH+7.8, t0-.1, t1+.1, 1.7, 1.95, PALE); t = sd*8.1; f = PORCH+5.9; y = 1.95      # a lion lying on each side
        q = lambda s, v, h: at(f+s, t+v, y+h)
        def ball(c, r):      # rounded piece: centre and half sizes along s, t and h
            K = [[tuple(q(c[0]+r[0]*math.cos(u)*math.cos(v), c[1]+r[1]*math.sin(u)*math.cos(v), c[2]+r[2]*math.sin(v))) for u in np.linspace(0, 2*math.pi, 13)] for v in np.linspace(-math.pi/2, math.pi/2, 8)]
            for A0, A1 in zip(K, K[1:]):
                for w in range(12): sink.quad(A0[w], A0[w+1], A1[w+1], A1[w], BRONZE); sink.quad(A0[w], A1[w], A1[w+1], A0[w+1], BRONZE)
        for c, r in (((-.35, 0, .62), (1.3, .5, .55)), ((-1.2, 0, .6), (.62, .62, .6)), ((.62, 0, 1.05), (.55, .55, .85)), ((.72, 0, 1.75), (.6, .62, .62)), ((1.12, 0, 1.85), (.42, .38, .4)), ((1.45, 0, 1.72), (.24, .24, .2))): ball(c, r)
        for v in (-.36, .36): ball((1.15, v, .17), (.75, .17, .17)); ball((-.95, v*1.5, .25), (.6, .2, .25)); ball((.95, v*.75, 2.2), (.1, .12, .14))
        for s in (.3, PORCH-.3): block(s-.18, s+.18, sd*8.1-.18, sd*8.1+.18, H, H+1.1, PALE)
        a, b = sorted((sd*7.95, sd*8.25)); block(.3, PORCH-.3, a, b, H+.95, H+1.15, PALE)
    print('parliament: stairs, lions and flag, triangles', (len(sink.v)-n0)//3)
