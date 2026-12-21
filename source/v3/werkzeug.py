# -*- coding: utf-8 -*-
"""Punze 3: die Werkzeuge. Alle Konturen sind wenige, glatte kubische Bögen, nichts wird abgetastet.

1. Rohling:     volle Außenform. Alle Bögen haben dieselbe Spannung (RUND), das ist die Feile.
2. Gegenpunze:  der Innenraum wird aus dem vollen Rohling geschlagen. Ein Stempeltyp (STEMPEL):
                gerade Flanken, straffe Ecken. Dieselbe Punze dient mehreren Buchstaben.
3. Feder:       Abstriche haben Stammbreite, Aufstriche und Waagrechte sind Haarstriche.
"""
import math
import pathops

RUND = .60       # Spannung der Außenform (Kreis = 0,552)
STEMPEL = .78    # Spannung der Gegenpunze: gerade Flanken

def _op(a, b, o): return pathops.op(a, b, o, fix_winding=True, keep_starting_points=False)
def plus(*t):
    t = [x for x in t if x is not None]; r = t[0]
    for x in t[1:]: r = _op(r, x, pathops.PathOp.UNION)
    return r
def minus(a, *t):
    for x in t: a = _op(a, x, pathops.PathOp.DIFFERENCE)
    return a
def schnitt(a, b): return _op(a, b, pathops.PathOp.INTERSECTION)

class K:
    """Eine geschlossene Kontur. l: Gerade, c: Kubik, q: Viertelbogen (h=True: beginnt waagrecht)."""
    def __init__(self, x, y): self.p = pathops.Path(); self.pen = self.p.getPen(); self.pen.moveTo((x, y)); self.a = (x, y)
    def l(self, *xy):
        for i in range(0, len(xy), 2): self.a = (xy[i], xy[i + 1]); self.pen.lineTo(self.a)
        return self
    def c(self, x1, y1, x2, y2, x, y): self.pen.curveTo((x1, y1), (x2, y2), (x, y)); self.a = (x, y); return self
    def q(self, x, y, h, k=RUND):
        ax, ay = self.a
        if h: return self.c(ax + k * (x - ax), ay, x, y - k * (y - ay), x, y)
        return self.c(ax, ay + k * (y - ay), x - k * (x - ax), y, x, y)
    def zu(self): self.pen.closePath(); return plus(self.p, self.p)

def eck(*pts):
    """Vieleck, je Punkt (x, y) oder (x, y, r) mit gerundeter Ecke (geschliffene Punze)."""
    n = len(pts); k = None
    def weg(a, b, r):
        d = math.dist(a[:2], b[:2]); r = min(r, d * .45); return (a[0] + (b[0] - a[0]) * r / d, a[1] + (b[1] - a[1]) * r / d)
    for i, p in enumerate(pts):
        if len(p) == 2 or p[2] <= 0:
            if k: k.l(p[0], p[1])
            else: k = K(p[0], p[1])
            continue
        e = weg(p, pts[i - 1], p[2]); f = weg(p, pts[(i + 1) % n], p[2])
        if k: k.l(*e)
        else: k = K(*e)
        k.c(e[0] + (p[0] - e[0]) * .6, e[1] + (p[1] - e[1]) * .6, f[0] + (p[0] - f[0]) * .6, f[1] + (p[1] - f[1]) * .6, *f)
    return k.zu()
def kasten(x0, y0, x1, y1): return eck((x0, y0), (x1, y0), (x1, y1), (x0, y1))
def oval(x0, y0, x1, y1, k=RUND):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return K(x1, cy).q(cx, y1, False, k).q(x0, cy, True, k).q(cx, y0, False, k).q(x1, cy, True, k).zu()
def punze(x0, y0, x1, y1): return oval(x0, y0, x1, y1, STEMPEL)
def scheibe(x, y, r): return oval(x - r, y - r, x + r, y + r, .5523)
def drehen(p, cx, cy):
    q = pathops.Path(); from fontTools.pens.transformPen import TransformPen
    p.draw(TransformPen(q.getPen(), (-1, 0, 0, -1, 2 * cx, 2 * cy))); return plus(q, q)
def lage(p, dx=0, dy=0, sx=1, sy=None):
    q = pathops.Path(); from fontTools.pens.transformPen import TransformPen
    p.draw(TransformPen(q.getPen(), (sx, 0, 0, sx if sy is None else sy, dx, dy))); return plus(q, q)
def schneiden(a, b, c, d):
    """Schnittpunkt der Geraden ab und cd."""
    x1, y1, x2, y2, x3, y3, x4, y4 = *a, *b, *c, *d
    D = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4); u = x1 * y2 - y1 * x2; v = x3 * y4 - y3 * x4
    return ((u * (x3 - x4) - (x1 - x2) * v) / D, (u * (y3 - y4) - (y1 - y2) * v) / D)

def zug(segs, w):
    """Freier Federzug: kubische Mittellinien, Breite läuft weich von Knoten zu Knoten (w: Breite je Knoten)."""
    def pt(s, t):
        m = 1 - t; return tuple(m**3*s[0][j] + 3*m*m*t*s[1][j] + 3*m*t*t*s[2][j] + t**3*s[3][j] for j in (0, 1))
    def ab(s, t):
        t = min(max(t, 1e-3), 1 - 1e-3); m = 1 - t
        return tuple(3*m*m*(s[1][j]-s[0][j]) + 6*m*t*(s[2][j]-s[1][j]) + 3*t*t*(s[3][j]-s[2][j]) for j in (0, 1))
    def rand(i, t, v):
        s = segs[i]; p = pt(s, t); d = ab(s, t); L = math.hypot(*d); e = t * t * (3 - 2 * t); b = (w[i] + (w[i + 1] - w[i]) * e) / 2 * v
        return (p[0] - d[1] / L * b, p[1] + d[0] / L * b)
    def seite(v):
        out = []
        for i in range(len(segs)):
            for a, b in ((0, .5), (.5, 1)):
                n = 16; q = [rand(i, a + (b - a) * j / n, v) for j in range(n + 1)]
                def tg(t):
                    u = rand(i, max(0, t - 1e-3), v); z = rand(i, min(1, t + 1e-3), v); L = math.dist(u, z); return ((z[0]-u[0])/L, (z[1]-u[1])/L)
                out.append(_fit(q, tg(a), tg(b)))
        return out
    l, r = seite(1), seite(-1); k = K(*l[0][0])
    for c in l: k.c(*c[1], *c[2], *c[3])
    k.l(*r[-1][3])
    for c in reversed(r): k.c(*c[2], *c[1], *c[0])
    return k.zu()
def _fit(pts, T0, T3):
    P0, P3 = pts[0], pts[-1]; L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    a11 = a12 = a22 = x1 = x2 = 0.0
    for l, q in zip(L, pts):
        u = l / L[-1]; b0, b1, b2, b3 = (1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3
        A = (T0[0]*b1, T0[1]*b1); B = (-T3[0]*b2, -T3[1]*b2)
        r = tuple(q[j] - P0[j]*(b0+b1) - P3[j]*(b2+b3) for j in (0, 1))
        a11 += A[0]**2+A[1]**2; a12 += A[0]*B[0]+A[1]*B[1]; a22 += B[0]**2+B[1]**2
        x1 += A[0]*r[0]+A[1]*r[1]; x2 += B[0]*r[0]+B[1]*r[1]
    D = a11*a22 - a12*a12; ch = math.dist(P0, P3); a = b = ch / 3
    if abs(D) > 1e-9: a = (x1*a22 - x2*a12)/D; b = (a11*x2 - a12*x1)/D
    if not (0 < a < 1.5*ch) or not (0 < b < 1.5*ch): a = b = ch / 3
    return (P0, (P0[0]+T0[0]*a, P0[1]+T0[1]*a), (P3[0]-T3[0]*b, P3[1]-T3[1]*b), P3)
