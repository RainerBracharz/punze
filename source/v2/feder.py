# -*- coding: utf-8 -*-
"""Punze 2: das Werkzeug.

Jeder Buchstabe ist ein Skelett aus Mittellinien (kubische Béziers). Die Umrisse entstehen,
indem eine Breitfeder (ein flaches Rechteck, Breite B, Stärke e) mit festem Winkel jede
Mittellinie entlangfährt (Translation nach Noordzij). Dick und Dünn sind damit keine
Eigenschaft eines Strichs mehr, sondern folgen allein aus seiner Richtung relativ zur Feder.

Rechnung: Die Bahn einer Federkante entlang einer Kurve ist die um den Kantenvektor
verschobene Kurve, also wieder eine exakte Bézierkurve. Die Kurve wird dort geteilt, wo ihre
Tangente parallel zu einer Federkante liegt; zwischen diesen Stellen ist die überstrichene
Fläche jeder Kante ein einfaches Band. Alle Bänder und die Federabdrücke an den Teilstellen
werden mit skia-pathops vereinigt.
"""
import math
import pathops

# ---------------------------------------------------------------- Feder
class Feder:
    def __init__(self, winkel, breite, staerke):
        self.winkel, self.breite, self.staerke = winkel, breite, staerke
        w = math.radians(winkel)
        self.a = (breite / 2 * math.cos(w), breite / 2 * math.sin(w))       # halbe Federbreite
        self.u = (-staerke / 2 * math.sin(w), staerke / 2 * math.cos(w))    # halbe Federstärke
        a, u = self.a, self.u
        self.ecken = [(a[0] + u[0], a[1] + u[1]), (-a[0] + u[0], -a[1] + u[1]), (-a[0] - u[0], -a[1] - u[1]), (a[0] - u[0], a[1] - u[1])]
    def gedreht(self, winkel):
        return Feder(winkel, self.breite, self.staerke)
    def strichbreite(self, richtung_grad):
        """Breite eines geraden Strichs in Richtung richtung_grad (quer zur Laufrichtung gemessen)."""
        r = math.radians(richtung_grad); n = (-math.sin(r), math.cos(r))
        d = [n[0] * c[0] + n[1] * c[1] for c in self.ecken]; return max(d) - min(d)
    def halb_x(self): return max(abs(c[0]) for c in self.ecken)   # halbe Breite eines senkrechten Strichs
    def halb_y(self): return max(abs(c[1]) for c in self.ecken)   # halbe Höhe eines waagrechten Strichs

# ---------------------------------------------------------------- Pfade
def _lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)

class Pfad:
    """Mittellinie als Folge kubischer Segmente. l(): Gerade, c(): Kurve, bogen(): Viertelbogen."""
    def __init__(self, x, y):
        self.segs = []; self.akt = (x, y)
    def l(self, x, y):
        q = (x, y); self.segs.append((self.akt, _lerp(self.akt, q, 1 / 3), _lerp(self.akt, q, 2 / 3), q)); self.akt = q; return self
    def c(self, c1, c2, q):
        self.segs.append((self.akt, tuple(c1), tuple(c2), tuple(q))); self.akt = tuple(q); return self
    def bogen(self, x, y, waag_zuerst, k=0.56):
        """Viertelbogen zum Punkt (x, y). waag_zuerst: Tangente am Anfang waagrecht, sonst senkrecht. k: Spannung (0,552 = Kreis)."""
        p = self.akt; q = (x, y); dx, dy = q[0] - p[0], q[1] - p[1]
        if waag_zuerst: c1 = (p[0] + k * dx, p[1]); c2 = (q[0], q[1] - k * dy)
        else: c1 = (p[0], p[1] + k * dy); c2 = (q[0] - k * dx, q[1])
        return self.c(c1, c2, q)

# ---------------------------------------------------------------- Bézier-Hilfen
def _teile(seg, t):
    p0, p1, p2, p3 = seg
    a = _lerp(p0, p1, t); b = _lerp(p1, p2, t); c = _lerp(p2, p3, t); d = _lerp(a, b, t); e = _lerp(b, c, t); f = _lerp(d, e, t)
    return (p0, a, d, f), (f, e, c, p3)

def _kreuz(a, b): return a[0] * b[1] - a[1] * b[0]

def _parallelstellen(seg, richtung):
    p0, p1, p2, p3 = seg
    A = (p1[0] - p0[0], p1[1] - p0[1]); B = (p2[0] - p1[0], p2[1] - p1[1]); C = (p3[0] - p2[0], p3[1] - p2[1])
    al, be, ga = _kreuz(A, richtung), _kreuz(B, richtung), _kreuz(C, richtung)
    qa = al - 2 * be + ga; qb = -2 * al + 2 * be; qc = al; ts = []
    if abs(qa) < 1e-9:
        if abs(qb) > 1e-9: ts = [-qc / qb]
    else:
        D = qb * qb - 4 * qa * qc
        if D >= 0:
            r = math.sqrt(D); ts = [(-qb - r) / (2 * qa), (-qb + r) / (2 * qa)]
    return [t for t in ts if 1e-4 < t < 1 - 1e-4]

def _stuecke(seg, richtungen):
    ts = sorted({round(t, 6) for r in richtungen for t in _parallelstellen(seg, r)})
    out = []; rest = seg; t0 = 0.0
    for t in ts:
        a, rest = _teile(rest, (t - t0) / (1 - t0)); out.append(a); t0 = t
    out.append(rest); return out

def _punkt(seg, t):
    m = 1 - t; p0, p1, p2, p3 = seg
    return tuple(m**3 * p0[j] + 3 * m * m * t * p1[j] + 3 * m * t * t * p2[j] + t**3 * p3[j] for j in (0, 1))

def _flaeche(kontur):
    """kontur: Liste von ("l", p) / ("c", c1, c2, p) ab Startpunkt; Fläche über Abtastung."""
    pts = []; akt = kontur[0][1]
    for el in kontur[1:]:
        if el[0] == "l": pts.append(el[1]); akt = el[1]
        else:
            seg = (akt, el[1], el[2], el[3])
            for i in range(1, 9): pts.append(_punkt(seg, i / 8))
            akt = el[3]
    pts = [kontur[0][1]] + pts
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])) / 2

def _verschieben(seg, v): return tuple((p[0] + v[0], p[1] + v[1]) for p in seg)

def _als_pfad(kontur):
    """Kontur (ohne Ausrichtung) -> pathops.Path mit Füllung ungleich null, bereinigt."""
    if abs(_flaeche(kontur)) < 0.05: return None
    p = pathops.Path(); pen = p.getPen(); pen.moveTo(kontur[0][1])
    for el in kontur[1:]:
        if el[0] == "l": pen.lineTo(el[1])
        else: pen.curveTo(el[1], el[2], el[3])
    pen.closePath()
    try: p.simplify(fix_winding=True, keep_starting_points=False)
    except pathops.PathOpsError: return None
    return p

def _poly(pts):
    return _als_pfad([("m", pts[0])] + [("l", q) for q in pts[1:]])

def spur(pfad, feder):
    """Die von der Feder entlang des Pfads überstrichene Fläche als Liste von pathops-Pfaden."""
    teile = []; kanten = list(zip(feder.ecken, feder.ecken[1:] + feder.ecken[:1]))
    richt = [(feder.a[0], feder.a[1]), (feder.u[0], feder.u[1])]
    stellen = []
    for seg in pfad.segs:
        for st in _stuecke(seg, richt):
            if math.dist(st[0], st[3]) + math.dist(st[0], st[1]) + math.dist(st[2], st[3]) < 0.3: continue
            stellen.append(st[0]); stellen.append(st[3])
            for c0, c1 in kanten:
                a = _verschieben(st, c0); b = _verschieben(st, c1)
                k = [("m", a[0]), ("c", a[1], a[2], a[3]), ("l", b[3]), ("c", b[2], b[1], b[0])]
                q = _als_pfad(k)
                if q: teile.append(q)
    for s in stellen:   # Federabdrücke an allen Teilstellen
        q = _poly([(s[0] + c[0], s[1] + c[1]) for c in feder.ecken])
        if q: teile.append(q)
    return teile

def vereinige(teile):
    """Vereinigung als echte Boolesche Operation (jedes Teil für sich, damit gegenläufige Konturen sich nicht aufheben)."""
    from functools import reduce
    teile = [t for t in teile if t is not None]
    if not teile: return pathops.Path()
    return reduce(lambda a, b: pathops.op(a, b, pathops.PathOp.UNION, fix_winding=True, keep_starting_points=False), teile)

def rechteck(x0, y0, x1, y1):
    return _poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def kurvenflaeche(kontur):
    return _als_pfad(kontur)

# ---------------------------------------------------------------- Spitzfeder (Expansion)
class Spitzfeder:
    """Spitzfeder mit fester, fast senkrechter Achse: die Strichbreite hängt nur von der Strichrichtung ab.
    w(phi) = haar + (stamm - haar) * min(1, f(phi) / f(90°)),  f(phi) = ((1 + cos 2(phi - achse)) / 2) ** p
    Senkrechte bekommen die volle Stammbreite, Waagrechte den Haarstrich, Diagonalen von links oben nach
    rechts unten sind kräftig, von links unten nach rechts oben fein (Achse leicht nach rechts geneigt)."""
    def __init__(self, stamm, haar, achse=90, p=3.0):
        self.stamm, self.haar, self.achse, self.p = stamm, haar, achse, p
        self.winkel = 0; self.breite = stamm; self.staerke = haar
    def _f(self, phi): return ((1 + math.cos(2 * math.radians(phi - self.achse))) / 2) ** self.p
    def w(self, phi):
        if self.stamm == self.haar: return self.haar
        return self.haar + (self.stamm - self.haar) * self._f(phi)
    def strichbreite(self, richtung_grad): return self.w(richtung_grad)
    def halb_x(self): return self.w(90) / 2
    def halb_y(self): return self.w(0) / 2
    def versatz(self, t):
        """Für gerade Striche mit Richtung t: (min, max) Abstand der Kanten von der Mittellinie."""
        phi = math.degrees(math.atan2(t[1], t[0])); h = self.w(phi) / 2; return (-h, h)

def _anpassen(pts, T0, T3):
    """Eine kubische Bézierkurve durch Punkte (Endpunkte und Endtangenten fest, Längen nach kleinsten Quadraten)."""
    P0, P3 = pts[0], pts[-1]
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + math.dist(a, b))
    if L[-1] < 1e-6: return (P0, P0, P3, P3)
    us = [l / L[-1] for l in L]
    c11 = c12 = c22 = x1 = x2 = 0.0
    for u, q in zip(us, pts):
        b0, b1, b2, b3 = (1 - u) ** 3, 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u), u ** 3
        A1 = (T0[0] * b1, T0[1] * b1); A2 = (-T3[0] * b2, -T3[1] * b2)
        r = (q[0] - (P0[0] * (b0 + b1) + P3[0] * (b2 + b3)), q[1] - (P0[1] * (b0 + b1) + P3[1] * (b2 + b3)))
        c11 += A1[0] ** 2 + A1[1] ** 2; c12 += A1[0] * A2[0] + A1[1] * A2[1]; c22 += A2[0] ** 2 + A2[1] ** 2
        x1 += A1[0] * r[0] + A1[1] * r[1]; x2 += A2[0] * r[0] + A2[1] * r[1]
    det = c11 * c22 - c12 * c12; ch = math.dist(P0, P3)
    a = b = ch / 3
    if abs(det) > 1e-9:
        a = (x1 * c22 - x2 * c12) / det; b = (c11 * x2 - c12 * x1) / det
    if not (0 < a < 1.5 * ch + 1) or not (0 < b < 1.5 * ch + 1): a = b = ch / 3
    return (P0, (P0[0] + T0[0] * a, P0[1] + T0[1] * a), (P3[0] - T3[0] * b, P3[1] - T3[1] * b), P3)

def _ableitung(seg, t):
    m = 1 - t; p0, p1, p2, p3 = seg
    return tuple(3 * m * m * (p1[j] - p0[j]) + 6 * m * t * (p2[j] - p1[j]) + 3 * t * t * (p3[j] - p2[j]) for j in (0, 1))

def _kante(seg, feder, t, s):
    """Punkt der linken (s=1) oder rechten (s=-1) Kante bei t."""
    tt = min(max(t, 1e-4), 1 - 1e-4)
    p = _punkt(seg, t); d = _ableitung(seg, tt)
    L = math.hypot(*d) or 1; nx, ny = -d[1] / L, d[0] / L
    h = feder.w(math.degrees(math.atan2(d[1], d[0]))) / 2 * s
    return (p[0] + nx * h, p[1] + ny * h)

def _tangente(seg, feder, t, s):
    e = 1e-4
    a = _kante(seg, feder, max(t - e, 0), s); b = _kante(seg, feder, min(t + e, 1), s)
    d = math.dist(a, b) or 1e-9
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)

def spur_spitz(pfad, feder, teile_je_seg=6, n=12):
    out = []
    for seg in pfad.segs:
        if math.dist(seg[0], seg[3]) + math.dist(seg[0], seg[1]) + math.dist(seg[2], seg[3]) < 0.3: continue
        gerade = abs((seg[1][0]-seg[0][0])*(seg[3][1]-seg[0][1]) - (seg[1][1]-seg[0][1])*(seg[3][0]-seg[0][0])) < 1e-3 and \
                 abs((seg[2][0]-seg[0][0])*(seg[3][1]-seg[0][1]) - (seg[2][1]-seg[0][1])*(seg[3][0]-seg[0][0])) < 1e-3
        T = 1 if gerade else teile_je_seg
        seiten = []
        for s in (1, -1):
            kurven = []
            for j in range(T):
                t0, t1 = j / T, (j + 1) / T
                pts = [_kante(seg, feder, t0 + (t1 - t0) * i / n, s) for i in range(n + 1)]
                if gerade: kurven.append((pts[0], pts[0], pts[-1], pts[-1])); continue
                kurven.append(_anpassen(pts, _tangente(seg, feder, t0, s), _tangente(seg, feder, t1, s)))
            seiten.append(kurven)
        li, re = seiten
        k = [("m", li[0][0])]
        for c in li: k.append(("c", c[1], c[2], c[3]))
        k.append(("l", re[-1][3]))
        for c in reversed(re): k.append(("c", c[2], c[1], c[0]))
        q = _als_pfad(k)
        if q: out.append(q)
    # Gelenke: an inneren Segmentgrenzen eine Scheibe in der kleineren der beiden Strichbreiten,
    # damit an Knicken des Skeletts keine Haarfugen bleiben
    segs = [s_ for s_ in pfad.segs if math.dist(s_[0], s_[3]) + math.dist(s_[0], s_[1]) + math.dist(s_[2], s_[3]) >= 0.3]
    paare = list(zip(segs, segs[1:]))
    if len(segs) > 1:   # geschlossene, glatte Wege (Ovale)
        ta = _ableitung(segs[-1], 1 - 1e-4); tb = _ableitung(segs[0], 1e-4)
        na, nb = math.hypot(*ta) or 1, math.hypot(*tb) or 1
        if (ta[0] * tb[0] + ta[1] * tb[1]) / (na * nb) > 0.95: paare.append((segs[-1], segs[0]))
    for A, B in paare:
        if math.dist(A[3], B[0]) > 0.5: continue
        ha = math.dist(_kante(A, feder, 1, 1), A[3]); hb = math.dist(_kante(B, feder, 0, 1), B[0])
        r = min(ha, hb) * 0.98
        if r < 1: continue
        cx, cy = A[3]
        q = _poly([(cx + r * math.cos(2 * math.pi * i / 24), cy + r * math.sin(2 * math.pi * i / 24)) for i in range(24)])
        if q: out.append(q)
    return out

_spur_breit = spur
def spur(pfad, feder):
    if isinstance(feder, Spitzfeder): return spur_spitz(pfad, feder)
    return _spur_breit(pfad, feder)
