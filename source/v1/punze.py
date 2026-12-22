#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Punze: Buchstaben als Strichskelett aus benannten Teilen (Stamm, Haarlinie, Serife, Bogen).
Aufruf: .venv/bin/python punze.py  -> ausgabe/Punze-<Richtung>-<Feingehalt>.ttf/.woff2
Etappe 1: drei Entwurfsrichtungen, je drei Feingehalt-Stufen, 15 Prüfbuchstaben. Kurven als echte Béziers (kontur)."""
import os, sys, math, shutil
import ufoLib2
from fontmake.font_project import FontProject
from fontTools.ttLib import TTFont

HIER = os.path.dirname(os.path.abspath(__file__))
CAP = 700

RICHTUNG = {
 "R1": dict(titel="Didone", s=50, h=20, serif="flach", halb=76, u=470, tens=0.60, sb=92, ov=14, rund=1.14, kehl=0),
 "R2": dict(titel="Stich",  s=58, h=29, serif="keil",  halb=74, u=540, tens=0.64, sb=107, ov=11, rund=1.10, kehl=0),
 "R3": dict(titel="Kehlung", s=46, h=26, serif="ohne", halb=0,  u=495, tens=0.62, sb=100, ov=13, rund=1.12, kehl=1.38),
}
RICHTUNG["R4"] = dict(RICHTUNG["R2"], titel="Stich mit straffen Punzen", punze=0.15, rund=1.16, s=74, h=31, sb=103)
# Feingehalt: Strichbreite b(t) = b0 * (1 - d * sin(pi t)) zwischen zwei Knoten (Ringe: sin^2, damit oben und unten kein Knick entsteht); Restfläche = 1 - 0,64 d
STUFE = {
 "1000": dict(serifen=True, arm=1.0, quer=1.0, taille=0.12),
 "750":  dict(serifen=True, arm=1.0, quer=1.0, taille=0.53),
 "585":  dict(serifen=True, arm=1.0, quer=1.0, taille=0.835),
}
SCHRITT = 12
FEIN = 2   # Ausgabe mit 2000 Einheiten je Geviert, gerechnet wird in 1000
MINB = 0.021 * CAP   # Haarlinien reißen sonst optisch ab; dadurch bleibt etwas mehr Fläche als der Nennwert

class Bau:
    def __init__(self, glyph, p):
        self.g = glyph; self.p = p; self.pen = glyph.getPen(); self.abb = (1, 0, 0); self.kanten = {}
    def randwerte(self):
        from fontTools.pens.boundsPen import ControlBoundsPen
        q = ControlBoundsPen(None); self.g.draw(q); return q.bounds[0] / FEIN, q.bounds[2] / FEIN
    def ab(self, q): a, dx, dy = self.abb; return (FEIN * (a * q[0] + dx), FEIN * (a * q[1] + dy))
    # ---- Grundformen
    def poly(self, pts, loch=False):
        a = sum(x0*y1 - x1*y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
        if (a < 0) != loch: pts = pts[::-1]
        pts = [tuple(round(v) for v in self.ab(q)) for q in pts]
        self.pen.moveTo(pts[0])
        for q in pts[1:]: self.pen.lineTo(q)
        self.pen.closePath()
    def kontur(self, teile, loch=False):
        """Kontur aus Teilstücken: ("l", Punkte) als Geraden, ("k", Punkte) dicht abgetastet, je SCHRITT Intervalle eine Bézierkurve."""
        alle = [q for _, ps in teile for q in ps]
        a = sum(x0*y1 - x1*y0 for (x0, y0), (x1, y1) in zip(alle, alle[1:] + alle[:1]))
        if (a < 0) != loch: teile = [(art, ps[::-1]) for art, ps in teile[::-1]]
        r = lambda q: tuple(round(v) for v in self.ab(q)); akt = r(teile[0][1][0]); self.pen.moveTo(akt); start = akt
        for art, ps in teile:
            if r(ps[0]) != akt: akt = r(ps[0]); self.pen.lineTo(akt)
            if art == "l":
                for q in ps[1:]:
                    if r(q) != akt: akt = r(q); self.pen.lineTo(akt)
            else:
                m = SCHRITT; n = len(ps) - 1; assert n % m == 0, len(ps)
                ring = math.dist(ps[0], ps[-1]) < .01
                def richtung(i):
                    """Tangente im Stützpunkt: für beide Nachbarstücke dieselbe, damit kein Knick entsteht."""
                    a = ps[i - 1] if i > 0 else (ps[n - 1] if ring else None); c = ps[i + 1] if i < n else (ps[1] if ring else None); q = ps[i]
                    if a is None: v = [-3 * q[j] + 4 * c[j] - ps[2][j] for j in (0, 1)]
                    elif c is None: v = [3 * q[j] - 4 * a[j] + ps[n - 2][j] for j in (0, 1)]
                    else:
                        l1 = math.dist(a, q) or 1e-9; l2 = math.dist(q, c) or 1e-9; v = [(q[j] - a[j]) / l1**2 * 1 + (c[j] - q[j]) / l2**2 for j in (0, 1)]
                    l = math.hypot(*v) or 1; return v[0] / l, v[1] / l
                for i in range(0, n, m):
                    P = ps[i:i + m + 1]; r0 = richtung(i); r1 = richtung(i + m)
                    g0 = math.hypot(*[(-3 * P[0][j] + 4 * P[1][j] - P[2][j]) / 2 for j in (0, 1)]) * m / 3
                    g1 = math.hypot(*[(3 * P[m][j] - 4 * P[m - 1][j] + P[m - 2][j]) / 2 for j in (0, 1)]) * m / 3
                    akt = r(P[m]); self.pen.curveTo(r([P[0][j] + r0[j] * g0 for j in (0, 1)]), r([P[m][j] - r1[j] * g1 for j in (0, 1)]), akt)
        self.pen.closePath()
    def rect(self, x0, y0, x1, y1): self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    def breite(self, w, t, ring=0):
        d = self.p["taille"] * (.6 if w <= self.p["h"] * 1.05 else 1)   # Haarlinien geben weniger ab als Stämme
        return max(w * (1 - (d * 1.02 * math.sin(math.pi * t) ** 2 if ring == 1 else (.88 if ring == 2 else 1) * d * math.sin(math.pi * t))), min(w, MINB)) if d else w
    def duenn(self, w): return self.breite(w, .5)   # Breite dort, wo ein Stamm in einen Bogen übergeht
    def stab(self, a, b, w, ort, knoten=(), fein=False, weiter=0):
        """Gerade Strecke von a bis b; ort(pos, versatz) liefert den Punkt. Zwischen Knoten verjüngt."""
        ps = sorted({a, b} | {k for k in knoten if a < k < b}); n = 24 if self.p["taille"] or fein else 1; li = []; re = []
        for s0, s1 in zip(ps, ps[1:]):
            li.append([]); re.append([])
            for i in range(n + 1):
                q = s0 + (s1 - s0) * i / n; u = i / n if n > 1 else 0; u = .5 + .5 * u if weiter < 0 else (.5 * u if weiter > 0 else u)   # weiter: Strich läuft unten (-) oder oben (+) in einen Bogen
                v = self.breite(w, u) / 2
                li[-1].append(ort(q, -v)); re[-1].append(ort(q, v))
        self.kontur([("l" if n == 1 else "k", l) for l in li] + [("l" if n == 1 else "k", l[::-1]) for l in re[::-1]])
    AUS, KEHLE, KANTE = 56, 104, 7   # Ausladung je Seite, Höhe der Kehlung, Stärke der Spitze
    @staticmethod
    def _kehl(a, c, b, n=12):
        """Kehlung von a nach b, gespannt zum Eckpunkt c."""
        k = .62; c1 = [a[j] + (c[j] - a[j]) * k for j in (0, 1)]; c2 = [b[j] + (c[j] - b[j]) * k for j in (0, 1)]
        return [tuple((1 - u)**3 * a[j] + 3 * (1 - u)**2 * u * c1[j] + 3 * (1 - u) * u * u * c2[j] + u**3 * b[j] for j in (0, 1)) for u in [i / n for i in range(n + 1)]]
    def serife(self, xc, y, ri, links=True, rechts=True):
        if not self.p["serifen"] or self.p["serif"] == "ohne": return
        st, hw, H = self.kanten.get((round(xc), round(y)), (0, self.p["s"] / 2, CAP))
        rand = lambda v, q: (xc + st * ri * q + v * self.breite(2 * hw, q / H) / 2, y + ri * q)   # Strichkante in der Höhe q über dem Serifenfuß
        au = self.AUS * (1 - .22 * max(0, self.p["taille"] - .12))   # Serifen gehen in den feinen Stufen leicht mit
        def seite(v, an):
            if not an: return [("l", [rand(v, 0), rand(v, self.KEHLE)])]
            spitz = v * st * ri > .12   # überhängende Seite: kurze Kehlung, sonst entsteht ein Haken oder ein Klotz
            hoch = self.KEHLE * (.38 if spitz else 1); sp = (xc + v * (hw + au * (1.18 if spitz else (.86 if abs(st) > .15 else 1))), y + ri * self.KANTE)
            return [("l", [(sp[0], y), sp]), ("k", self._kehl(sp, rand(v, self.KANTE * 1.3), rand(v, hoch)))] + ([("l", [rand(v, hoch), rand(v, self.KEHLE)])] if spitz else [])
        re_ = seite(1, rechts); li = [(a, q[::-1]) for a, q in seite(-1, links)[::-1]]
        self.kontur(re_ + li)
    def sporn(self, x, y, ri, oben, unten, faktor=1.0, kante=None):
        """Abschluss eines waagrechten Strichs am Ende x (ri: Laufrichtung nach außen) mit gekehltem Sporn nach oben und/oder unten."""
        if not self.p["serifen"] or self.p["serif"] == "ohne": return
        t = self.p["h"] / 2; kante = kante or (lambda q, v: y + v * t); L = 74 * faktor; W = 88 * faktor; e = self.KANTE
        for an, v in ((oben, 1), (unten, -1)):
            if an: self.kontur([("l", [(x - ri * W, y), (x, y), (x, y + v * (t + L)), (x - ri * e, y + v * (t + L))]), ("k", self._kehl((x - ri * e, y + v * (t + L)), (x - ri * e * 1.3, kante(x - ri * W, v)), (x - ri * W, kante(x - ri * W, v))))])
    def halbfuss(self, x):   # kurze rechte Serife, wo für eine ganze kein Platz ist
        aus = self.AUS; self.AUS = aus * .55; self.serife(x, 0, 1, links=False); self.AUS = aus
    def stamm(self, x, y0=0, y1=CAP, w=None, oben=True, unten=True, ol=True, orr=True, ul=True, ur=True, knoten=(), weiter=0):
        p = self.p; w = w or p["s"]
        if p["kehl"]:
            e = w * p["kehl"] / 2; m = w / 2; L = y1 - y0
            self.poly([(x - e, y0), (x + e, y0), (x + m, y0 + .3 * L), (x + m, y1 - .3 * L), (x + e, y1), (x - e, y1), (x - m, y1 - .3 * L), (x - m, y0 + .3 * L)])
        else:
            self.stab(y0, y1, w, lambda q, v: (x + v, q), knoten, weiter=weiter)
        for q in (y0, y1): self.kanten[(round(x), round(q))] = (0, w / 2, abs(y1 - y0) * (2 if weiter else 1))
        if unten: self.serife(x, y0, +1, ul, ur)
        if oben: self.serife(x, y1, -1, ol, orr)
    def arm(self, xa, xf, y, schnabel=0):
        """Haarlinie von der Ansatzstelle xa zum freien Ende xf; schnabel: +1 nach oben, -1 nach unten."""
        p = self.p; xf = xa + (xf - xa) * p["arm"]; t = p["h"]
        lo, hi = min(xa, xf), max(xa, xf); dicke = lambda q: self.breite(t, (q - lo) / (hi - lo))
        if abs(schnabel) == 1:   # Außenkante bleibt gerade auf der Linie, nur innen wird verjüngt
            aus = y - schnabel * t / 2; self.stab(lo, hi, t, lambda q, v: (q, aus if v * schnabel < 0 else aus + schnabel * 2 * abs(v)))
            kante = lambda q, v: aus + schnabel * dicke(q)
        else:
            self.stab(lo, hi, t, lambda q, v: (q, y + v)); kante = lambda q, v: y + v * dicke(q) / 2
        if schnabel:
            ri = 1 if xf > xa else -1
            if schnabel == 2: self.sporn(xf, y, ri, True, True, .46, kante)
            else: self.sporn(xf, y, ri, schnabel > 0, schnabel < 0, 1.0, kante)
        elif p["kehl"]:
            ri = 1 if xf > xa else -1
            self.poly([(xf - ri * 70, y - t / 2), (xf, y - t * 0.95), (xf, y + t * 0.95), (xf - ri * 70, y + t / 2)])
    def quer(self, x0, x1, y):
        p = self.p; m = (x0 + x1) / 2; hl = (x1 - x0) / 2 * p["quer"]
        self.stab(m - hl, m + hl, p["h"], lambda q, v: (q, y + v))
    def diag(self, xb, yb, xt, yt, w, knoten=(), bug=0, weiter=0):
        f = math.hypot(xt - xb, yt - yb) / abs(yt - yb); st = (xt - xb) / (yt - yb)
        for q, e in (((xb, yb), 1), ((xt, yt), -1)): self.kanten[(round(q[0]), round(q[1]))] = (st + e * bug * math.pi / (yt - yb) * .9, w * f / 2, abs(yt - yb) * (2 if weiter else 1))
        self.stab(yb, yt, w * f, lambda q, v: (xb + (xt - xb) * (q - yb) / (yt - yb) + bug * math.sin(math.pi * (q - yb) / (yt - yb)) + v, q), knoten, fein=bool(bug), weiter=weiter)
    def strich(self, knoten, zu=False, fk=None, kend=0.52, k=None, kanf=None, keil=(0, 0), taille=True, dkf=1):
        """Bogen mit wechselnder Stärke. Knoten: (x, y, dx, dy, breite)."""
        p = self.p; dk = p.get("punze", 0) * dkf * (1 - p["taille"] * .95) if taille else 0   # dünner Strich verträgt weniger Unterschied zwischen innen und außen
        grad = [math.atan2(q[3], q[2]) for q in knoten + (knoten[:1] if zu else [])]
        dreh = [(c - a + math.pi) % (2 * math.pi) - math.pi for a, c in zip(grad, grad[1:])]
        xs = [q[0] for q in knoten]; ys = [q[1] for q in knoten]
        if min(dreh) < -.01 and max(dreh) > .01: dk *= .42   # S: Rückgrat verträgt wenig Spannung
        elif max(max(xs) - min(xs), max(ys) - min(ys)) < .6 * CAP: dk *= .88   # kleine Innenräume sanfter
        innen = 1 if sum(dreh) > 0 else -1   # Innenraum links (+) oder rechts (-) der Laufrichtung
        spann = lambda v: [dk if d * v > .01 else -dk * .25 for d in dreh]
        A = self._mitte(knoten, zu, fk, kend, k, kanf, keil, taille, spann(-innen)); I = self._mitte(knoten, zu, fk, kend, k, kanf, keil, taille, spann(innen))
        seite = lambda pts, v: [(x + v * nx * w / 2, y + v * ny * w / 2) for x, y, nx, ny, w in pts]
        if zu:
            self.kontur([("k", seite(A + A[:1], -innen))]); self.kontur([("k", seite(I + I[:1], innen))], loch=True)
        else:
            self.kontur([("k", seite(A, -innen)), ("k", seite(I, innen)[::-1])])
            plus, minus = (seite(I, 1), seite(A, -1)) if innen > 0 else (seite(A, 1), seite(I, -1))
            for (x, y, nx, ny, w), s, ri in ((A[0], keil[0], -1), (A[-1], keil[1], 1)):
                if s:
                    v = 1 if -nx * ri > 0 else -1; i = 0 if ri < 0 else -1
                    bahn, aussen = (plus, minus) if (plus[i][1] - minus[i][1]) * v > 0 else (minus, plus)
                    self._keil(x, y, nx, ny, w, s, ri, bahn if ri < 0 else bahn[::-1], aussen if ri < 0 else aussen[::-1])
    def _mitte(self, knoten, zu, fk, kend, kk, kanf, keil, taille, dk):
        """Mittellinie mit Normalen und Breite; dk spannt die Kurve (Innenkontur) straffer."""
        p = self.p; dks = dk; N = 2 * SCHRITT; pts = []; marken = []
        an = lambda q: abs(q[2] * q[3]) < .02   # Ende stößt an einen Stamm oder eine Waagrechte
        paar = lambda g: g if isinstance(g, tuple) else (g, g)
        gf = [q[5] if len(q) > 5 else 1 for q in knoten]; knoten = [q[:5] for q in knoten]
        ks = knoten + ([knoten[0]] if zu else []); gf = gf + gf[:1]; kanf = kanf or kend
        for nr, ((x0, y0, a0, b0, w0), (x3, y3, a3, b3, w3)) in enumerate(zip(ks, ks[1:])):
            dk = dks[nr]; km = (kk or p["tens"]) + dk
            k = km if zu or 0 < nr < len(ks) - 2 else (kanf + (dk if an(knoten[0]) and not keil[0] else 0) if nr == 0 else kend + (dk if an(knoten[-1]) and not keil[1] else 0)); marken.append(len(pts))   # Endstücke weicher, sonst Knick vor dem Abschluss
            n0 = math.hypot(a0, b0); n3 = math.hypot(a3, b3); a0, b0, a3, b3 = a0 / n0, b0 / n0, a3 / n3, b3 / n3
            cx, cy = x3 - x0, y3 - y0; ch = math.hypot(cx, cy)
            L0 = paar(gf[nr])[1] * k * max(abs(cx * a0 + cy * b0), 0.35 * ch); L3 = paar(gf[nr + 1])[0] * k * max(abs(cx * a3 + cy * b3), 0.35 * ch)
            c1 = (x0 + a0 * L0, y0 + b0 * L0); c2 = (x3 - a3 * L3, y3 - b3 * L3)
            for i in range(N if (zu or (x3, y3) != knoten[-1][:2]) else N + 1):
                t = i / N; m = 1 - t
                x = m**3 * x0 + 3 * m * m * t * c1[0] + 3 * m * t * t * c2[0] + t**3 * x3
                y = m**3 * y0 + 3 * m * m * t * c1[1] + 3 * m * t * t * c2[1] + t**3 * y3
                dx = 3 * m * m * (c1[0] - x0) + 6 * m * t * (c2[0] - c1[0]) + 3 * t * t * (x3 - c2[0])
                dy = 3 * m * m * (c1[1] - y0) + 6 * m * t * (c2[1] - c1[1]) + 3 * t * t * (y3 - c2[1])
                d = math.hypot(dx, dy) or 1; s = t**3 * (6 * t * t - 15 * t + 10); w = w0 + (w3 - w0) * s
                pts.append((x, y, -dy / d, dx / d, w))
        if p["taille"] and taille:
            marken.append(len(pts) if zu else len(pts) - 1); n = len(pts)
            grenzen = [marken[i] for i in (fk or (0, len(knoten) - 1))]
            if zu: grenzen.append(grenzen[0] + n)
            neu = list(pts)
            for a, c in zip(grenzen, grenzen[1:]):
                weg = [0]
                for i in range(a + 1, c + 1): weg.append(weg[-1] + math.dist(pts[i % n][:2], pts[(i - 1) % n][:2]))
                for i in range(a, c + 1 if not zu else c):
                    q = pts[i % n]; neu[i % n] = q[:4] + (self.breite(q[4], weg[i - a] / weg[-1], 1 if zu else 2),)
            pts = neu
        return pts
    def _keil(self, x, y, nx, ny, w, seite, ri, bahn, aussen):
        p = self.p
        if p["serif"] == "ohne": return
        ux, uy = ny * ri, -nx * ri; a = 1 if ux > 0 else -1; v = 1 if uy > 0 else -1   # a: Seite, v: Sporn nach oben oder unten
        L = 92; e = self.KANTE; X, aus = aussen[0]
        tip = (X - a * e, y + v * L)
        k = next(k for k in range(2, len(bahn)) if math.dist(bahn[k], bahn[0]) > 66); innen = bahn[k]; vor = bahn[k - 2]   # Punkt auf der Innenkontur, Tangente dort
        m = (vor[1] - innen[1]) / ((vor[0] - innen[0]) or 1e-6); ex = X - a * e * 1.3
        ecke = (ex, innen[1] + m * (ex - innen[0]))
        self.kontur([("l", [innen, aussen[k], aussen[k * 3 // 4], aussen[k // 2], aussen[k // 4], (X, aus), (X, y + v * L), tip]), ("k", self._kehl(tip, ecke, innen))])
    def bein(self, xb, xt, yt, w, seite):
        """Diagonale von der Grundlinie, oben bündig an eine andere Linie geschnitten (seite(x, y) wechselt dort das Vorzeichen)."""
        f = math.hypot(xt - xb, yt) / yt; self.kanten[(round(xb), 0)] = ((xt - xb) / yt, w * f / 2, yt); X = lambda q, v: xb + (xt - xb) * q / yt + v * self.breite(w * f, min(1, q / yt)) / 2; ks = []
        for v in (-1, 1):
            a, c = 0, yt * 1.6; v0 = seite(X(0, v), 0) > 0
            for _ in range(50):
                m = (a + c) / 2
                if (seite(X(m, v), m) > 0) == v0: a = m
                else: c = m
            ks.append([(X(a * i / 24, v), a * i / 24) for i in range(25)])
        self.kontur([("k", ks[0]), ("k", ks[1][::-1])])
    def bauch(self, xs, yo, yu, xr):
        """Halber Bogen rechts am Stamm (B, R): von oben am Stamm über den rechten Scheitel zurück."""
        p = self.p; h = p["h"]; ym = (yo + yu) / 2; g = xs + (xr - xs) * 0.42
        self.strich([(xs, yo - h / 2, 1, 0, h), (g, yo - h / 2, 1, 0, h), (xr - p["s"] * p["rund"] / 2, ym, 0, -1, p["s"] * p["rund"]),
                     (g, yu + h / 2, -1, 0, h), (xs, yu + h / 2, -1, 0, h)], fk=(1, 3))   # waagrechte Stücke bleiben bündig, verjüngt wird nur der Bogen

# ---- Buchstaben: geben die Dickte zurück
def g_space(b): return round(b.p["u"] * 0.375)
def g_I(b):
    p = b.p; x = p["sb"] + p["s"] / 2; b.stamm(x); return x + p["s"] / 2 + p["sb"]
def g_H(b):
    p = b.p; x = p["sb"] + p["s"] / 2; u = p["u"] * .93; b.stamm(x); b.stamm(x + u); b.quer(x, x + u, CAP * .512)
    return x + u + p["s"] / 2 + p["sb"]
def g_E(b):
    p = b.p; x = p["sb"] + p["s"] / 2; r = x + p["s"] / 2; u = p["u"]; h = p["h"]
    b.stamm(x, orr=False, ur=False)
    b.arm(x, r + u * .60, CAP - h / 2, -1); b.arm(x, r + u * .43, CAP * .515, 2); b.arm(x, r + u * .66, h / 2, +1)
    return r + u * .66 + p["sb"] * .38
def g_L(b):
    p = b.p; x = p["sb"] + p["s"] / 2; r = x + p["s"] / 2; h = p["h"]
    b.stamm(x, ur=False); b.arm(x, r + p["u"] * .54, h / 2, +1)
    return r + p["u"] * .54 + p["sb"] * .35
def g_T(b):
    p = b.p; h = p["h"]; a = p["u"] * .455; x = p["sb"] * .22 + a
    b.stamm(x, oben=False); b.arm(x, x - a, CAP - h / 2, -1); b.arm(x, x + a, CAP - h / 2, -1)
    return x + a + p["sb"] * .22
def g_N(b):
    p = b.p; d = p["h"] * 1.38; x0 = p["sb"] + d / 2; x1 = x0 + p["u"] * .93
    b.stamm(x0, w=d, orr=False); b.stamm(x1, w=d, unten=False); b.diag(x1 - d / 2, 0, x0 + d / 2, CAP, p["s"] * .92)
    return x1 + d / 2 + p["sb"]
def g_A(b):
    p = b.p; w = p["u"] * 1.06; xl = p["sb"] * .28 + p["halb"] * .6 + 14; xr = xl + w; xm = (xl + xr) / 2 - p["s"] * .15
    d = p["h"] * 1.25; s = p["s"]; sp = CAP + (p["ov"] if p["serif"] != "flach" else 0); yq = CAP * .345
    xrt = xm + d * .06; hw = lambda xa, xb, w: w * math.hypot(xb - xa, sp) / sp / 2; xlt = xrt
    for _ in range(6): xlt = xrt - hw(xr, xrt, s) + hw(xl, xlt, d)   # Außenkanten treffen sich im Scheitel
    b.diag(xl, 0, xlt, sp, d); b.diag(xr, 0, xrt, sp, s)
    f = yq / sp; b.quer(xl + (xlt - xl) * f, xr + (xrt - xr) * f, yq)
    b.serife(xl, 0, +1); b.serife(xr, 0, +1)
    return xr + p["halb"] * .6 + 14 + p["sb"] * .28
def g_W(b):
    p = b.p; w = p["u"] * 1.5; x0 = p["sb"] * .2 + p["halb"] * .5 + 18; d = p["h"] * 1.25; s = p["s"]
    t1, b1, t2, b2, t3 = x0, x0 + w * .27, x0 + w * .5, x0 + w * .77, x0 + w
    u = -p["ov"] * .9; hw = lambda xa, xb, w: w * math.hypot(xb - xa, CAP - u) / (CAP - u) / 2
    def fuss(bx, oben, st):   # rechte Kanten von dicker und dünner Diagonale bündig
        x = bx
        for _ in range(6): x = bx - d * .2 + hw(bx - d * .2, oben, s) - hw(x, st, d)
        return x
    b.diag(b1 - d * .2, u, t1, CAP, s); b.diag(fuss(b1, t1, t2 - s * .15), -p["ov"] * .9, t2 - s * .15, CAP, d)
    b.diag(b2 - d * .2, -p["ov"] * .9, t2 + d * .2, CAP, s); b.diag(fuss(b2, t2 + d * .2, t3), -p["ov"] * .9, t3, CAP, d)
    b.serife(t1, CAP, -1); b.serife(t3, CAP, -1)
    return t3 + p["halb"] * .5 + 18 + p["sb"] * .2
def g_Z(b):
    p = b.p; h = p["h"]; s = p["s"]; xl = p["sb"] * .24; xr = xl + p["u"] * .86
    b.diag(xl + s * .75, 0, xr - s * .75, CAP, s * .93)
    b.arm(xr - s * .8, xl + 30, CAP - h / 2, -1); b.arm(xl + s * .8, xr + 10, h / 2, +1)
    return xr + 10 + p["sb"] * .24
def _rund(b, cx, rx, was):
    p = b.p; h = p["h"]; sr = p["s"] * p["rund"]; cy = CAP / 2; ry = CAP / 2 + p["ov"] - h / 2; rc = rx - sr / 2
    if was == "O":
        b.strich([(cx + rc, cy, 0, 1, sr), (cx, cy + ry, -1, 0, h), (cx - rc, cy, 0, -1, sr), (cx, cy - ry, 1, 0, h)], zu=True, fk=(1, 3))
    else:
        unten = (cx + rc * .86, cy - ry * .50, .55, .83, h * 1.5) if was == "C" else (cx + rx * .88 - p["s"] / 2, CAP * .29, 0, 1, b.duenn(p["s"]))
        b.strich([(cx + rc * .90, cy + ry * .75, -.62, .78, h * 1.12), (cx + rc * .12, cy + ry, -1, 0, h, (1.02, 1)), (cx - rc, cy, 0, -1, sr),
                  (cx + rc * .06, cy - ry, 1, 0, h, (1, 1.24)), unten], kend=0.56, kanf=0.42, keil=(-1, 0))
def g_O(b):
    p = b.p; rx = (p["u"] + p["s"]) * .535; cx = p["sb"] * .42 + rx; _rund(b, cx, rx, "O"); return cx + rx + p["sb"] * .42
def g_G(b):
    p = b.p; rx = (p["u"] + p["s"]) * .51; cx = p["sb"] * .37 + rx; _rund(b, cx, rx, "G")
    xs = cx + rx * .88 - p["s"] / 2; yo = CAP * .43
    b.stab(CAP * .28, yo, p["s"], lambda q, v: (xs + v, q), weiter=-1)
    b.rect(xs - rx * .52, yo - p["h"], xs + p["s"] / 2, yo); b.sporn(xs - rx * .52, yo - p["h"] / 2, -1, True, True, .46)
    return xs + p["s"] / 2 + p["sb"] * .72
def g_S(b):
    p = b.p; h = p["h"]; s = p["s"]; rx = p["u"] * .425; cx = p["sb"] * .42 + rx; o = p["ov"]
    ob = rx * .94   # oberer Bogen etwas schmaler als der untere
    b.strich([(cx + ob * .90, CAP * .850, -.50, .87, h * 1.12), (cx + ob * .04, CAP + o - h / 2, -1, 0, h, (.91, 1)),
              (cx - ob + s * .46, CAP * .742, 0, -1, s * .96, .97), (cx, CAP * .510, .914, -.406, s * 1.24, .75),
              (cx + rx - s * .48, CAP * .262, 0, -1, s * 1.0, .98), (cx - rx * .04, -o + h / 2, -1, 0, h, (1, .91)),
              (cx - rx * .94, CAP * .150, -.50, .87, h * 1.12)], kend=0.44, k=0.57, keil=(-1, 1))
    return cx + rx + p["sb"] * .37
def g_B(b):
    p = b.p; x = p["sb"] + p["s"] / 2; u = p["u"]; ym = CAP * .535
    b.stamm(x, orr=False, ur=False); b.bauch(x, CAP, ym - p["h"] / 2, x + u * .68); b.bauch(x, ym + p["h"] / 2, 0, x + u * .80)
    return x + u * .80 + p["sb"] * .43
def g_R(b):
    p = b.p; x = p["sb"] + p["s"] / 2; u = p["u"]; yu = CAP * .455
    b.stamm(x, orr=False); b.bauch(x, CAP, yu, x + u * .74)
    fx = x + u * .79; b.diag(fx, 0, x + u * .33, yu + p["h"] * .5, p["s"] * .93, bug=8); b.serife(fx, 0, +1, links=False)
    return fx + p["halb"] * .7 + p["sb"] * .35 - 12

import zeichen as Z
from fontTools import agl
def _name(c): return agl.UV2AGL.get(ord(c), f"uni{ord(c):04X}")
GLYPHEN = {"space": (0x20, g_space)}
for c, fn in {**{k[2:]: v for k, v in list(globals().items()) if k.startswith("g_") and len(k) == 3}, **Z.BUCH, **Z.ZIFF, **Z.SATZ}.items(): GLYPHEN[_name(c)] = (ord(c), fn)
GRUND = {}   # zusammengesetztes Zeichen -> Grundbuchstabe
def _akzent(basis, marke):
    def f(b):
        w = GLYPHEN[basis][1](b); x0, x1 = b.randwerte(); marke(b, (x0 + x1) / 2 + Z.MITTE.get(basis, 0)); return w
    return f
import unicodedata
for marke, zs in Z.AKZ.items():
    for c in zs:
        g = unicodedata.normalize("NFD", c)[0]; GRUND[_name(c)] = g; GLYPHEN[_name(c)] = (ord(c), _akzent(g, marke))

KERN = {("L", "T"): -132, ("T", "A"): -82, ("A", "T"): -82, ("L", "A"): -50, ("T", "T"): 16, ("K", "T"): 10, ("R", "A"): 8, ("A", "W"): -34, ("W", "A"): -34,
        ("L", "W"): -60, ("R", "T"): -6, ("T", "period"): -72, ("W", "period"): -50, ("E", "A"): 2, ("G", "A"): -26, ("T", "E"): -44, ("S", "T"): -12, ("T", "W"): -20, ("T", "space"): -5, ("space", "A"): -25, ("A", "space"): -25}
for paare, v in (("AV VA", -35), ("AY YA", -70), ("LV LY", -160), ("PA FA", -92), ("TY YT", -30), ("FG FO FC", -20), ("DA OA QA AO AQ AC AG", -8), ("TO TC TG OT", -14), ("YO YC YG OY", -26), ("VO VC VG OV", -18),
                 ("KO KC KG", -14), ("LO LC LG", -16), ("AU", -14), ("DY DV DT DW OW WO", -14), ("JA UA", -14), ("RV RY RW", -8), ("XO OX XC", -14), ("TJ YJ VJ PJ FJ WJ", -60), ("AJ", 0), ("KA XA", 6)):
    for q in paare.split(): KERN.setdefault((q[0], q[1]), v)
for l, v in (("P", -85), ("F", -80), ("V", -62), ("Y", -70)):
    for r in ("period", "comma"): KERN[(l, r)] = v
for l, r, v in (("R", "comma", -20), ("Euro", "parenleft", 40), ("N", "quotedblleft", -15), ("M", "quotedblleft", -15), ("H", "quotedblleft", -15), ("I", "quotedblleft", -15), ("R", "period", -14),): KERN[(l, r)] = v
KERN[("T", "comma")] = -78; KERN[("W", "comma")] = -50

def bauen(ri, st):
    p = dict(RICHTUNG[ri]); p.update(STUFE[st])
    f = ufoLib2.Font(); name = f"Punze {ri} {st}"
    f.info.familyName = name; f.info.styleName = "Regular"; f.info.unitsPerEm = 1000 * FEIN
    f.info.ascender = 850 * FEIN; f.info.descender = -150 * FEIN; f.info.capHeight = CAP * FEIN; f.info.xHeight = 480 * FEIN
    i = f.info   # einheitliche Zeilenmaße für alle Systeme
    i.openTypeHheaAscender = i.openTypeOS2TypoAscender = i.openTypeOS2WinAscent = 950 * FEIN
    i.openTypeHheaDescender = i.openTypeOS2TypoDescender = -250 * FEIN; i.openTypeOS2WinDescent = 250 * FEIN
    i.openTypeHheaLineGap = i.openTypeOS2TypoLineGap = 0; i.openTypeOS2Selection = [7]
    nd = f.newGlyph(".notdef"); nd.width = 500 * FEIN; nb = Bau(nd, p)
    nb.poly([(60, 0), (440, 0), (440, CAP), (60, CAP)]); nb.poly([(90, 30), (410, 30), (410, CAP - 30), (90, CAP - 30)], loch=True)
    for gn, (uni, fn) in GLYPHEN.items():
        g = f.newGlyph(gn); g.unicodes = [uni, 0xA0] if gn == "space" else ([uni] + ([ord(chr(uni).lower())] if len(chr(uni).lower()) == 1 and chr(uni).lower() != chr(uni) else [])); g.width = round(FEIN * fn(Bau(g, p)))
    fam = {}
    for gn in GLYPHEN: fam.setdefault(GRUND.get(gn, gn), []).append(gn)
    for (l, r), v in KERN.items():
        for a in fam.get(l, []):
            for c in fam.get(r, []): f.kerning[(a, c)] = v * FEIN
    datei = f"Punze-{ri}-{st}"; ufo = os.path.join(HIER, "quelle", datei + ".ufo")
    if os.path.exists(ufo): shutil.rmtree(ufo)
    f.save(ufo)
    FontProject().run_from_ufos([ufo], output=("ttf",), output_dir=os.path.join(HIER, "ausgabe"), remove_overlaps=True, overlaps_backend="pathops", conversion_error=0.0003)
    ziel = os.path.join(HIER, "ausgabe", datei + ".ttf")
    for kand in (f"{name.replace(' ', '')}-Regular.ttf", datei + "-Regular.ttf"):
        src = os.path.join(HIER, "ausgabe", kand)
        if os.path.exists(src): os.replace(src, ziel)
    t = TTFont(ziel)
    from fontTools.ttLib import newTable   # unhinted: Glättung in allen Größen, Dropout-Kontrolle an
    t["gasp"] = newTable("gasp"); t["gasp"].version = 1; t["gasp"].gaspRange = {0xFFFF: 15}
    from fontTools.ttLib.tables import ttProgram
    t["prep"] = newTable("prep"); t["prep"].program = ttProgram.Program(); t["prep"].program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D]))
    t.save(ziel); t = TTFont(ziel); t.flavor = "woff2"; t.save(ziel.replace(".ttf", ".woff2"))

if __name__ == "__main__":
    import logging; logging.disable(logging.WARNING)
    for ri in (sys.argv[1:] or ["R4"]):
        for st in STUFE: bauen(ri, st)
    print("gebaut:", len(RICHTUNG) * len(STUFE), "Schriften,", len(GLYPHEN), "Glyphen")
