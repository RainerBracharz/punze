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
    out = pathops.Path()
    for t in teile: out.addPath(t)
    out.simplify(fix_winding=True, keep_starting_points=False)
    return out

def rechteck(x0, y0, x1, y1):
    return _poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])

def kurvenflaeche(kontur):
    return _als_pfad(kontur)
