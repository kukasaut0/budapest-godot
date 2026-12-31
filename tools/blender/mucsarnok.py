"""The Műcsarnok (Hall of Art) on Heroes' Square (Schickedanz and Herzog, 1895): blender -b --factory-startup -P tools/blender/mucsarnok.py [-- preview_folder]
x and z are the city's own, heights count from the square. The outline is the mapped one; brick, glazed ornament, gilded
capitals and the gold ground of the gable from photographs on Wikimedia Commons."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

BRICK, PALEB, BASE, COL, GILT, ROOF, TERRA, BLUE, IRONW = (.66, .40, .29), (.78, .63, .38), (.70, .67, .59), (.82, .76, .62), (.80, .60, .22), (.45, .50, .50), (.78, .56, .36), (.30, .42, .58), (.25, .30, .31)
STO = (.80, .72, .55)
BODY = [(1746.8, -1839.4), (1756.6, -1849.3), (1773.0, -1865.5), (1782.8, -1875.6), (1792.9, -1866.4), (1788.9, -1862.5), (1819.8, -1831.7), (1822.7, -1834.5), (1832.2, -1824.0), (1829.0, -1820.8),
        (1832.6, -1816.4), (1834.4, -1810.7), (1834.7, -1805.9), (1834.1, -1801.3), (1838.3, -1797.4), (1836.1, -1795.1), (1839.7, -1791.6), (1828.4, -1781.0), (1822.2, -1787.5), (1816.5, -1785.2),
        (1811.5, -1785.6), (1805.9, -1787.3), (1800.3, -1791.1), (1797.6, -1788.8), (1787.0, -1800.0), (1789.6, -1802.6), (1759.4, -1834.1), (1755.7, -1830.5)]
M, O = (1756.9, -1864.35), (-.705, -.709)
H = 12.0


def side(f, u0, u1, photo=False):
    """brick between glazed pilasters, round-headed windows, a frieze"""
    L = u1-u0
    if L < .3: return
    rect(f, u0, u1, 0, 2.4, BASE); rect(f, u0, u1, 2.4, H+(1.2 if photo else 0), BRICK)
    for k in range(3): slab(f, u0, u1, .1+k*.76, .1+k*.76+.66, 0, .12, BASE)
    if photo: cornice(f, u0, u1, 2.4, .3, False); return      # the storeys, friezes and cornice are the photograph's
    cornice(f, u0, u1, 2.4, .3, False); slab(f, u0, u1, 9.0, 9.25, 0, .15, STO); rect(f, u0, u1, 9.6, 11.0, TERRA, .03); cornice(f, u0, u1, H-.62, .8); slab(f, u0, u1, H, H+1.0, -.5, .1, BRICK); slab(f, u0, u1, H+1.0, H+1.2, -.6, .22, STO)
    for i in range(int(L/.7)): u = u0+.35+i*.7; slab(f, u-.16, u+.16, 10.1, 10.5, 0, .1, PALEB)
    if L < 2.6: return
    n = max(int(L/4.4+.5), 1); w = L/n
    for i in range(n):
        u = u0+w*(i+.5); arch(f, u, 3.6, 6.8, min(1.15, w*.27), IRONW, TERRA, .02)
    for i in range(n+1):
        u = min(max(u0+w*i, u0+.35), u1-.35); slab(f, u-.34, u+.34, 2.9, 8.9, 0, .2, PALEB); slab(f, u-.45, u+.45, 8.4, 9.0, 0, .32, STO)
        for y in np.arange(3.5, 8.2, .8): slab(f, u-.16, u+.16, y, y+.45, .2, .26, TERRA)


def portico():
    """six columns with gilded capitals, two more behind, the gilded mosaic in the gable"""
    f = frame(M, O, -11.6, 11.6); L = f.L
    slab(f, 0, L, 0, 2.6, -10.5, -1.8, BASE)
    for u0 in (0, L-3.0): slab(f, u0, u0+3.0, 0, 2.6, -1.8, .2, BASE); slab(f, u0-.1, u0+3.1, 2.6, 2.85, -1.8, .3, STO)
    for i in range(12): y = 2.6*(12-i)/12; slab(f, 3.0, L-3.0, 0, y, -1.8+i*.38, -1.42+i*.38, STO if i % 2 else BASE)
    us = [1.2+(L-2.4)*i/5 for i in range(6)]
    for u in us: column(f, u, -1.0, 2.85, 11.6, .55, COL, GILT)
    for u in (us[0], us[-1]): column(f, u, -5.5, 2.85, 11.6, .55, COL, GILT)
    rect(f, 0, L, 2.6, 13.6, BRICK, -10.4)
    quad(f(0, 11.6, -10.4), f(L, 11.6, -10.4), f(L, 11.6, 0), f(0, 11.6, 0), jit(PALEB, .02), (0, -1, 0))
    for u0, u1, e0, e1 in ((0, L, -1.8, -.2), (0, 1.8, -10.4, -1.8), (L-1.8, L, -10.4, -1.8)): slab(f, u0, u1, 11.6, 13.4, e0, e1, STO)
    cornice(f, -.4, L+.4, 13.4, .7)
    pediment(f, -.3, L+.3, 14.0, 19.4, -.1, -10.5, GILT, STO, ROOF)


def mucsarnok():
    for a, b in zip(BODY, BODY[1:]+BODY[:1]):
        f = F(a, b, BODY); side(f, 0, f.L, a in BODY[:3])
    portico(); roof([BODY], H-.1, ROOF)
    # the long glazed roof over the halls, hipped at both ends
    c = frame(M, O, -10, 10, -22); L = c.L
    for e0, e1, y0, y1 in ((0, -5, H, 17.0), (-52, -47, H, 17.0)):
        quad(c(0, y0, e0), c(L, y0, e0), c(L-5, y1, e1), c(5, y1, e1), jit(ROOF, .02), (c.o[0]*(1 if e0 == 0 else -1), .8, c.o[1]*(1 if e0 == 0 else -1)))
    for u0, u1, s in ((0, 5, -1), (L, L-5, 1)):
        quad(c(u0, H, 0), c(u0, H, -52), c(u1, 17.0, -47), c(u1, 17.0, -5), jit((.52, .58, .62), .02), (c.d[0]*s, .8, c.d[1]*s))
    quad(c(5, 17.0, -5), c(L-5, 17.0, -5), c(L-5, 17.0, -47), c(5, 17.0, -47), (.55, .62, .67), (0, 1, 0))
    for e in np.arange(-6, -47, -2.6): beam3(c(0, H+.05, e), c(5, 17.05, e), .12, .1, ROOF); beam3(c(L, H+.05, e), c(L-5, 17.05, e), .12, .1, ROOF)


def photograph():
    """the faces to the square go to the sheet (tools/hybrid/mucsarnok_flat.py): u along the front from its middle,
    the gable at s = -u, the portico's back wall at 30-u, the wings at -40-u"""
    import stone, sheets
    o = np.array(O)/np.linalg.norm(O); d = np.array((-o[1], o[0]))
    V_, C_ = stone.V[:], stone.C[:]; stone.V.clear(); stone.C.clear(); sheets.NAMES.append('front')
    for i, c in enumerate(C_):
        t = np.array(V_[3*i:3*i+3], float); n = np.cross(t[2]-t[0], t[1]-t[0]); ar = np.linalg.norm(n); n = n/max(ar, 1e-9)
        q = t[:, [0, 2]]-M; u = q@d; e = q@o; h = t[:, 1]; facing = ar > .02 and n[0]*o[0]+n[2]*o[1] > .9
        inside = np.abs(u).max() <= 12.3
        if facing and inside and e.min() > -.8 and h.min() >= 11.55: s = -u
        elif facing and inside and -10.45 < e.min() and e.max() < -10.3 and h.min() >= 2.55: s = 30-u
        elif facing and np.abs(u).min() >= 10.5 and -10.9 < e.min() and e.max() < -9.5 and h.min() >= 2.35 and h.max() <= H+1.25: s = -40-u
        else: stone.V.extend(V_[3*i:3*i+3]); stone.C.append(c); continue
        sheets.V.append(t); sheets.UV.append(list(zip(s, h))); sheets.K.append(0)
    sheets.save_panels('mucsarnok')


if __name__ == '__main__':
    mucsarnok()
    e = frame(M, O, 0, 1, 55).p(0, 0); e2 = frame(M, O, 0, 1, 25).p(-40, 0)
    photograph()
    save('mucsarnok_base', views=[((float(e[0]), float(e[1]), 9), (1756.9, -1864.35, 9)), ((float(e2[0]), float(e2[1]), 20), (1765, -1855, 7)), ((1880, -1900, 70), (1795, -1825, 6))], centre=(1795, -1830))
