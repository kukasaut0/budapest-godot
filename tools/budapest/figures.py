"""People in bronze and stone: statues with a pose, made of rings. All lengths of a pose are shares of the height h; its axes: s = the figure's own left, u = up, f = forward.
man(k, p, h, way, col, ...) stands at the world point p and looks along way (x, z); hands and feet are given as places, elbows and knees follow."""
import math
import numpy as np

BRONZE, GREEN, IRONY = (.17, .185, .17), (.24, .31, .275), (.13, .14, .15)
UP = np.array((0., 1., 0.))


def unit(v): n = np.linalg.norm(v); return v/n if n > 1e-9 else np.array((0., 1., 0.))
def loft(k, R, col, n=8, ends=True):      # a skin over rings (centre, half axis, other half axis)
    A = np.arange(n)*2*math.pi/n; C = [[tuple(c+a*math.cos(t)+b*math.sin(t)) for t in A] for c, a, b in R]
    for p, q in zip(C, C[1:]):
        for i in range(n): k.quad(p[i], p[(i+1) % n], q[(i+1) % n], q[i], col)
    if ends:
        for q in (C[0], C[-1]): [k.tri(q[0], q[j], q[j+1], col) for j in range(1, n-1)]
def limb(k, P, r, col, n=6, flat=1.):      # a round body along points, one radius for each
    P = [np.array(p, float) for p in P]; D = [unit(P[min(i+1, len(P)-1)]-P[max(i-1, 0)]) for i in range(len(P))]; a = np.cross(D[0], UP); a = unit(a) if np.linalg.norm(a) > .05 else np.array((1., 0., 0.)); R = []
    for p, d, q in zip(P, D, r): a = unit(a-d*(a @ d)); R.append((p, a*q, np.cross(d, a)*q*flat))
    loft(k, R, col, n)
def ball(k, c, r, col, n=8, tall=1.): c = np.array(c, float); loft(k, [(c+UP*r*tall*math.sin(t), np.array((r*math.cos(t), 0, 0)), np.array((0, 0, r*math.cos(t)))) for t in np.linspace(-1.5, 1.5, 6)], col, n)
def joint(a, b, l1, l2, way):      # elbow or knee between a and b, on the side of way
    v = b-a; d = min(np.linalg.norm(v), (l1+l2)*.999); u = unit(v); x = (l1*l1-l2*l2+d*d)/(2*d) if d > 1e-6 else 0; w = way-u*(way @ u); return a+u*x+unit(w)*math.sqrt(max(l1*l1-x*x, 0)), a+u*d
def cloth(k, at, m, n, col):      # at(i, j) in 0..1 gives a point; a sheet in folds
    P = [[tuple(at(i/m, j/n)) for j in range(n+1)] for i in range(m+1)]
    for i in range(m):
        for j in range(n): c = tuple(q*(.97 if (i+j) % 2 else 1.03) for q in col); k.tri(P[i][j], P[i+1][j], P[i+1][j+1], c); k.tri(P[i][j], P[i+1][j+1], P[i][j+1], c)


def axes(way): w = np.array(way, float); w /= np.hypot(*w); return np.array((w[1], 0., -w[0])), np.array((w[0], 0., w[1]))
def place(p, h, way):      # from a pose to the world
    S, F = axes(way); p = np.array(p, float); return lambda s, u, f: p+h*(S*s+UP*u+F*f)
def man(k, p, h, way, col, lh=(.155, .47, .03), rh=(-.155, .47, .03), lf=(.055, 0, 0), rf=(-.055, 0, 0), hip=(0, .5, 0), lean=(0, 0), twist=0., coat=.41, flare=0., legs=None, hat=None, head=None, bulk=1., n=8, elbows=None, bare=False):
    """coat: height of its hem (None: only trousers); twist: turn of the shoulders to the left, in radians; bulk: thicker body and clothes; elbows: direction (s, u, f) they point to"""
    S, F = axes(way); T = place(p, h, way); H = T(*hip); A = unit(S*lean[0]+UP+F*lean[1]); Q = unit(S*math.cos(twist)+F*math.sin(twist)); Q = unit(Q-A*(Q @ A)); W = np.cross(Q, A); legs = legs or tuple(c*.9 for c in col); b = bulk*h; L = .235*h
    J = {}
    for m, g in ((1, lf), (-1, rf)):      # legs and feet
        a = H+S*m*.05*h; q, e = joint(a, T(g[0], g[1]+.045, g[2]), .24*h, .235*h, F+S*m*.12); J[m] = q
        limb(k, [a+UP*.01*h, (a+q)/2, q, (q*2+e)/3, e-UP*.01*h], [.066*b, .056*b, .044*b, .042*b, .033*b], legs); limb(k, [e-F*.035*h-UP*.012*h, e+F*.03*h-UP*.015*h, e+F*.1*h-UP*.03*h], [.026*b, .031*b, .017*b], tuple(c*.8 for c in col))
    side = lambda t: unit(S*(1-min(max(t, 0), 1))+Q*min(max(t, 0), 1)); X = lambda t, w, d: (H+A*L*t, side(t)*w*b, np.cross(side(t), A)*d*b)
    loft(k, [X(-.32, .07, .058), X(0, .094, .076), X(.42, .082, .064), X(.85, .106, .078), X(1.12, .114, .068), X(1.3, .084, .05), X(1.42, .042, .04)], col, n); limb(k, [H+A*L*1.36, H+A*L*1.66], [.036*b, .034*b], col)
    if coat is not None:
        M = (J[1]+J[-1])/2; z = max((hip[1]-coat)/.24, .05); c = H+(M-H)*z; loft(k, [X(.45, .09, .072), X(.02, .104, .086), ((H+c)/2, S*(.112+flare*.5)*b, F*(.092+flare*.5)*b), (c, S*(.12+flare)*b, F*(.1+flare)*b)], col, n, False)
    for m, g in ((1, lh), (-1, rh)):      # arms
        a = H+A*L*1.17+Q*m*.108*b; e = np.array(elbows if elbows else (.35, -.5, -.6), float); q, w = joint(a, T(*g), .17*h, .15*h, S*e[0]*m+UP*e[1]+F*e[2]); d = unit(w-q); limb(k, [a+Q*m*.012*h, (a+q)/2, q, w], [.046*b, .043*b, .036*b, .028*b], col); limb(k, [w-d*.005*h, w+d*.03*h, w+d*.062*h], [.021*h, .028*h, .014*h], col, 5, .7)
    c = H+A*L*1.66+unit(A+UP)*.048*h+F*.012*h+(S*head[0]+F*head[1])*h*.05*(head is not None) if head else H+A*L*1.66+unit(A+UP)*.048*h+F*.012*h; Y = unit(A+UP*1.5); fw = unit(np.cross(Q, Y)); sd = np.cross(Y, fw)
    loft(k, [(c+Y*v*h+fw*o*h, sd*w*h, fw*d*h) for v, w, d, o in ((-.066, .024, .026, .006), (-.044, .038, .044, .006), (-.005, .047, .055, 0), (.032, .046, .055, -.004), (.056, .031, .038, -.004), (.066, .008, .01, -.004))], col, n); limb(k, [c+fw*.05*h+Y*.012*h, c+fw*.066*h-Y*.012*h], [.007*h, .012*h], col, 4)
    if hat == 'cap': loft(k, [(c+Y*v*h, sd*w*h, fw*d*h) for v, w, d in ((.022, .05, .058), (.045, .056, .064), (.072, .058, .066), (.08, .03, .034))], col, n); limb(k, [c+Y*.03*h+fw*.05*h, c+Y*.022*h+fw*.085*h], [.036*h, .026*h], col, 6, .25)
    elif hat == 'fur': loft(k, [(c+Y*v*h, sd*w*h, fw*d*h) for v, w, d in ((.012, .055, .064), (.05, .062, .07), (.082, .056, .064), (.09, .03, .034))], col, n)
    elif hat == 'helmet': loft(k, [(c+Y*v*h, sd*w*h, fw*d*h) for v, w, d in ((.012, .074, .086), (.03, .058, .067), (.062, .046, .054), (.08, .014, .016))], col, n)
    elif hat == 'hair': loft(k, [(c+Y*v*h-fw*o*h, sd*w*h, fw*d*h) for v, w, d, o in ((-.05, .036, .026, .034), (-.01, .053, .05, .02), (.04, .052, .058, .01), (.07, .03, .034, .008))], col, n)
    return T
def rifle(k, a, b, col=IRONY, r=.022): a, b = np.array(a, float), np.array(b, float); d = b-a; limb(k, [a, a+d*.28, a+d*.3, b], [r*2.4, r*1.7, r, r*.8], col, 5, .6); limb(k, [b, b+unit(d)*.3], [.012, .004], (.5, .5, .5), 4)
