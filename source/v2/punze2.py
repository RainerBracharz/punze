#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Punze 2: Buchstaben als Skelett, Umrisse aus der Spur einer Breitfeder (siehe feder.py).

Regeln, die für alle Zeichen gelten:
1. Eine Feder je Stufe: Breite B, Stärke e, fester Winkel. Der Kontrast folgt nur aus der Strichrichtung.
2. Zwei feste Federhaltungen als benannte Ausnahmen, wie sie Schreiber seit jeher nutzen:
   "steil" (90° minus Grundwinkel) für die dünnen Senkrechten von N und M und für senkrechte
   Serifen; "flach" (0°) für die Diagonale des Z. Keine anderen Winkel.
3. Feste Maße: Stammbreite, Haarstrich, Serifenlänge, Kehlung (Radius) und Überhang sind für alle
   Zeichen einer Stufe gleich.
4. Die Punze: alle Innenräume haben dieselbe straffe Spannung (k = 0,60 statt 0,55 beim Kreis),
   die Buchstaben bleiben schmal. Das ist der bewusste Bruch: ein gestanzter, nicht geschriebener Innenraum.
Aufruf: python punze2.py [ausgabeordner]
"""
import os, sys, math
FEILE = os.environ.get("PUNZE_FEILE", "1") != "0"   # Aussenform gefeilt (PUNZE_FEILE=0 zeigt die reine Federkontur)
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from feder import Feder, Spitzfeder, Pfad, spur, vereinige, rechteck, kurvenflaeche
import pathops

CAP = 700
OV = 12          # Überhang runder und spitzer Formen
# Stammbreite: je Stufe in STUFE (stamm)
SERIFE = 38      # Serife ragt so weit über die Strichkante
SCHNABEL = 64    # Länge senkrechter Serifen an Armen und Bogenenden
PUNZE = 0.72     # Spannung aller Bögen
# Feingehalt: je feiner die Stufe, desto flacher liegt die Feder und desto dünner wird der Haarstrich (585: mindestens 15 Einheiten)
# eng: Zurichtung der hellen Stufen je Seite enger
WERKZEUG = os.environ.get("PUNZE_WERKZEUG", "spitz")
STEMPEL = 3.0    # Exponent der gestempelten Punze in O, Q, 0 (2 = Ellipse wie die Feder, hoeher = flachere Flanken)
TROPFEN = False   # Tropfenenden an J und Ziffern (Spitzfeder 2) verworfen: zweite Formfamilie   # "spitz" (Spitzfeder, ab 2.2) oder "breit" (Breitfeder, 2.0/2.1)
SPITZ = {   # Spitzfeder: Stamm, Haarstrich, Achse; Serifen und senkrechte Sporne sind Haarstriche
    "1000": dict(stamm=70, haar=22, kehle=24, eng=0, kern=1.0),
    "750":  dict(stamm=56, haar=20, kehle=20, eng=-4, kern=1.1),
    "585":  dict(stamm=42, haar=21, kehle=16, eng=-4, kern=1.2),   # Haarstrich und Luft etwas mehr, damit 585 auch kleiner trägt
    "Text": dict(stamm=96, haar=34, kehle=28, eng=2, kern=0.9),   # kräftiger Schnitt für Handy und mittlere Größen
}
STUFE = {
    "1000": dict(winkel=15, staerke=11, kehle=26, stamm=78, eng=0),
    "750":  dict(winkel=10, staerke=8,  kehle=22, stamm=74, eng=-4),
    "585":  dict(winkel=6,  staerke=7,  kehle=18, stamm=70, eng=-8),
    "Text": dict(winkel=15, staerke=14, kehle=28, stamm=96, eng=10),
}
SB = dict(s=56, r=44, d=20, o=34, a=38, k=5)   # k: Innenseite der Klammern (statt Kerning, Ziffern sind tabellarisch)   # Vor- und Nachbreite nach Seitenform: Serife, rund, diagonal, offen, Arm

class Z:
    """Ein Zeichen im Bau."""
    def __init__(self, stufe):
        if WERKZEUG == "spitz":
            st = SPITZ[stufe]; self.f = Spitzfeder(st["stamm"], st["haar"])
            self.steil = Spitzfeder(st["haar"] * 1.15, st["haar"] * 1.15)   # Haarstrich-Feder für N/M-Senkrechte und Sporne
            self.flach = Spitzfeder(st["stamm"], st["haar"], achse=57)        # Z-Diagonale: Druck entlang der Diagonale (klassische Ausnahme)
        else:
            st = STUFE[stufe]; w = st["winkel"]; e = st["staerke"]; r = math.radians(w)
            B = (st["stamm"] - e * math.sin(r)) / math.cos(r)         # Federbreite so, dass eine Senkrechte STAMM breit wird
            self.f = Feder(w, B, e); self.steil = self.f.gedreht(90 - w); self.flach = self.f.gedreht(0)
        self.hx = self.f.halb_x(); self.hy = self.f.halb_y(); self.H = 2 * self.hy; self.kehle = st["kehle"]
        self.teile = []; self.punzen = []; self.unten = -OV; self.oben = CAP + OV
    # ---------------- Grundzüge
    def zug(self, pfad, feder=None, box=None):
        """Ein Federzug. box (x0, y0, x1, y1): Strich dort sauber abschneiden, wo er auf eine Serife oder die Linie trifft."""
        t = spur(pfad, feder or self.f)
        if box:
            t = [pathops.op(vereinige(t), rechteck(*box), pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False)]
        self.teile += t; return pfad
    def gerade(self, p, q, feder=None, box=None): return self.zug(Pfad(*p).l(*q), feder, box)
    def flaeche(self, t):
        if t: self.teile.append(t)
    def kehlung(self, ecke, p1, p2):
        """Optische Korrektur: Kehlung (konkave Ausrundung) in der Ecke zwischen zwei Strichkanten."""
        k = .45; c1 = (p1[0] + (ecke[0] - p1[0]) * k, p1[1] + (ecke[1] - p1[1]) * k); c2 = (p2[0] + (ecke[0] - p2[0]) * k, p2[1] + (ecke[1] - p2[1]) * k)
        self.flaeche(kurvenflaeche([("m", ecke), ("l", p1), ("c", c1, c2, p2)]))
    # ---------------- Kanten eines geraden Strichs
    @staticmethod
    def kanten(p, q, f):
        """Linke und rechte Kante eines geraden Federzugs: Funktionen y -> x."""
        L = math.dist(p, q); t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L); n = (-t[1], t[0])
        if hasattr(f, "versatz"): lo, hi = f.versatz(t)
        else: d = [n[0] * c[0] + n[1] * c[1] for c in f.ecken]; lo, hi = min(d), max(d)
        out = []
        for o in (lo, hi):
            b = (p[0] + n[0] * o, p[1] + n[1] * o)
            out.append((lambda y, b=b: b[0] + (y - b[1]) * t[0] / t[1]) if abs(t[1]) > 1e-9 else (lambda y, b=b: b[0]))
        xa, xb = out[0](p[1]), out[1](p[1]); return (out[0], out[1]) if xa <= xb else (out[1], out[0])
    def lang(self, p, q, f=None, ueber=(80, 80), box=None):
        """Gerader Zug von p nach q, an beiden Enden verlängert (ueber) und durch box beschnitten."""
        L = math.dist(p, q); t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
        a = (p[0] - t[0] * ueber[0], p[1] - t[1] * ueber[0]); b = (q[0] + t[0] * ueber[1], q[1] + t[1] * ueber[1])
        return self.gerade(a, b, f, box)
    def spitze(self, ferne, apex, f=None, aussen="l"):
        """Mittellinie eines Strichs von ferne zur Spitze apex, so dass seine Außenkante genau durch apex läuft."""
        f = f or self.f; x = apex[0]
        for _ in range(8):
            li, re = Z.kanten(ferne, (x, apex[1]), f); k = li if aussen == "l" else re; x += apex[0] - k(apex[1])
        return (x, apex[1])
    # ---------------- Serifen: feste Form, Stärke = Haarstrich, Länge SERIFE, Kehlung je Stufe
    def serife(self, p, q, seiten="lr", oben=False, f=None, linie=None):
        f = f or self.f; li, re = self.kanten(p, q, f); H = self.H
        if linie is None: linie = CAP if oben else 0
        y0, y1 = (linie - H, linie) if oben else (linie, linie + H); ys = y0 if oben else y1; ri = -1 if oben else 1
        xl = li(ys) - (SERIFE if "l" in seiten else 0); xr = re(ys) + (SERIFE if "r" in seiten else 0)
        if "l" not in seiten: xl = min(li(y0), li(y1))
        if "r" not in seiten: xr = max(re(y0), re(y1))
        self.flaeche(rechteck(xl, y0, xr, y1))
        for s, kante in (("l", li), ("r", re)):
            if s not in seiten: continue
            v = -1 if s == "l" else 1; x0 = kante(ys); y2 = ys + ri * self.kehle * 1.2
            self.kehlung((x0, ys), (x0 + v * self.kehle, ys), (kante(y2), y2))
    def stamm(self, x, y0=0, y1=CAP, fuss="lr", kopf="lr", f=None):
        f = f or self.f
        self.lang((x, y0), (x, y1), f, box=(-2000, y0, 4000, y1))
        if fuss: self.serife((x, y0), (x, y1), fuss, f=f, linie=y0)
        if kopf: self.serife((x, y1), (x, y0), kopf, oben=True, f=f, linie=y1)
    def schnabel(self, x, y, ri, laenge=SCHNABEL):
        """Senkrechte Serife: steile Feder, Außenkante bei x, ab y nach oben (ri=1) oder unten (-1). Spitzer Auslauf aus dem Federschnitt."""
        hs = self.steil.halb_x(); xc = x - hs; hy = self.steil.halb_y()
        box = (-2000, y, 4000, 4000) if ri > 0 else (-2000, -4000, 4000, y)
        self.gerade((xc, y - ri * 100), (xc, y + ri * (laenge - hy)), self.steil, box)
    def arm(self, x0, x1, yc, schn=0, ri_x=1):
        """Waagrechter Zug von x0 (Mitte des Stamms) bis zur Außenkante x1; schn: Schnabel nach oben (+1), unten (-1), beide (2)."""
        v = 1 if x1 > x0 else -1
        box = (-2000, -4000, x1, 4000) if v > 0 else (x1, -4000, 4000, 4000)
        self.gerade((x0, yc), (x1 + v * 100, yc), box=box)
        xs = x1 if v > 0 else x1 + 2 * self.steil.halb_x()
        if schn == 2:
            hs = self.steil.halb_x(); L = SCHNABEL * .32
            self.gerade((xs - hs, yc - self.hy - L), (xs - hs, yc + self.hy + L), self.steil)
        elif schn:
            self.schnabel(xs, yc - schn * self.hy, schn, SCHNABEL + self.H)
        for ri in ((1, -1) if schn == 2 else ((schn,) if schn else ())):
            y = yc + ri * self.hy; xi = x1 - v * 2 * self.steil.halb_x()
            self.kehlung((xi, y), (xi - v * self.kehle, y), (xi, y + ri * self.kehle * 1.1))
    # ---------------- Rundungen
    def oval(self, cx, rx, ry, cy=CAP / 2, k=PUNZE):
        p = Pfad(cx + rx, cy)
        p.bogen(cx, cy + ry, False, k).bogen(cx - rx, cy, True, k).bogen(cx, cy - ry, False, k).bogen(cx + rx, cy, True, k)
        self.zug(p)
        a = rx - self.f.stamm / 2; b = ry - self.f.haar / 2
        self.punze(cx - a, cy - b, cx + a, cy + b); return p
    def punze(self, x0, y0, x1, y1, eckig=""):
        """Punze anmelden: Innenraum, der aus dem vollen Rohling ausgestempelt wird.
        Alle Punzen sind derselbe Stempeltyp (Superellipse, Exponent STEMPEL); eckig="l" macht die Seite am Stamm gerade mit scharfen Ecken."""
        self.punzen.append((x0, y0, x1, y1, eckig))
    def ry(self): return CAP / 2 + OV - self.hy   # Mittellinie runder Formen, damit sie oben und unten um OV überstehen


def superellipse(cx, cy, a, b, n, k=240):
    pts = []
    for i in range(k):
        t = 2 * math.pi * i / k; c, s_ = math.cos(t), math.sin(t)
        pts.append((cx + a * math.copysign(abs(c) ** (2 / n), c), cy + b * math.copysign(abs(s_) ** (2 / n), s_)))
    return _poly_(pts)
def stempel(x0, y0, x1, y1, eckig="", n=None, k=240):
    n = n or STEMPEL; cx, cy, a, b = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    p = superellipse(cx, cy, a, b, n, k)
    if "l" in eckig: p = pathops.op(p, rechteck(x0, y0, cx, y1), pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False)
    if "r" in eckig: p = pathops.op(p, rechteck(cx, y0, x1, y1), pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False)
    return p
def _pfad_stuecke(p):
    for c in p.contours:
        q = pathops.Path(); q.addPath(c); q.fillType = pathops.FillType.WINDING
        q = pathops.op(q, q, pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False)
        if abs(q.area) > 1: yield q
def _op(a, b, o): return pathops.op(a, b, o, fix_winding=True, keep_starting_points=False)
def _offen(voll, x0, y0, x1, y1):
    """Liegt in der Punzenflaeche noch Weissraum? Dann ist der Innenraum offen (n, u, C, S ...)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    return abs(_op(rechteck(cx - 3, cy - 3, cx + 3, cy + 3), voll, pathops.PathOp.INTERSECTION).area) < 18
def _offene_seiten(voll, x0, y0, x1, y1):
    """Seiten der Punzenflaeche, an denen der Innenraum nach aussen offen ist: von dort aus trifft ein Strahl
    nach aussen keine Tinte mehr (der mittlere und mindestens 3 von 9 Strahlen)."""
    L = 900; seiten = ""
    for k in "UOLR":
        frei = 0; mitte = False
        for t in [(i + 1) / 10 for i in range(9)]:
            x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t
            r = {"U": rechteck(x - 2, y0 - L, x + 2, y0), "O": rechteck(x - 2, y1, x + 2, y1 + L),
                 "L": rechteck(x0 - L, y - 2, x0, y + 2), "R": rechteck(x1, y - 2, x1 + L, y + 2)}[k]
            if abs(_op(r, voll, pathops.PathOp.INTERSECTION).area) < 1:
                frei += 1; mitte = mitte or abs(t - .5) < .01
        if frei >= 3 and mitte: seiten += k
    return seiten
def _offen_stempeln(voll, x0, y0, x1, y1, eckig, haar):
    """Offener Innenraum (n, u, C, S ...): zuerst voll machen, dann ausschlagen wie bei geschlossenen Punzen.
    Der Stempel laeuft an der offenen Seite gerade hinaus, die Oeffnung bleibt so, wie die Feder sie zieht.
    Er wird nur so gross, dass er der Aussenkante nicht naeher als 0,9 Haarstrich kommt."""
    R = rechteck(x0, y0, x1, y1)
    weiss = sorted(_pfad_stuecke(_op(R, voll, pathops.PathOp.DIFFERENCE)), key=lambda q: -abs(q.area))
    if not weiss: return voll
    F = weiss[0]; offen = _offene_seiten(voll, x0, y0, x1, y1)
    gefuellt = _op(voll, F, pathops.PathOp.UNION)
    rand = pathops.Path(); rand.addPath(gefuellt); rand.stroke(haar * 1.8, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4); rand.convertConicsToQuads()
    rand = _op(rand, voll, pathops.PathOp.INTERSECTION)          # nur Tinte, bis 0,9 Haarstrich hinter der Aussenkante
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    def form(xl, yl, xr, yr, n):
        st = stempel(xl, yl, xr, yr, eckig, n=n); mx, my = (xl + xr) / 2, (yl + yr) / 2
        # zur offenen Seite hin schlaegt der Stempel nur Weissraum aus: dort bleibt die Form der Feder
        for k, r in (("U", rechteck(-9000, -9000, 9000, cy)), ("O", rechteck(-9000, cy, 9000, 9000)),
                     ("L", rechteck(-9000, -9000, cx, 9000)), ("R", rechteck(cx, -9000, 9000, 9000))):
            if k in offen: st = _op(st, _op(_op(r, R, pathops.PathOp.INTERSECTION), voll, pathops.PathOp.DIFFERENCE), pathops.PathOp.UNION)
        return st
    for n in (STEMPEL, 2.8, 2.6, 2.4, 2.2, 2.0):
        st = form(x0, y0, x1, y1, n)
        if abs(_op(st, rand, pathops.PathOp.INTERSECTION).area) < 40.0: break
    st = _op(st, rand, pathops.PathOp.DIFFERENCE)                 # wo es noch zu duenn wuerde, bleibt die Wand stehen
    neu = _op(gefuellt, st, pathops.PathOp.DIFFERENCE)
    # Fuellreste, die an Weissraum ausserhalb der Punzenflaeche grenzen, liegen in der Oeffnung: weg damit
    aussen_weiss = _op(_op(rechteck(-9000, -9000, 9000, 9000), R, pathops.PathOp.DIFFERENCE), voll, pathops.PathOp.DIFFERENCE)
    for rest in _pfad_stuecke(_op(F, st, pathops.PathOp.DIFFERENCE)):
        ring = pathops.Path(); ring.addPath(rest); ring.stroke(8, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4); ring.convertConicsToQuads()
        if abs(_op(ring, aussen_weiss, pathops.PathOp.INTERSECTION).area) > 2:
            neu = _op(neu, rest, pathops.PathOp.DIFFERENCE)
    return neu
def _dreieck_stempel(loch, haar):
    """Dreieckige Punze (A, 4): gerade Flanken wie das Loch, aber gerundete Ecken, so wie ein geschliffener Stempel."""
    from fontTools.pens.recordingPen import RecordingPen
    from feder import _punkt
    pts = []
    for c in loch.contours:
        r = RecordingPen(); c.draw(r); akt = None
        for op, args in r.value:
            if op in ("moveTo", "lineTo"): akt = args[0]; pts.append(akt)
            elif op == "curveTo":
                seg = (akt,) + tuple(args); pts += [_punkt(seg, i / 6) for i in range(1, 7)]; akt = args[-1]
            elif op == "qCurveTo": pts += list(args); akt = args[-1]
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in pts))
    def kreuz(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    h = []
    for teil in (pts, pts[::-1]):
        k = []
        for p in teil:
            while len(k) >= 2 and kreuz(k[-2], k[-1], p) <= 0: k.pop()
            k.append(p)
        h += k[:-1]
    best = None
    for i in range(len(h)):
        for j in range(i + 1, len(h)):
            for k in range(j + 1, len(h)):
                f = abs(kreuz(h[i], h[j], h[k]))
                if best is None or f > best[0]: best = (f, h[i], h[j], h[k])
    _, A, B, C = best
    la = math.dist(B, C); lb = math.dist(A, C); lc = math.dist(A, B); u = la + lb + lc
    ix = (la * A[0] + lb * B[0] + lc * C[0]) / u; iy = (la * A[1] + lb * B[1] + lc * C[1]) / u
    rho = best[0] / u                                      # Inkreisradius (Flaeche*2/Umfang)
    rr = min(haar * .5, rho * .8)   # kleine Rundung, sonst bildet die Spitze in den feinen Staerken einen Knoten
    f = (rho - rr) / rho
    innen = [(ix + (p[0] - ix) * f, iy + (p[1] - iy) * f) for p in (A, B, C)]
    kern = _poly_(innen)
    rund = pathops.Path(); rund.addPath(kern); rund.stroke(2 * rr, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); rund.convertConicsToQuads()
    return _op(_op(kern, rund, pathops.PathOp.UNION), loch, pathops.PathOp.INTERSECTION)
def _flach(p, n=6):
    """Konturen als Punktlisten (Kurven in n Stuecken)."""
    from fontTools.pens.recordingPen import RecordingPen
    from feder import _punkt
    res = []
    for c in p.contours:
        r = RecordingPen(); c.draw(r); akt = None; pts = []
        for op, args in r.value:
            if op in ("moveTo", "lineTo"): akt = args[0]; pts.append(akt)
            elif op == "curveTo":
                seg = (akt,) + tuple(args); pts += [_punkt(seg, i / n) for i in range(1, n + 1)]; akt = args[-1]
            elif op == "qCurveTo": pts += list(args); akt = args[-1]
        if len(pts) > 2: res.append(pts)
    return res
def _ccw(pts):
    a = sum(pts[i][0] * pts[i - 1][1] - pts[i - 1][0] * pts[i][1] for i in range(len(pts)))
    return pts if a < 0 else pts[::-1]
def _schweif(voll, dx, dy):
    """Alles, was von der Tinte aus in Richtung (dx, dy) liegt: Tinte, ins Unendliche verschoben."""
    p = pathops.Path(); p.fillType = pathops.FillType.WINDING
    def poly(pts):
        pts = _ccw(pts); p.moveTo(*pts[0])
        for q in pts[1:]: p.lineTo(*q)
        p.close()
    for pts in _flach(voll):
        for i in range(len(pts)):
            a, b = pts[i - 1], pts[i]
            if abs(a[0] - b[0]) + abs(a[1] - b[1]) < .01: continue
            poly([a, b, (b[0] + dx, b[1] + dy), (a[0] + dx, a[1] + dy)])
    return _op(_op(p, p, pathops.PathOp.UNION), voll, pathops.PathOp.UNION)
def _ring(p, r):
    b = pathops.Path(); b.addPath(p); b.stroke(2 * r, pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4); b.convertConicsToQuads(); return b
def ecken_stempeln(roh, haar):
    """Gegenpunze fuer Buchstaben aus geraden Strichen (H, E, V ...): wie beim Stempelschneiden wird jeder Innenraum
    geschlagen, die Gegenpunze hat gerundete Ecken. Innenraum heisst: links und rechts Tinte, oder oben und unten Tinte.
    Aussen (Feile) bleibt alles scharf."""
    voll = pathops.Path()
    for q in _pfad_stuecke(roh): voll = _op(voll, q, pathops.PathOp.UNION)
    L = 3000
    innen = _op(_op(_schweif(voll, L, 0), _schweif(voll, -L, 0), pathops.PathOp.INTERSECTION),
                _op(_schweif(voll, 0, L), _schweif(voll, 0, -L), pathops.PathOp.INTERSECTION), pathops.PathOp.UNION)
    r = haar * .5
    dick = _op(voll, _ring(voll, r), pathops.PathOp.UNION)
    zu = _op(dick, _ring(dick, r), pathops.PathOp.DIFFERENCE)   # morphologisches Schliessen: Innenecken mit Radius r
    neu = _op(_op(zu, voll, pathops.PathOp.DIFFERENCE), innen, pathops.PathOp.INTERSECTION)
    # (keine Kappung: der Radius ist klein genug, dass spitze Winkel glatt ausgerundet werden)
    # Stueck fuer Stueck anfuegen und pruefen: ein Stueck, das die Flaeche nicht genau um sich selbst vergroessert, ist ein Rechenfehler und faellt weg
    erg = roh
    for q in _pfad_stuecke(neu):
        fa = abs(q.area)
        if fa < 30 or fa > 12 * r * r: continue   # eine Eckrundung ist klein; ein grosses Stueck waere ein Fehler (z. B. ein zugelaufener Bogen)
        try: t = _op(erg, q, pathops.PathOp.UNION)
        except pathops.PathOpsError: continue
        zu_viel = abs(t.area) - abs(erg.area)
        if -1 < zu_viel <= fa + 2: erg = t
    return erg
ZWICKEL = float(os.environ.get("PUNZE_ZWICKEL", "0"))
def ausstempeln(roh, punzen, haar):
    """Rohling voll machen (alle Innenraeume schliessen) und jede Punze ausschlagen.
    Wo eine Punze der Aussenkontur naeher als ein Haarstrich kaeme, wird der Stempel etwas kleiner gemacht."""
    voll = pathops.Path()
    for c in roh.contours:
        q = pathops.Path(); q.addPath(c); q.fillType = pathops.FillType.WINDING
        q = pathops.op(q, q, pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False)
        voll = pathops.op(voll, q, pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False)
    band = pathops.Path(); band.addPath(voll); band.stroke(haar * 1.8, pathops.LineCap.BUTT_CAP, pathops.LineJoin.MITER_JOIN, 4); band.convertConicsToQuads()
    loecher = list(_pfad_stuecke(_op(voll, roh, pathops.PathOp.DIFFERENCE)))
    for (x0, y0, x1, y1, eckig) in punzen:
        if eckig == "dreieck":
            for loch in loecher: voll = _op(voll, _dreieck_stempel(loch, haar), pathops.PathOp.DIFFERENCE)
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if _offen(voll, x0, y0, x1, y1):
            try: voll = _offen_stempeln(voll, x0, y0, x1, y1, eckig, haar)
            except pathops.PathOpsError: pass
            continue
        # zuerst die Schultern runder machen (Exponent senken), erst dann den Stempel verkleinern: so bleiben die Flanken so duenn wie die Feder sie zieht
        versuche = [(1.0, n) for n in (STEMPEL, 2.8, 2.6, 2.4, 2.2, 2.0)] + [(f, 2.0) for f in (.99, .98, .97, .96, .95, .94, .92, .90)]
        for f, n in versuche:
            a, b = (x1 - x0) / 2 * f, (y1 - y0) / 2 * f
            xl = x0 + haar * ZWICKEL if "l" in eckig else cx - a   # gerade Stammseite bleibt am Stamm; ein Rest Wand haelt die Schale am Stamm
            xr = x1 - haar * ZWICKEL if "r" in eckig else cx + a
            st = stempel(xl, cy - b, xr, cy + b, eckig, n=n)
            pruef = st
            if eckig in ("l", "r"):   # an der geraden Stammseite trifft die Schale den Stamm: dieser Zwickel zaehlt nicht als zu duenne Wand
                pruef = _op(st, rechteck(x0 + haar * 6, -4000, 4000, 4000) if eckig == "l" else rechteck(-4000, -4000, x1 - haar * 6, 4000), pathops.PathOp.INTERSECTION)
            if abs(pathops.op(pruef, band, pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False).area) < 40.0: break
        voll = pathops.op(voll, st, pathops.PathOp.DIFFERENCE, fix_winding=True, keep_starting_points=False)
    return voll


# ---------------------------------------------------------------- Diagonalen mit Scheiteln
def _halbebene(kante, links):
    """Fläche links (links=True) oder rechts einer Kante x = kante(y)."""
    a, b = -3000, 3000
    return _poly_([(-9000 if links else 9000, a), (kante(a), a), (kante(b), b), (-9000 if links else 9000, b)])
def _poly_(pts):
    from feder import _poly
    return _poly(pts)
class Diag:
    def __init__(self, a, b, f): self.e = [list(a), list(b)]; self.f = f; self.schnitte = []
    def kante(self, seite): li, re = Z.kanten(tuple(self.e[0]), tuple(self.e[1]), self.f); return li if seite == "l" else re
    def setze(self, ende, seite, punkt):
        """Ende verschieben (waagrecht), bis die Kante seite durch punkt läuft."""
        self.e[ende][1] = punkt[1]
        for _ in range(10): self.e[ende][0] += punkt[0] - self.kante(seite)(punkt[1])
def scheitel(dl, el, dr, er, punkt):
    """Zwei Diagonalen treffen sich in punkt: Außenkante links von dl, rechts von dr laufen durch punkt."""
    for _ in range(4): dl.setze(el, "l", punkt); dr.setze(er, "r", punkt)
    dl.schnitte.append(("r", dr)); dr.schnitte.append(("l", dl))
def diagonalen_zeichnen(z, ds, box=None):
    box = box or (-2000, z.unten, 4000, z.oben)
    for d in ds:
        t = vereinige(spur(Pfad(*_lang(d.e[0], d.e[1])[0]).l(*_lang(d.e[0], d.e[1])[1]), d.f))
        t = pathops.op(t, rechteck(*box), pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False)
        for seite, andere in d.schnitte:   # nicht über die Außenkante des Nachbarn hinaus
            hp = _halbebene(andere.kante(seite), links=(seite == "r"))
            t = pathops.op(t, hp, pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False)
        z.teile.append(t)
def _lang(p, q, u=90):
    L = math.dist(p, q); t = ((q[0] - p[0]) / L, (q[1] - p[1]) / L)
    return (p[0] - t[0] * u, p[1] - t[1] * u), (q[0] + t[0] * u, q[1] + t[1] * u)
def bogenende(z, kurve, xT, rechts_offen, oben, box_y=None):
    """Bogen senkrecht bei xT abschneiden und eine senkrechte Serife (steile Feder) ansetzen,
    die genau an der Außenkante des Bogens beginnt."""
    v = vereinige(spur(kurve, z.f)); hs = z.steil.halb_x()
    keep = (-4000, box_y[0], xT, box_y[1]) if rechts_offen else (xT, box_y[0], 4000, box_y[1])
    v = pathops.op(v, rechteck(*keep), pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False)
    z.teile.append(v)
    xs0, xs1 = (xT - 2 * hs, xT) if rechts_offen else (xT, xT + 2 * hs)
    streifen = pathops.op(v, rechteck(xs0, box_y[0], xs1, box_y[1]), pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False)
    _, y0, _, y1 = streifen.bounds; xc = (xs0 + xs1) / 2
    if oben: t = spur(Pfad(xc, y1 + 100).l(xc, y1 - SCHNABEL - z.H), z.steil); kl = (xs0 - 50, -4000, xs1 + 50, y1)
    else: t = spur(Pfad(xc, y0 - 100).l(xc, y0 + SCHNABEL + z.H), z.steil); kl = (xs0 - 50, y0, xs1 + 50, 4000)
    z.teile.append(pathops.op(vereinige(t), rechteck(*kl), pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False))

def tropfenende(z, kurve, xT, rechts_offen, oben, box_y=None):
    """Spitzfeder: Bogenende als Tropfen (Kugel am Ende des Haarstrichs), wie in der klassizistischen Antiqua.
    Breitfeder: senkrecht abgeschnittenes Ende mit Schnabel (bogenende)."""
    if WERKZEUG != "spitz" or not TROPFEN: return bogenende(z, kurve, xT, rechts_offen, oben, box_y)
    a = kurve.segs[0][0]; e = kurve.segs[-1][3]
    ende = a if box_y[0] <= a[1] <= box_y[1] else e
    z.zug(kurve, box=(-4000, box_y[0], 4000, box_y[1]))
    r_ = z.f.stamm * .56
    nach = kurve.segs[0][1] if ende is a else kurve.segs[-1][2]   # Tropfen sitzt etwas zur Kurve hin versetzt
    d = math.dist(ende, nach) or 1; m = (ende[0] + (nach[0] - ende[0]) / d * r_ * .55, ende[1] + (nach[1] - ende[1]) / d * r_ * .55)
    _scheibe(z, m[0], m[1], r_)
def _scheibe(z, x, y, r):
    k = .5523 * r
    z.flaeche(kurvenflaeche([("m", (x + r, y)), ("c", (x + r, y + k), (x + k, y + r), (x, y + r)), ("c", (x - k, y + r), (x - r, y + k), (x - r, y)),
                             ("c", (x - r, y - k), (x - k, y - r), (x, y - r)), ("c", (x + k, y - r), (x + r, y - k), (x + r, y))]))

# ---------------------------------------------------------------- Buchstaben
# Jede Funktion baut das Skelett und gibt die Seitenformen (links, rechts) zurück.
def g_I(z): z.stamm(0); return "s", "s"
def g_H(z):
    b = 452; z.stamm(0); z.stamm(b); z.gerade((0, CAP * .5), (b, CAP * .5)); return "s", "s"
def g_E(z):
    z.stamm(0, fuss="l", kopf="l"); r = z.hx
    z.arm(0, r + 292, CAP - z.hy, -1); z.arm(0, r + 236, CAP * .5, 2); z.arm(0, r + 318, z.hy, 1); return "s", "a"
def g_F(z):
    z.stamm(0, kopf="l"); r = z.hx
    z.arm(0, r + 292, CAP - z.hy, -1); z.arm(0, r + 228, CAP * .48, 2); return "s", "a"
def g_L(z):
    z.stamm(0, fuss="l"); z.arm(0, z.hx + 300, z.hy, 1); return "s", "a"
def g_T(z):
    a = 270; z.stamm(0, kopf=""); z.arm(0, a, CAP - z.hy, -1); z.arm(0, -a, CAP - z.hy, -1); return "a", "a"

def g_N(z):
    b = 470; s = z.steil; hs = s.halb_x(); z.oben = CAP
    z.stamm(0, kopf="l", f=s); z.stamm(b, y0=-OV, fuss="", f=s)
    d = Diag((0, CAP), (b, 0), z.f)
    for _ in range(4): d.setze(0, "l", (-hs, CAP)); d.setze(1, "r", (b + hs, -OV))
    diagonalen_zeichnen(z, [d], box=(-hs, -OV, b + hs, CAP)); return "s", "s"
def g_M(z):
    b = 600; s = z.steil; hs = s.halb_x(); xm = b / 2 + 6; z.oben = CAP
    z.stamm(0, kopf="l", f=s); z.stamm(b, kopf="r")
    d1 = Diag((0, CAP), (xm, 0), z.f); d2 = Diag((xm, 0), (b, CAP), z.f)
    for _ in range(4):
        d1.setze(0, "l", (-hs, CAP)); d2.setze(1, "r", (b + z.hx, CAP)); scheitel(d1, 1, d2, 0, (xm, -OV)); d1.schnitte = d1.schnitte[-1:]; d2.schnitte = d2.schnitte[-1:]
    diagonalen_zeichnen(z, [d1, d2], box=(-hs, -OV, b + z.hx, CAP)); return "s", "s"
def g_A(z):
    w = 560; z.unten = 0; apex = (w / 2, CAP + OV)
    l = Diag((0, 0), apex, z.f); r = Diag((w, 0), apex, z.f); scheitel(l, 1, r, 1, apex); diagonalen_zeichnen(z, [l, r])
    z.serife((0, 0), tuple(l.e[1])); z.serife((w, 0), tuple(r.e[1]))
    yq = CAP * .30; q = vereinige(spur(Pfad(l.kante("l")(yq), yq).l(r.kante("r")(yq), yq), z.f))
    for hp in (_halbebene(l.kante("l"), False), _halbebene(r.kante("r"), True)): q = pathops.op(q, hp, pathops.PathOp.INTERSECTION)
    z.teile.append(q); z.punze(0, 0, 0, 0, eckig="dreieck"); return "d", "d"
def _v(z, x0, x1, xm, serifen=(True, True)):
    z.oben = CAP; v = (xm, -OV)
    l = Diag((x0, CAP), v, z.f); r = Diag((x1, CAP), v, z.f); scheitel(l, 1, r, 1, v); diagonalen_zeichnen(z, [l, r])
    if serifen[0]: z.serife((x0, CAP), tuple(l.e[1]), oben=True)
    if serifen[1]: z.serife((x1, CAP), tuple(r.e[1]), oben=True)
def g_V(z): _v(z, 0, 540, 270); return "d", "d"
def g_W(z):
    z.oben = CAP; t = (0, 200, 390, 580, 780); f = z.f
    d = [Diag((t[0], CAP), (t[1], 0), f), Diag((t[1], 0), (t[2], CAP * .88), f), Diag((t[2], CAP * .88), (t[3], 0), f), Diag((t[3], 0), (t[4], CAP), f)]
    for _ in range(4):
        for x in d: x.schnitte = []
        scheitel(d[0], 1, d[1], 0, (t[1], -OV)); scheitel(d[1], 1, d[2], 0, (t[2], CAP * .88)); scheitel(d[2], 1, d[3], 0, (t[3], -OV))
    diagonalen_zeichnen(z, d)
    z.serife((t[0], CAP), tuple(d[0].e[1]), oben=True); z.serife((t[4], CAP), tuple(d[3].e[0]), oben=True); return "d", "d"
def g_X(z):
    w = 500; z.unten, z.oben = 0, CAP
    z.lang((0, CAP), (w, 0), box=(-2000, 0, 4000, CAP)); z.lang((w - 12, CAP), (12, 0), box=(-2000, 0, 4000, CAP))
    z.serife((0, CAP), (w, 0), oben=True); z.serife((w - 12, CAP), (12, 0), oben=True)
    z.serife((12, 0), (w - 12, CAP)); z.serife((w, 0), (0, CAP)); return "d", "d"
def g_Y(z):
    w = 540; xm = w / 2; ym = CAP * .40; z.oben = CAP
    l = Diag((0, CAP), (xm, ym - 40), z.f); r = Diag((w, CAP), (xm, ym - 40), z.f)
    diagonalen_zeichnen(z, [l, r], box=(-2000, ym - 30, 4000, CAP))
    z.serife((0, CAP), (xm, ym), oben=True); z.serife((w, CAP), (xm, ym), oben=True)
    z.stamm(xm, 0, ym + 10, kopf=""); return "d", "d"
def g_K(z):
    z.stamm(0); z.unten, z.oben = 0, CAP; xj = 0; yj = CAP * .36; xt = 410
    z.lang((xj, yj), (xt, CAP), box=(z.hx * .3, 0, 4000, CAP)); z.serife((xt, CAP), (xj, yj), oben=True)
    ym = yj + (CAP - yj) * .30; xm = xj + (xt - xj) * .30
    z.lang((xm, ym), (xt + 60, 0), ueber=(0, 80), box=(-2000, 0, 4000, CAP)); z.serife((xt + 60, 0), (xm, ym), "r")
    return "s", "d"
def g_Z(z):
    w = 450; fl = z.f; z.unten, z.oben = 0, CAP   # gleiche Feder wie alle Diagonalen (keine Ausnahme mehr)
    z.arm(w - 40, 0, CAP - z.hy, -1); z.arm(40, w + 16, z.hy, 1)
    d = Diag((0, 0), (w, CAP), fl)
    for _ in range(4): d.setze(0, "l", (0, 0)); d.setze(1, "r", (w, CAP))
    diagonalen_zeichnen(z, [d], box=(0, 0, w, CAP))
    return "o", "a"
def g_O(z):
    rx = 286 - z.hx; z.oval(0, rx, z.ry()); return "r", "r"
def g_Q(z):
    rx = 286 - z.hx; ry = z.ry(); z.oval(0, rx, ry)
    z.zug(Pfad(rx * .15, -OV + z.hy * .6).c((rx * .32, -28), (rx * .48, -52), (rx * .62, -76)))   # Schwanz als ein kurzer Federzug schraeg nach rechts unten
    z.unten = -1000; return "r", "r"
def _bogen_offen_pfad(z, cx, rx, ry, oben_ende, unten_ende, k=PUNZE, cy=CAP / 2):
    """C-Form: von rechts oben über links nach rechts unten (nur die Mittellinie)."""
    p = Pfad(cx + rx * oben_ende[0], cy + ry * oben_ende[1])
    p.c((cx + rx * .80, cy + ry * .96), (cx + rx * .46, cy + ry), (cx, cy + ry))
    p.bogen(cx - rx, cy, True, k).bogen(cx, cy - ry, False, k)
    p.c((cx + rx * .46, cy - ry), (cx + rx * .80, cy - ry * .96), (cx + rx * unten_ende[0], cy + ry * unten_ende[1]))
    return p

def g_C(z):
    rx = 278 - z.hx; ry = z.ry(); cy = CAP / 2
    k = _bogen_offen_pfad(z, 0, rx, ry, (1.10, .62), (1.10, -.62)); xT = rx * .93 + z.hx
    v = bogenende(z, k, xT, True, True, (cy, 2000)); bogenende(z, k, xT + 8, True, False, (-2000, cy))
    a = rx - z.f.stamm / 2; b = ry - z.f.haar / 2; z.punze(-a, cy - b, a, cy + b)
    return "r", "o"
def g_G(z):
    rx = 288 - z.hx; ry = z.ry(); cy = CAP / 2
    k = _bogen_offen_pfad(z, 0, rx, ry, (1.10, .62), (.97, -.55)); xT = rx * .93 + z.hx
    xs = rx * .97; bogenende(z, k, xT, True, True, (cy, 2000)); z.teile.append(pathops.op(vereinige(spur(k, z.f)), rechteck(-4000, -2000, xs + z.hx, cy), pathops.PathOp.INTERSECTION))
    z.stamm(xs, cy - ry * .62, CAP * .45, fuss="", kopf="l")
    a = rx - z.f.stamm / 2; b = ry - z.f.haar / 2; z.punze(-a, cy - b, min(a, xs - z.f.stamm / 2 - 2), cy + b); return "r", "s"
def g_S(z):
    rx = 206; cy = CAP / 2; ry = z.ry(); o = rx * .94; k = PUNZE
    p = Pfad(o * 1.06, cy + ry * .55)
    p.c((o * .86, cy + ry * .96), (o * .44, cy + ry), (0, cy + ry))
    p.bogen(-o + z.hx * .25, CAP * .74, True, k)
    p.c((-o + z.hx * .25, CAP * .60), (-o * .45, CAP * .55), (0, CAP * .5))
    p.c((rx * .50, CAP * .45), (rx - z.hx * .25, CAP * .40), (rx - z.hx * .25, CAP * .25))
    p.bogen(0, cy - ry, False, k)
    p.c((-rx * .46, cy - ry), (-rx * .86, cy - ry * .96), (-rx * 1.08, cy - ry * .55))
    bogenende(z, p, o * .90 + z.hx, True, True, (CAP * .62, 2000))
    bogenende(z, p, -rx * .92 - z.hx, False, False, (-2000, CAP * .38))
    v = vereinige(spur(p, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, CAP * .38, 4000, CAP * .62), pathops.PathOp.INTERSECTION))
    h = z.f.haar / 2; s2 = z.f.stamm / 2
    # z.punze(-o + z.hx * .25 + s2, CAP * .56, o * .55, cy + ry - h)      # obere Punze, rechts offen
    # z.punze(-rx * .55, cy - ry + h, rx - z.hx * .25 - s2, CAP * .44)    # untere Punze, links offen
    return "r", "r"
def _bauch(z, yo, yu, w, k=PUNZE):
    """Halbrunder Bauch rechts am Stamm zwischen den Mittellinien yo (oben) und yu (unten)."""
    ym = (yo + yu) / 2; h = (yo - yu) / 2; g = w * .40
    p = Pfad(0, yo).l(g, yo).c((g + (w - g) * k, yo), (w, ym + h * k), (w, ym)).c((w, ym - h * k), (g + (w - g) * k, yu), (g, yu)).l(0, yu)
    z.zug(p)
    z.punze(z.f.stamm / 2, yu + z.f.haar / 2, w - z.f.stamm / 2, yo - z.f.haar / 2, eckig="l")
def g_D(z):
    z.stamm(0, fuss="l", kopf="l"); _bauch(z, CAP - z.hy, z.hy, 530 - z.hx); return "s", "r"
def g_B(z):
    z.stamm(0, fuss="l", kopf="l"); ym = CAP * .53
    _bauch(z, CAP - z.hy, ym, 380 - z.hx); _bauch(z, ym, z.hy, 432 - z.hx); return "s", "r"
def g_P(z):
    z.stamm(0, kopf="l"); _bauch(z, CAP - z.hy, CAP * .45, 420 - z.hx); return "s", "r"
def g_R(z):
    z.stamm(0, kopf="l"); yu = CAP * .45; _bauch(z, CAP - z.hy, yu, 420 - z.hx); z.unten = 0   # dieselbe Gegenpunze wie P
    xa = 200; z.lang((xa, yu), (470, 0), ueber=(0, 80), box=(-2000, 0, 4000, CAP)); z.serife((470, 0), (xa, yu), "r"); return "s", "d"
def g_U(z):
    b = 452; ry = 250; ya = ry + z.hy - OV
    p = Pfad(0, CAP + 60).l(0, ya).bogen(b / 2, -OV + z.hy, False, PUNZE).bogen(b, ya, True, PUNZE).l(b, CAP + 60)
    z.zug(p, box=(-2000, -100, 4000, CAP)); z.serife((0, CAP), (0, ya), oben=True); z.serife((b, CAP), (b, ya), oben=True)
    y0 = -OV + z.hy + z.f.haar / 2; z.punze(z.f.stamm / 2, y0, b - z.f.stamm / 2, 2 * ya - y0); return "s", "s"
def g_J(z):
    x = 150; ya = 230
    p = Pfad(x, CAP + 60).l(x, ya).bogen(x - 125, -OV + z.hy, False, PUNZE).c((x - 205, -OV + z.hy), (x - 255, 30), (x - 290, 150))
    bogenende(z, p, x - 250 - z.hx * .4, False, False, (-2000, CAP))   # Ende scharf wie C und G
    z.serife((x, CAP), (x, ya), oben=True); z.oben = CAP
    y0 = -OV + z.hy + z.f.haar / 2; z.punze(x - 260, y0, x - z.f.stamm / 2, 2 * ya - y0); return "o", "s"

# ---------------------------------------------------------------- Satzzeichen, Umlaute
def tupfer(z, x, y, g=1.0):
    if isinstance(z.f, Spitzfeder):   # Spitzfeder: runder Punkt, Durchmesser etwas über Stammbreite
        r = max(z.f.stamm, 56) * .62 * g; k = .5523 * r
        z.flaeche(kurvenflaeche([("m", (x + r, y)), ("c", (x + r, y + k), (x + k, y + r), (x, y + r)), ("c", (x - k, y + r), (x - r, y + k), (x - r, y)),
                                 ("c", (x - r, y - k), (x - k, y - r), (x, y - r)), ("c", (x + k, y - r), (x + r, y - k), (x + r, y))])); return
    _tupfer_breit(z, x, y, g)
def _tupfer_breit(z, x, y, g=1.0):
    """Punkt: kurzer Zug quer zur Feder, so lang wie die Feder breit ist (ergibt eine Raute)."""
    r = math.radians(z.f.winkel + 75); L = (z.f.breite - z.f.staerke) * 1.1 * g
    z.gerade((x - math.cos(r) * L / 2, y - math.sin(r) * L / 2), (x + math.cos(r) * L / 2, y + math.sin(r) * L / 2))
def _hoehe_tupfer(z, g=1.0): return (max(z.f.stamm, 56) * .62 * g + 4) if isinstance(z.f, Spitzfeder) else (z.f.breite * .62 * g) * .5 + 6
def s_period(z): tupfer(z, 0, _hoehe_tupfer(z, .9), .9); z.unten = -100; return "o", "o"
def s_comma(z):
    y = _hoehe_tupfer(z, .9); tupfer(z, 0, y, .92); z.zug(Pfad(12, y).c((26, y - 40), (10, -70), (-40, -130))); z.unten = -300; return "o", "o"
def s_colon(z): y = _hoehe_tupfer(z); tupfer(z, 0, y); tupfer(z, 0, CAP * .52); z.unten = -100; return "o", "o"
def s_semicolon(z):
    s_comma(z); tupfer(z, 0, CAP * .52); return "o", "o"
def _strichfeder(z): return Spitzfeder(z.f.stamm * .42, z.f.stamm * .42) if WERKZEUG == "spitz" else None
def s_hyphen(z): z.gerade((0, CAP * .40), (190, CAP * .40), _strichfeder(z)); return "o", "o"
def s_exclam(z):
    z.gerade((0, CAP), (0, CAP * .30)); y = _hoehe_tupfer(z); tupfer(z, 0, y); z.unten = -100; z.oben = CAP; return "o", "o"
def s_question(z):
    p = Pfad(-150, CAP * .80).c((-130, CAP + 20), (170, CAP + 20), (170, CAP * .76)).c((170, CAP * .55), (10, CAP * .50), (10, CAP * .30))
    z.zug(p); tupfer(z, 10, _hoehe_tupfer(z)); z.unten = -100; return "o", "o"
def s_quotesingle(z): z.gerade((0, CAP + 10), (0, CAP * .70)); z.oben = CAP + 10; z.unten = -100; return "o", "o"
def s_quotedbl(z): z.gerade((0, CAP + 10), (0, CAP * .70)); z.gerade((120, CAP + 10), (120, CAP * .70)); z.oben = CAP + 10; z.unten = -100; return "o", "o"

# ---------------------------------------------------------------- Ziffern (alle gleich breit), weitere Zeichen
ZW = 540
def _komma(z, x, y, kopf=False):
    """Komma: Tupfer mit kurzem Schwanz. kopf=True: um 180° gedreht (öffnendes Anführungszeichen)."""
    v = -1 if kopf else 1; tupfer(z, x, y, 1.12)
    z.zug(Pfad(x + v * 12, y).c((x + v * 26, y - v * 40), (x + v * 10, y - v * 70), (x - v * 40, y - v * 130)))
def z_0(z):
    rx = 232 - z.hx; z.oval(0, rx, z.ry(), k=PUNZE); return "z", "z"
def z_1(z):
    z.stamm(0, kopf="", fuss=""); z.oben = CAP; z.unten = 0
    z.lang((-185, CAP - 170), (0, CAP), ueber=(0, 60))
    z.arm(0, -150, z.hy); z.arm(0, 150, z.hy)   # Fuß: füllt die Ziffernbreite
    return "z", "z"
def z_2(z):
    r = 190; ry = z.ry(); cy = CAP * .72; z.unten = 0
    p = Pfad(-r * 1.05, CAP * .66).c((-r * .92, CAP + OV - z.hy + 4), (-r * .3, CAP + OV - z.hy), (0, CAP + OV - z.hy))
    p.c((r * .62, CAP + OV - z.hy), (r - z.hx * .3, CAP * .86), (r - z.hx * .3, CAP * .70))
    p.c((r - z.hx * .3, CAP * .50), (-r * .5, CAP * .30), (-r - 10, -20))
    tropfenende(z, p, -r * .92 - z.hx, False, True, (CAP * .55, 2000))
    v = vereinige(spur(p, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, 0, 4000, CAP * .55), pathops.PathOp.INTERSECTION))
    z.arm(-r - 10, r + 30, z.hy, 1)
    z.punze(-r * .6, CAP * .60, r - z.hx * .3 - z.f.stamm / 2, CAP + OV - z.hy - z.f.haar / 2); return "z", "z"
def z_3(z):
    r = 186; ym = CAP * .54
    p = Pfad(-r * 1.05, CAP * .70).c((-r * .9, CAP + OV - z.hy + 4), (-r * .3, CAP + OV - z.hy), (0, CAP + OV - z.hy))
    p.c((r * .6, CAP + OV - z.hy), (r - z.hx * .4, CAP * .90), (r - z.hx * .4, CAP * .76)).c((r - z.hx * .4, CAP * .62), (r * .3, ym), (-r * .25, ym))
    tropfenende(z, p, -r * .92 - z.hx, False, True, (CAP * .62, 2000))
    v = vereinige(spur(p, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, 0, 4000, CAP * .62), pathops.PathOp.INTERSECTION))
    q = Pfad(-r * .25, ym).c((r * .5, ym), (r + 10 - z.hx * .3, CAP * .44), (r + 10 - z.hx * .3, CAP * .27))
    q.bogen(0, -OV + z.hy, False, PUNZE).c((-r * .5, -OV + z.hy), (-r * .9, -OV + z.hy + 6), (-r * 1.1, CAP * .30))
    tropfenende(z, q, -r * .95 - z.hx, False, False, (-2000, CAP * .40))
    v = vereinige(spur(q, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, CAP * .40, 4000, 2000), pathops.PathOp.INTERSECTION))
    h = z.f.haar / 2; xo = r - z.hx * .4 - z.f.stamm / 2; xu = r + 10 - z.hx * .3 - z.f.stamm / 2
    z.punze(-r * .55, ym + h, xo, CAP + OV - z.hy - h)            # obere Punze
    z.punze(-r * .75, -OV + z.hy + h, xu, ym - h)                 # untere Punze
    return "z", "z"
def z_4(z):
    xs = 110; yq = CAP * .27; z.oben = CAP; z.unten = 0
    z.stamm(xs, 0, CAP, kopf="")
    d = Diag((xs, CAP), (-200, yq), z.f)
    for _ in range(4): d.setze(0, "r", (xs + z.hx, CAP))
    diagonalen_zeichnen(z, [d], box=(-260, yq - z.hy, xs + z.hx, CAP))
    z.gerade((-200, yq), (xs + 120, yq)); z.punze(0, 0, 0, 0, eckig="dreieck"); return "z", "z"
def z_5(z):
    r = 188; xl = -r * .78; yk = CAP * .58
    z.arm(xl - z.hx, r * .92, CAP - z.hy, 1)
    # Schaft: oben bündig mit der Fahne, unten schräg abgeschnitten, parallel zum austretenden Haarstrich
    st = vereinige(spur(Pfad(xl, CAP + 50).l(xl, yk - 120), z.f))
    keil = _poly_([(xl - 400, yk - 40 - 400 * .62), (xl + 400, yk - 40 + 400 * .62), (xl + 400, CAP), (xl - 400, CAP)])
    z.teile.append(pathops.op(st, keil, pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False))
    q = Pfad(xl, yk - 12).c((xl + 50, yk + 22), (-r * .3, yk + 44), (0, yk + 44)).c((r * .7, yk + 40), (r + 10 - z.hx * .3, CAP * .44), (r + 10 - z.hx * .3, CAP * .27))
    q.bogen(0, -OV + z.hy, False, PUNZE).c((-r * .5, -OV + z.hy), (-r * .9, -OV + z.hy + 6), (-r * 1.1, CAP * .30))
    tropfenende(z, q, -r * .95 - z.hx, False, False, (-2000, CAP * .40))
    v = vereinige(spur(q, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, CAP * .40, 4000, 2000), pathops.PathOp.INTERSECTION))
    h = z.f.haar / 2; z.punze(-r * .75, -OV + z.hy + h, r + 10 - z.hx * .3 - z.f.stamm / 2, yk + 44 - h)   # Punze des Bauchs
    return "z", "z"
def z_6(z):
    r = 196 - z.hx; ry = CAP * .30; cy = CAP * .30 + OV * 0 - OV + z.hy + (ry - z.hy) * 0
    cy = ry - OV + z.hy * 0
    z.oval(0, r, ry - z.hy + OV * 0, cy=cy + z.hy * 0)
    p = Pfad(-r, cy).c((-r, CAP * .75), (-r * .4, CAP + OV - z.hy), (r * .2, CAP + OV - z.hy)).c((r * .7, CAP + OV - z.hy), (r * 1.05, CAP * .92), (r * 1.25, CAP * .80))
    tropfenende(z, p, r * .95 + z.hx, True, True, (CAP * .60, 2000))
    v = vereinige(spur(p, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, -2000, 4000, CAP * .60), pathops.PathOp.INTERSECTION))
    return "z", "z"
def z_9(z):
    r = 196 - z.hx; ry = CAP * .30; cy = CAP - ry + OV
    z.oval(0, r, ry, cy=cy)
    p = Pfad(r, cy).c((r, CAP * .25), (r * .4, -OV + z.hy), (-r * .2, -OV + z.hy)).c((-r * .7, -OV + z.hy), (-r * 1.05, CAP * .08), (-r * 1.25, CAP * .20))
    tropfenende(z, p, -r * .95 - z.hx, False, False, (-2000, CAP * .40))
    v = vereinige(spur(p, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, CAP * .40, 4000, 2000), pathops.PathOp.INTERSECTION))
    return "z", "z"
def z_7(z):
    r = 200; z.oben = CAP; z.unten = 0
    z.arm(r - 20, -r, CAP - z.hy, -1)
    d = Diag((r, CAP), (-40, 0), z.f)
    for _ in range(4): d.setze(0, "r", (r + 10, CAP))
    diagonalen_zeichnen(z, [d], box=(-4000, 0, r + 10, CAP)); return "z", "z"
def z_8(z):
    r1 = 172 - z.hx; r2 = 200 - z.hx; ym = CAP * .55
    ry2 = (ym + OV) / 2; ry1 = (CAP + OV - ym) / 2 + z.hy / 2
    z.oval(0, r2, ry2 - z.hy / 2, cy=ym - ry2 + z.hy / 2 - OV + z.hy / 2)
    z.oval(0, r1, ry1 - z.hy / 2 - z.hy / 2, cy=CAP + OV - ry1 + z.hy / 2)
    return "z", "z"
def g_sz(z):
    """ẞ: Stamm, Bogen oben, Diagonale zur Mitte, Bauch unten."""
    z.stamm(0, y1=CAP * .72, kopf="", fuss="l"); z.unten = -OV
    p = Pfad(0, CAP * .72).c((0, CAP * .93), (55, CAP - z.hy), (150, CAP - z.hy)).l(410, CAP - z.hy)   # Versal: gerader Stamm, enge Schulter
    z.zug(p, box=(-4000, -4000, 440, 4000))
    fd = z.f   # gleiche Feder wie alle Diagonalen
    d = Diag((410, CAP - z.hy), (215, CAP * .52), fd); diagonalen_zeichnen(z, [d], box=(-4000, CAP * .50, 430, CAP + OV))
    q = Pfad(215, CAP * .52).c((370, CAP * .52), (470 - z.hx * .3, CAP * .42), (470 - z.hx * .3, CAP * .26))
    q.bogen(285, -OV + z.hy, False, PUNZE).c((230, -OV + z.hy), (190, -OV + z.hy + 4), (168, CAP * .12))
    z.zug(q)
    if WERKZEUG == "spitz" and TROPFEN:
        e = q.segs[-1][3]; n = q.segs[-1][2]; d = math.dist(e, n) or 1; r_ = z.f.stamm * .56
        _scheibe(z, e[0] + (n[0] - e[0]) / d * r_ * .55, e[1] + (n[1] - e[1]) / d * r_ * .55, r_)
    return "s", "r"
def s_euro(z):
    rx = 250 - z.hx; ry = z.ry(); cy = CAP / 2
    k = _bogen_offen_pfad(z, 0, rx, ry, (1.10, .62), (1.10, -.62)); xT = rx * .93 + z.hx
    bogenende(z, k, xT, True, True, (cy, 2000)); bogenende(z, k, xT + 8, True, False, (-2000, cy))
    for y in (CAP * .58, CAP * .42): z.gerade((-rx - 90, y), (rx * .55, y))
    return "o", "o"
def _klammer(ri):
    def f(z):
        z.zug(Pfad(ri * 90, CAP + 90).c((ri * -60, CAP * .75), (ri * -60, CAP * .05), (ri * 90, -150))); z.unten = -1000; z.oben = 2000; return ("o", "k") if ri > 0 else ("k", "o")
    return f
def s_slash(z): z.gerade((0, -60), (300, CAP + 60)); z.unten = -1000; z.oben = 2000; return "o", "o"
def s_endash(z): z.gerade((0, CAP * .40), (420, CAP * .40), _strichfeder(z)); return "o", "o"
def s_quotedblbase(z): _komma(z, 0, _hoehe_tupfer(z)); _komma(z, 130, _hoehe_tupfer(z)); z.unten = -1000; return "d", "d"
def s_quotedblleft(z): _komma(z, 0, CAP - 30, True); _komma(z, 130, CAP - 30, True); z.unten = -1000; z.oben = 2000; return "d", "d"
def s_quotedblright(z): _komma(z, 0, CAP + 10); _komma(z, 130, CAP + 10); z.unten = -1000; z.oben = 2000; return "o", "o"

# ---------------------------------------------------------------- Kleinbuchstaben (Versuch): gleiche Feder, gleiche Punzen
XH = 470; ASC = 750; DESC = -230
def _oben(z): return XH + OV - z.hy
def _unten(z): return -OV + z.hy
def _bogen_n(z, x0, x1):
    """Schulter von n, h, m: aus dem Stamm bei x0 hoch und rund nach x1, dort Stamm zur Linie. Innen gestempelt."""
    t = _oben(z); xm = (x0 + x1) / 2; ys = XH * .50
    z.zug(Pfad(x0, XH * .60).c((x0 + (xm - x0) * .30, t - 26), (x0 + (xm - x0) * .62, t), (xm, t)).bogen(x1, ys, True, PUNZE))
    z.stamm(x1, 0, ys + 2, fuss="lr", kopf="")
    z.punze(x0 + z.f.stamm / 2, 0, x1 - z.f.stamm / 2, t - z.f.haar / 2)
def k_n(z): z.stamm(0, 0, XH, kopf="l"); _bogen_n(z, 0, 380); return "s", "s"
def k_h(z): z.oben = ASC; z.stamm(0, 0, ASC, kopf="l"); _bogen_n(z, 0, 380); return "s", "s"
def k_m(z): z.stamm(0, 0, XH, kopf="l"); _bogen_n(z, 0, 330); _bogen_n(z, 330, 660); return "s", "s"
def k_i(z): z.stamm(0, 0, XH, kopf="l"); tupfer(z, -6, XH + 150, .9); z.oben = 2000; return "s", "s"
def k_u(z):
    b = 380; u = _unten(z); xm = b / 2
    z.stamm(0, XH * .50, XH, fuss="", kopf="l"); z.oben = XH
    z.zug(Pfad(0, XH * .50).bogen(xm, u, False, PUNZE).c((xm + (b - xm) * .38, u), (b - (b - xm) * .30, u + 26), (b, XH * .40)))
    z.stamm(b, 0, XH, fuss="r", kopf="l")
    z.punze(z.f.stamm / 2, u + z.f.haar / 2, b - z.f.stamm / 2, XH); return "s", "s"
def k_o(z): rx = 250 - z.hx; z.oval(0, rx, _oben(z) - XH / 2, XH / 2); return "r", "r"
def _schale(z, x0, w):
    """Runde Schale am Stamm x0 (w > 0 rechts, w < 0 links): Schulter wie n, unten zurück zum Stamm. Innen gestempelt, an der Stammseite eckig."""
    t = _oben(z); u = _unten(z); xm = x0 + w * .50; xa = x0 + w; ym = XH / 2; v = 1 if w > 0 else -1
    z.zug(Pfad(x0, XH * .62).c((x0 + w * .15, t - 26), (x0 + w * .31, t), (xm, t)).bogen(xa, ym, True, PUNZE).bogen(xm, u, False, PUNZE)
          .c((x0 + w * .31, u), (x0 + w * .15, u + 24), (x0, XH * .14)))
    a, b = sorted((x0 + v * z.f.stamm / 2, xa - v * z.f.stamm / 2))
    z.punze(a, u + z.f.haar / 2, b, t - z.f.haar / 2)
def k_b(z): z.oben = ASC; z.stamm(0, 0, ASC, fuss="", kopf="l"); _schale(z, 0, 424 - z.hx); return "s", "r"
def k_r(z):
    t = _oben(z); z.stamm(0, 0, XH, kopf="l")
    z.zug(Pfad(0, XH * .62).c((30, t - 30), (100, t), (170, t)).c((205, t), (232, t - 6), (250, t - 22))); return "s", "a"
def k_a(z):
    b = 380; t = _oben(z); u = _unten(z); yt = XH * .55; xl = 0; xm = (xl + b) / 2 - 20; yc = (yt + u) / 2
    z.stamm(b, 0, XH * .70, fuss="r", kopf="")
    z.zug(Pfad(30, XH * .76).c((70, t + 2), (b - 170, t), (b - 100, t)).c((b - 28, t), (b, XH * .86), (b, XH * .68)))
    z.zug(Pfad(b, yt).l(xm, yt).bogen(xl, yc, True, PUNZE).bogen(xm + 10, u, False, PUNZE).c((xm + 110, u), (b - 20, u + 30), (b, XH * .22)))
    z.punze(xl + z.f.stamm / 2, u + z.f.haar / 2, b - z.f.stamm / 2, yt - z.f.haar / 2, eckig="r"); return "o", "s"
def k_g(z):
    b = 424 - z.hx; z.unten = DESC - 40; xm = b / 2
    z.stamm(b, XH * .10, XH, fuss="", kopf="r"); _schale(z, b, -b)
    z.zug(Pfad(b, XH * .2).l(b, DESC + 150).bogen(xm, DESC + z.hy, False, PUNZE).c((xm - 80, DESC + z.hy), (40, DESC + 30), (14, DESC + 110))); return "r", "s"

def _ry(z): return _oben(z) - XH / 2
def k_c(z):
    rx = 226 - z.hx; ry = _ry(z); cy = XH / 2
    k = _bogen_offen_pfad(z, 0, rx, ry, (1.06, .58), (1.08, -.60), cy=cy); xT = rx * .93 + z.hx
    bogenende(z, k, xT, True, True, (cy, 2000)); z.teile.append(pathops.op(vereinige(spur(k, z.f)), rechteck(-4000, -2000, xT + 30, cy), pathops.PathOp.INTERSECTION))
    a = rx - z.f.stamm / 2; b = ry - z.f.haar / 2; z.punze(-a, cy - b, a, cy + b); return "r", "o"
def k_e(z):
    rx = 236 - z.hx; ry = _ry(z); cy = XH / 2; yb = XH * .52
    z.gerade((-rx, yb), (rx, yb))
    p = Pfad(rx, yb).bogen(0, cy + ry, False, PUNZE).bogen(-rx, cy, True, PUNZE).bogen(0, cy - ry, False, PUNZE).c((rx * .46, cy - ry), (rx * .80, cy - ry * .96), (rx * 1.06, cy - ry * .58))
    z.zug(p); a = rx - z.f.stamm / 2
    z.punze(-a, yb + z.f.haar / 2, a, cy + ry - z.f.haar / 2); return "r", "o"
def k_d(z): b = 424 - z.hx; z.oben = ASC; z.stamm(b, 0, ASC, fuss="r", kopf="l"); _schale(z, b, -b); return "r", "s"
def k_p(z): z.unten = DESC; z.stamm(0, DESC, XH, kopf="l"); _schale(z, 0, 424 - z.hx); return "s", "r"
def k_q(z): b = 424 - z.hx; z.unten = DESC; z.stamm(b, DESC, XH, kopf="r"); _schale(z, b, -b); return "r", "s"
def k_s(z):
    rx = 158; cy = XH / 2; ry = _ry(z); o = rx * .94; k = PUNZE; H = XH
    p = Pfad(o * 1.06, cy + ry * .55)
    p.c((o * .86, cy + ry * .96), (o * .44, cy + ry), (0, cy + ry))
    p.bogen(-o + z.hx * .25, H * .74, True, k)
    p.c((-o + z.hx * .25, H * .60), (-o * .45, H * .55), (0, H * .5))
    p.c((rx * .50, H * .45), (rx - z.hx * .25, H * .40), (rx - z.hx * .25, H * .25))
    p.bogen(0, cy - ry, False, k)
    p.c((-rx * .46, cy - ry), (-rx * .86, cy - ry * .96), (-rx * 1.08, cy - ry * .55))
    bogenende(z, p, o * .90 + z.hx, True, True, (H * .62, 2000))
    bogenende(z, p, -rx * .92 - z.hx, False, False, (-2000, H * .38))
    v = vereinige(spur(p, z.f)); z.teile.append(pathops.op(v, rechteck(-4000, H * .38, 4000, H * .62), pathops.PathOp.INTERSECTION))
    h = z.f.haar / 2; s2 = z.f.stamm / 2
    return "r", "r"   # S-Bogen: Innenraum ist offen und schmal, ein Stempel wuerde nur die Enden anschneiden
def k_l(z): z.oben = ASC; z.stamm(0, 0, ASC, kopf="l"); return "s", "s"
def k_f(z):
    t = ASC + OV - z.hy; z.oben = ASC + OV
    z.stamm(0, 0, ASC - 160, kopf="")
    z.zug(Pfad(0, ASC - 170).bogen(120, t, False, PUNZE).c((170, t), (205, t - 8), (232, t - 34)))
    z.gerade((-100, XH - z.hy), (140, XH - z.hy)); return "s", "k"
def k_t(z):
    u = _unten(z); z.oben = XH + 130
    z.zug(Pfad(0, XH + 200).l(0, 140).bogen(115, u, False, PUNZE).c((160, u), (192, u + 10), (214, u + 40)), box=(-2000, -100, 4000, XH + 130))
    z.gerade((-100, XH - z.hy), (150, XH - z.hy)); return "o", "o"
def k_j(z):
    z.unten = DESC - 20; z.oben = 2000; b = DESC + z.hy
    z.zug(Pfad(0, XH - 1).l(0, DESC + 160).bogen(-105, b, False, PUNZE).c((-150, b), (-185, DESC + 30), (-205, DESC + 90)))
    z.serife((0, XH), (0, 0), "l", oben=True, linie=XH); tupfer(z, -6, XH + 150, .9); return "o", "s"
def k_k(z):
    z.oben = ASC; z.stamm(0, 0, ASC, kopf="l"); z.unten = 0; xj = 0; yj = XH * .34; xt = 330
    z.lang((xj, yj), (xt, XH), box=(z.hx * .3, 0, 4000, XH)); z.serife((xt, XH), (xj, yj), oben=True, linie=XH)
    ym = yj + (XH - yj) * .32; xm = xj + (xt - xj) * .32
    z.lang((xm, ym), (xt + 40, 0), ueber=(0, 80), box=(-2000, 0, 4000, XH)); z.serife((xt + 40, 0), (xm, ym), "r"); return "s", "d"
def _v_klein(z, x0, x1, xm):
    z.oben = XH; v = (xm, -OV)
    l = Diag((x0, XH), v, z.f); r = Diag((x1, XH), v, z.f); scheitel(l, 1, r, 1, v); diagonalen_zeichnen(z, [l, r], box=(-2000, -OV, 4000, XH))
    z.serife((x0, XH), tuple(l.e[1]), oben=True, linie=XH); z.serife((x1, XH), tuple(r.e[1]), oben=True, linie=XH)
def k_v(z): _v_klein(z, 0, 420, 210); return "d", "d"
def k_w(z):
    z.oben = XH; t = (0, 156, 304, 452, 608); f = z.f; ym = XH * .90
    d = [Diag((t[0], XH), (t[1], 0), f), Diag((t[1], 0), (t[2], ym), f), Diag((t[2], ym), (t[3], 0), f), Diag((t[3], 0), (t[4], XH), f)]
    for _ in range(4):
        for x in d: x.schnitte = []
        scheitel(d[0], 1, d[1], 0, (t[1], -OV)); scheitel(d[1], 1, d[2], 0, (t[2], ym)); scheitel(d[2], 1, d[3], 0, (t[3], -OV))
    diagonalen_zeichnen(z, d, box=(-2000, -OV, 4000, XH))
    z.serife((t[0], XH), tuple(d[0].e[1]), oben=True, linie=XH); z.serife((t[4], XH), tuple(d[3].e[0]), oben=True, linie=XH); return "d", "d"
def k_x(z):
    w = 400; z.unten, z.oben = 0, XH; bx = (-2000, 0, 4000, XH)
    z.lang((0, XH), (w, 0), box=bx); z.lang((w - 10, XH), (10, 0), box=bx)
    z.serife((0, XH), (w, 0), oben=True, linie=XH); z.serife((w - 10, XH), (10, 0), oben=True, linie=XH)
    z.serife((10, 0), (w - 10, XH)); z.serife((w, 0), (0, XH)); return "d", "d"
def k_y(z):
    w = 430; xm = 215; z.oben = XH; z.unten = DESC - 20; yf = DESC + 10
    z.lang((0, XH), (xm, 0), box=(-2000, 0, 4000, XH))
    xe = xm - (w - xm) * (0 - yf) / XH * 1.0
    z.lang((w, XH), (xe, yf), box=(-2000, yf, 4000, XH))
    z.serife((0, XH), (xm, 0), oben=True, linie=XH); z.serife((w, XH), (xe, yf), oben=True, linie=XH)
    z.serife((xe, yf), (w, XH), linie=yf); return "d", "d"
def k_z(z):
    w = 370; z.unten, z.oben = 0, XH
    z.arm(w - 36, 0, XH - z.hy, -1); z.arm(36, w + 14, z.hy, 1)
    d = Diag((0, 0), (w, XH), z.f)
    for _ in range(4): d.setze(0, "l", (0, 0)); d.setze(1, "r", (w, XH))
    diagonalen_zeichnen(z, [d], box=(0, 0, w, XH)); return "o", "a"
def k_sz(z):
    """ß: Stamm, Schulter oben, Diagonale zur Mitte, Bauch unten (wie das Versal-ẞ, mit Oberlänge)."""
    t = ASC + OV - z.hy; z.oben = ASC + OV
    z.stamm(0, y1=ASC - 150, kopf="", fuss="l")
    z.zug(Pfad(0, ASC - 150).c((0, ASC - 40), (50, t), (140, t)).l(330, t), box=(-4000, -4000, 360, 4000))
    d = Diag((330, t), (170, XH * .66), z.f); diagonalen_zeichnen(z, [d], box=(-4000, XH * .64, 350, ASC + OV))
    q = Pfad(170, XH * .66).c((310, XH * .66), (400 - z.hx * .3, XH * .54), (400 - z.hx * .3, XH * .34))
    q.bogen(240, -OV + z.hy, False, PUNZE).c((195, -OV + z.hy), (160, -OV + z.hy + 4), (140, XH * .12))
    z.zug(q); return "s", "r"
KLEIN = {"c": k_c, "d": k_d, "e": k_e, "f": k_f, "j": k_j, "k": k_k, "l": k_l, "p": k_p, "q": k_q, "s": k_s, "t": k_t, "v": k_v, "w": k_w, "x": k_x, "y": k_y, "z": k_z, "ß": k_sz, "a": k_a, "b": k_b, "g": k_g, "h": k_h, "i": k_i, "m": k_m, "n": k_n, "o": k_o, "r": k_r, "u": k_u}
ZIFFERN = {str(i): globals()["z_%d" % i] for i in range(10)}

BUCHSTABEN = {c: globals()["g_" + c] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}; BUCHSTABEN["ẞ"] = g_sz; BUCHSTABEN.update(ZIFFERN)
if os.environ.get("PUNZE_KLEIN"): BUCHSTABEN.update(KLEIN)
SATZ = {"€": s_euro, "(": _klammer(1), ")": _klammer(-1), "/": s_slash, "–": s_endash, "„": s_quotedblbase, "“": s_quotedblleft, "”": s_quotedblright, ".": s_period, ",": s_comma, ":": s_colon, ";": s_semicolon, "-": s_hyphen, "!": s_exclam, "?": s_question, "'": s_quotesingle, '"': s_quotedbl}
UMLAUT = {"Ä": "A", "Ö": "O", "Ü": "U", "ä": "a", "ö": "o", "ü": "u"}
UMLAUT_DX = {"A": 0}

# ---------------------------------------------------------------- Zeichen bauen
def zeichen(c, stufe):
    """Liefert (pathops.Path, vorbreite, nachbreite) für das Zeichen c."""
    z = Z(stufe)
    if c == " ": return None, 0, 0
    basis = UMLAUT.get(c, c); fn = BUCHSTABEN.get(basis) or SATZ[basis]
    links, rechts = fn(z)
    roh = vereinige(z.teile)
    if z.punzen and STEMPEL: roh = ausstempeln(roh, z.punzen, z.f.haar); z.teile = [roh]
    elif STEMPEL and basis in BUCHSTABEN:
        try: roh = ecken_stempeln(roh, z.f.haar); z.teile = [roh]
        except pathops.PathOpsError: pass
    if FEILE and basis in BUCHSTABEN:   # wie in der Werkstatt: erst die Gegenpunze schlagen, dann die Aussenform feilen und polieren
        from feile import feilen_zug
        try:
            g = feilen_zug(roh); g = pathops.op(g, g, pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False)
            if abs(abs(g.area) - abs(roh.area)) < .03 * abs(roh.area): roh = g; z.teile = [roh]
        except Exception: pass
    x0, y0, x1, y1 = roh.bounds
    if c in UMLAUT:   # zwei Punkte über der Mitte
        m = (x0 + x1) / 2 + UMLAUT_DX.get(basis, 0); ya = (XH + 135) if basis.islower() else CAP + 98
        for d in (-100, 100): tupfer(z, m + d, ya, .60 if WERKZEUG == "spitz" else .78)
        z.oben = 2000; roh = vereinige(z.teile)
    box = rechteck(-2000, z.unten, 4000, z.oben)
    p = pathops.op(roh, box, pathops.PathOp.INTERSECTION, fix_winding=True, keep_starting_points=False)
    if links == "z":   # Ziffern: eigene Breite (proportional), für Überschriften; gleichmäßiger Lichtraum
        if c == "1": return p, 70, 70
        return p, 36, 36
    e = (SPITZ if WERKZEUG == "spitz" else STUFE)[stufe]["eng"]; return p, SB[links] + e, SB[rechts] + e

ZEICHEN = list("ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜẞ0123456789") + list(SATZ) + (list(KLEIN) + list("äöü") if os.environ.get("PUNZE_KLEIN") else [])

KERN = {("L", "T"): -210, ("T", "T"): -25, ("T", "A"): -115, ("A", "T"): -115, ("L", "A"): -35, ("A", "A"): 20, ("Q", "U"): -20, ("A", "W"): -30, ("W", "A"): -30, ("L", "W"): -60, ("N", "“"): -22, ("N", "”"): -22, ("„", "W"): -40, ("„", "V"): -40,
        ("G", "A"): -10, ("T", "E"): -20, ("S", "T"): -12, ("T", "W"): -10}
for paare, v in (("AV VA", -50), ("AY YA", -75), ("LV LY", -230), ("TR", -25), ("RK", -10), ("PA FA", -160), ("TY YT", -42), ("RA", -10), ("FU", -15), ("FO FC FG", -12), ("DA OA QA AO AQ AC AG", -14), ("TO TC TG OT", -20),
                 ("YO YC YG OY", -26), ("VO VC VG OV", -20), ("KO KC KG", -16), ("LO LC LG", -16), ("DY DV DT DW OW WO", -14), ("XO OX XC", -14), ("RV RY RW", -10), ("RT", -10), ("TJ YJ VJ PJ FJ WJ", -50), ("LB LD LE LF LH LI LK LL LM LN LP LR", -28)):
    for q in paare.split(): KERN.setdefault((q[0], q[1]), v)
for l, v in (("P", -55), ("F", -60), ("V", -50), ("Y", -60), ("W", -40), ("T", -80)):   # zurueckhaltend: im kleinen Satz klebten Punkt und Komma   # keine Ziffern: tabellarisch
    for r in ("period", "comma"): KERN[(l, r)] = v

# Versal vor Kleinbuchstabe: Ueberhang von T V W Y F P und L, gemessen am Weissraum gegen nn (Abstand bleibt mind. 40)
for q, v in {"Fa": -56, "Fc": -44, "Fd": -44, "Fe": -44, "Fg": -44, "Fm": -49, "Fn": -49, "Fo": -45, "Fp": -50, "Fq": -44, "Fr": -49, "Fs": -43, "Fu": -51, "Fv": -52, "Fw": -51, "Fx": -52, "Fy": -51, "Fz": -60, "Lv": -60, "Lw": -57, "Ly": -59, "Pa": -44, "Pc": -37, "Pd": -37, "Pe": -37, "Pg": -37, "Pm": -38, "Pn": -38, "Po": -37, "Pp": -38, "Pq": -37, "Pr": -38, "Ps": -34, "Pu": -38, "Pv": -29, "Pw": -29, "Px": -29, "Py": -29, "Pz": -43, "Ta": -47, "Tc": -45, "Td": -45, "Te": -45, "Tg": -45, "Tm": -51, "Tn": -51, "To": -46, "Tp": -53, "Tq": -45, "Tr": -51, "Ts": -47, "Tu": -58, "Tv": -62, "Tw": -61, "Tx": -58, "Ty": -62, "Tz": -54, "Va": -53, "Vc": -45, "Vd": -46, "Ve": -46, "Vg": -46, "Vm": -53, "Vn": -53, "Vo": -46, "Vp": -53, "Vq": -46, "Vr": -53, "Vs": -48, "Vu": -53, "Vv": -55, "Vw": -53, "Vx": -57, "Vy": -54, "Vz": -56, "Wa": -45, "Wc": -36, "Wd": -37, "We": -37, "Wg": -37, "Wm": -42, "Wn": -42, "Wo": -37, "Wp": -43, "Wq": -37, "Wr": -42, "Ws": -39, "Wu": -44, "Wv": -50, "Ww": -48, "Wx": -51, "Wy": -49, "Wz": -51, "Ya": -52, "Yc": -51, "Yd": -52, "Ye": -52, "Yg": -52, "Ym": -57, "Yn": -57, "Yo": -52, "Yp": -58, "Yq": -52, "Yr": -57, "Ys": -49, "Yu": -60, "Yv": -59, "Yw": -58, "Yx": -56, "Yy": -59, "Yz": -55}.items(): KERN.setdefault((q[0], q[1]), v)

KERN_STUFE = {"750": {("T", "Y"): -35, ("Y", "T"): -35}, "585": {("L", "T"): -190, ("T", "Y"): 0, ("Y", "T"): 0, ("R", "A"): 0, ("R", "Ä"): 0, ("L", "Y"): -235, ("L", "V"): -235, ("L", "A"): -22}}   # Abweichungen je Stufe (Endwert), nach Rainers Wahl

def glyphname(c):
    from fontTools import agl
    return agl.UV2AGL.get(ord(c), f"uni{ord(c):04X}")

def bauen(stufe, ordner):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.cu2quPen import Cu2QuPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    namen = [".notdef", "space"]; cmap = {0x20: "space", 0xA0: "space"}; glyf = {}; breiten = {}
    pen = TTGlyphPen(None); pen.moveTo((50, 0)); pen.lineTo((50, CAP)); pen.lineTo((450, CAP)); pen.lineTo((450, 0)); pen.closePath()
    pen.moveTo((80, 30)); pen.lineTo((420, 30)); pen.lineTo((420, CAP - 30)); pen.lineTo((80, CAP - 30)); pen.closePath()
    glyf[".notdef"] = pen.glyph(); breiten[".notdef"] = (500, 50)
    glyf["space"] = TTGlyphPen(None).glyph(); breiten["space"] = (172, 0)
    for c in ZEICHEN:
        p, sl, sr = zeichen(c, stufe); x0, _, x1, _ = p.bounds; gn = glyphname(c); namen.append(gn)
        if c == "Q": x0, _, x1, _ = zeichen("O", stufe)[0].bounds
        cmap[ord(c)] = gn
        if c.lower() != c and len(c.lower()) == 1: cmap[ord(c.lower())] = gn
        tp = TTGlyphPen(None); dx = sl - x0
        p.draw(Cu2QuPen(TransformPen(tp, (1, 0, 0, 1, dx, 0)), 0.5, reverse_direction=True))
        glyf[gn] = tp.glyph(); breiten[gn] = (round(x1 - x0 + sl + sr), round(sl))
    fb = FontBuilder(1000, isTTF=True); fb.setupGlyphOrder(namen); fb.setupCharacterMap(cmap); fb.setupGlyf(glyf)
    fb.setupHorizontalMetrics(breiten); fb.setupHorizontalHeader(ascent=950, descent=-250)
    fam = f"Punze 2 {stufe}"
    fb.setupNameTable({"familyName": fam, "styleName": "Regular", "version": "Version 2.000 beta", "uniqueFontIdentifier": f"Punze2-{stufe}",
                       "psName": f"Punze2-{stufe}", "fullName": f"Punze 2 {stufe}", "typographicFamily": "Punze 2", "typographicSubfamily": str(stufe), "copyright": "Copyright 2026 Rainer Bracharz", "licenseDescription": "SIL Open Font License 1.1"}, mac=False)
    fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, usWinAscent=950, usWinDescent=250, sCapHeight=CAP, sxHeight=CAP, fsSelection=0x40 | 0x80, ulCodePageRange1=1, version=4)
    fb.setupPost(); fb.setupHead(unitsPerEm=1000)
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import ttProgram
    gasp = newTable("gasp"); gasp.gaspRange = {0xFFFF: 0x000F}; fb.font["gasp"] = gasp
    prep = newTable("prep"); prep.program = ttProgram.Program(); prep.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"]); fb.font["prep"] = prep
    from fontTools.misc.timeTools import timestampNow; fb.updateHead(fontRevision=2.0, created=timestampNow(), modified=timestampNow())
    gl = {c: glyphname(c) for c in ZEICHEN}; gl.update({"period": "period", "comma": "comma"})
    fam_ = {}
    for c in ZEICHEN: fam_.setdefault(UMLAUT.get(c, c), []).append(glyphname(c))
    zeilen = []; kf = SPITZ[stufe].get("kern", 1.0) if WERKZEUG == "spitz" else 1.0
    for (l, r), v0 in KERN.items():
        v = KERN_STUFE.get(stufe, {}).get((l, r), v0 * kf) / kf if kf else v0
        if r in ("period", "comma") and kf > 1: v = v / kf   # Satzzeichen in den feinen Stufen nicht staerker unterschneiden
        for a in fam_.get(l, [l] if l in ("period", "comma") else []):
            for b in fam_.get(r, [r] if r in ("period", "comma") else []): zeilen.append(f"pos {a} {b} {round(v * kf)};")
    addOpenTypeFeaturesFromString(fb.font, "feature kern {\n" + "\n".join(zeilen) + "\n} kern;\n")
    os.makedirs(ordner, exist_ok=True); ziel = os.path.join(ordner, f"Punze2-{stufe}.ttf"); fb.save(ziel)
    t = fb.font; t.flavor = "woff2"; t.save(ziel.replace(".ttf", ".woff2")); return ziel

if __name__ == "__main__":
    ordner = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, "..", "..", "fonts", "v2-spitz" if WERKZEUG == "spitz" else "v2")
    for st in STUFE: print(bauen(st, ordner))
