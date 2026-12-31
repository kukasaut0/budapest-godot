"""The Walter Rózsi villa, Bajza utca 10 (1936): blender -b --factory-startup -P tools/blender/walter.py [-- preview_folder]
x and z are the city's own, heights count from the street. White modern house: ribbon windows and the tall stair window
with its rounded corner to the street; on the garden side the house stands on round posts, with an outside stair, a
terrace with glass rails and the set-back top floor under a striped awning."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
from classic import *

WHITE, WHITE2, DARK = (.88, .87, .84), (.78, .77, .74), (.15, .16, .17)
RAIL, GLASSR, BLUE, STONE = (.10, .10, .11), (.55, .66, .70), (.12, .22, .50), (.62, .60, .55)
A, B, C, D = (1567.0, -1135.5), (1574.2, -1124.5), (1562.5, -1118.5), (1555.3, -1127.8)
OUT = [A, B, C, D]


def mirror(f):
    """u runs from the other end of the wall, as the photos show it"""
    f.a, f.d = f.p(f.L), -f.d


def ribbon(f, u0, u1, y0, y1, n, e=0.):
    rect(f, u0-.08, u1+.08, y0-.08, y1+.08, DARK, e+.03); rect(f, u0, u1, y0, y1, GLASS, e+.05)
    for i in range(n+1): u = u0+(u1-u0)*i/n; slab(f, u-.04, u+.04, y0, y1, e+.04, e+.09, DARK)
    slab(f, u0-.15, u1+.15, y0-.16, y0-.08, e, e+.14, WHITE2)


def street(f):
    rect(f, 0, f.L, 0, 11.6, WHITE)
    ribbon(f, .9, 5.9, 4.7, 6.3, 5); ribbon(f, .9, 5.9, 8.4, 10.0, 5); ribbon(f, .9, 5.9, .9, 3.1, 3)
    # the stair window, three lights wide and four panes high, under a rounded hood
    ribbon(f, 6.9, 10.3, 3.7, 10.9, 3)
    for k in range(1, 4): y = 3.7+k*1.8; slab(f, 6.9, 10.3, y-.04, y+.04, .08, .1, DARK)
    slab(f, 6.3, 11.0, 11.05, 11.6, 0, .35, WHITE)
    for u in (6.45, 10.85): lathe(tuple(float(v) for v in f.p(u, .1)), [(.28, 3.3), (.28, 11.3), (0, 11.31)], 12, WHITE)
    rect(f, 7.2, 10.0, .2, 2.7, DARK, .04); ribbon(f, 7.35, 9.85, .35, 2.5, 4, .03)
    slab(f, 6.7, 10.5, 2.95, 3.12, 0, 1.2, WHITE2)
    for k in range(3): slab(f, 7.0, 10.2, 0, .45-k*.15, 0, .5+k*.4, STONE)


def garden(f):
    L = f.L
    rect(f, 0, L, 0, 3.0, WHITE2, -2.0); ribbon(f, 4.2, 6.6, 1.7, 2.4, 4, -2.0)
    for u in (.4, L*.33, L*.62, L-.4): column(f, u, -.2, 0, 3.0, .17, WHITE, WHITE)
    quad(f(0, 3.0, 0), f(L, 3.0, 0), f(L, 3.0, -2), f(0, 3.0, -2), WHITE2, (0, -1, 0))
    rect(f, 0, L, 3.0, 7.4, WHITE)
    ribbon(f, .9, 4.6, 4.5, 6.5, 2); ribbon(f, 5.4, 11.2, 4.5, 6.5, 4); ribbon(f, 12.0, L-.6, 3.6, 6.0, 1)
    slab(f, 0, L, 7.4, 7.55, -2.2, .1, WHITE2)
    slab(f, .1, L-2.2, 7.65, 8.45, .02, .06, GLASSR)
    slab(f, .1, L-2.2, 8.5, 8.57, 0, .08, RAIL)
    for i in range(8): u = .1+(L-2.35)*i/7; slab(f, u, u+.05, 7.55, 8.5, .06, .09, RAIL)
    rect(f, 0, L, 7.55, 11.0, WHITE, -2.2)
    ribbon(f, 1.3, 4.6, 7.7, 10.0, 4, -2.2); ribbon(f, 5.6, 10.8, 7.7, 10.0, 6, -2.2); ribbon(f, 11.5, L-.5, 7.6, 10.0, 2, -2.2)
    for i in range(36):      # the striped awning
        u = .8+i*.28
        quad(f(u, 10.65, -2.15), f(u+.28, 10.65, -2.15), f(u+.28, 10.15, -.9), f(u, 10.15, -.9), BLUE if i % 2 else WHITE, (f.o[0], 2, f.o[1]))
    slab(f, 0, L, 11.0, 11.6, -.35, 0, WHITE); slab(f, 0, L, 10.95, 11.0, -2.2, 0, WHITE2)
    # the outside stair: up from the lawn, a landing, and back to the door on the first floor
    for (u0, y0), (u1, y1) in (((L-.8, 0.), (L-4.8, 2.2)), ((L-4.8, 2.2), (L-3.6, 2.2)), ((L-3.6, 2.2), (L-.9, 3.6))):
        beam3(f(u0, y0, 1.0), f(u1, y1, 1.0), 1.0, .35, WHITE)
        beam3(f(u0, y0+1.0, 1.5), f(u1, y1+1.0, 1.5), .06, .06, RAIL)
        for k in range(6): t = k/5; u, y = u0+(u1-u0)*t, y0+(y1-y0)*t; slab(f, u-.02, u+.02, y, y+1.0, 1.47, 1.53, RAIL)
    column(f, L-4.6, 1.0, 0, 2.1, .1, WHITE, WHITE)


def side(f):
    rect(f, 0, f.L, 0, 11.6, WHITE)
    n = 3
    for i in range(n):
        u = f.L*(i+.5)/n
        for y in (1.1, 4.8, 8.4): ribbon(f, u-1.2, u+1.2, y, y+1.4, 3)


def walter():
    for (p, q), draw in zip(((A, B), (B, C), (C, D), (D, A)), (street, side, garden, side)):
        f = F(p, q, OUT)
        if draw != side: mirror(f)
        draw(f)
        slab(f, 0, f.L, 11.6, 11.75, -.3, .06, WHITE2)
    f = F(A, B, OUT); mirror(f)
    roof([[tuple(f.p(u, e)) for u, e in ((0, -.1), (f.L, -.1), (f.L, -11.6), (0, -11.6))]], 11.25, STONE)
    # the pavilion of the roof stair, rounded at its northern end
    box_ = [tuple(f.p(u, e)) for u, e in ((5.6, -.8), (10.4, -.8), (10.4, -4.6), (5.6, -4.6))]
    for p, q in zip(box_, box_[1:]+box_[:1]):
        g = F(p, q, box_); rect(g, 0, g.L, 11.2, 13.9, WHITE, 0); slab(g, -.1, g.L+.1, 13.9, 14.05, -.1, .12, WHITE2)
    lathe(tuple(float(v) for v in f.p(10.4, -2.7)), [(1.9, 11.2), (1.9, 14.0), (0, 14.02)], 16, WHITE)
    rect(f, 6.2, 8.6, 12.4, 13.3, DARK, -.75)
    roof([box_], 13.9, STONE)


if __name__ == '__main__':
    walter()
    save('walter', views=[((1602, -1142, 7), (1569, -1129, 6)), ((1530, -1110, 9), (1560, -1123, 5)), ((1590, -1112, 25), (1565, -1127, 7))], centre=(1565, -1127))
