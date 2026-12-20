"""Feile: die Aussenform wird so nachgebaut, wie ein Stempelschneider sie gefeilt haette.
Er hatte nur wenige Feilen: flache fuer Geraden und halbrunde mit festen Rundungen fuer Boegen.
Jede Kontur wird deshalb in Stuecke zerlegt, die entweder gerade sind oder ein Kreisbogen mit einem
der festen Feilenradien. Ecken bleiben scharf, Uebergaenge zwischen den Stuecken sind die Spuren der Feile."""
import math
import pathops
from fontTools.pens.recordingPen import RecordingPen

RADIEN = tuple(round(20 * 1.25 ** i) for i in range(21))   # ein Satz halbrunder Feilen, 20 bis 1700 Einheiten
TOL = 3.0                                  # wie genau gefeilt wird
ECKE = 28                                  # ab diesem Knick (Grad) ist es eine Ecke, keine Rundung

def _bez(p0, p1, p2, p3, t):
    u = 1 - t
    return (u**3*p0[0] + 3*u*u*t*p1[0] + 3*u*t*t*p2[0] + t**3*p3[0], u**3*p0[1] + 3*u*u*t*p1[1] + 3*u*t*t*p2[1] + t**3*p3[1])

def _dicht(cont, schritt=4.0):
    r = RecordingPen(); cont.draw(r); pts = []; akt = None
    for op, args in r.value:
        if op == "moveTo": akt = args[0]; pts.append(akt)
        elif op == "lineTo":
            b = args[0]; n = max(1, int(math.dist(akt, b) / schritt))
            pts += [(akt[0] + (b[0] - akt[0]) * i / n, akt[1] + (b[1] - akt[1]) * i / n) for i in range(1, n + 1)]; akt = b
        elif op == "curveTo":
            p1, p2, p3 = args; l = math.dist(akt, p1) + math.dist(p1, p2) + math.dist(p2, p3); n = max(2, int(l / schritt))
            pts += [_bez(akt, p1, p2, p3, i / n) for i in range(1, n + 1)]; akt = p3
        elif op == "qCurveTo":
            for b in args:
                pts.append(b); akt = b
        elif op == "closePath":
            b = pts[0]; n = max(1, int(math.dist(akt, b) / schritt))
            pts += [(akt[0] + (b[0] - akt[0]) * i / n, akt[1] + (b[1] - akt[1]) * i / n) for i in range(1, n)]
    out = []
    for p in pts:
        if not out or math.dist(out[-1], p) > .2: out.append(p)
    if len(out) > 2 and math.dist(out[0], out[-1]) < .2: out.pop()
    return out

def _winkel(a, b, c):
    v1 = (b[0] - a[0], b[1] - a[1]); v2 = (c[0] - b[0], c[1] - b[1])
    l1 = math.hypot(*v1); l2 = math.hypot(*v2)
    if l1 < 1e-6 or l2 < 1e-6: return 0
    x = max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (l1 * l2)))
    return math.degrees(math.acos(x))

def _ecken(pts):
    n = len(pts); res = []
    for i in range(n):
        a = pts[i - 2]; b = pts[i]; c = pts[(i + 2) % n]
        if _winkel(a, b, c) > ECKE: res.append(i)
    # benachbarte Eckpunkte zusammenfassen: den schaerfsten behalten
    gut = []
    for i in res:
        if gut and (i - gut[-1]) <= 3:
            if _winkel(pts[i - 1], pts[i], pts[(i + 1) % n]) > _winkel(pts[gut[-1] - 1], pts[gut[-1]], pts[(gut[-1] + 1) % n]): gut[-1] = i
        else: gut.append(i)
    if len(gut) > 1 and gut[0] + n - gut[-1] <= 3: gut.pop()
    return gut

def _passt_gerade(run, tol=0.6):
    a, b = run[0], run[-1]; l = math.dist(a, b)
    if l < 1e-6: return False
    return all(abs((b[0] - a[0]) * (a[1] - p[1]) - (a[0] - p[0]) * (b[1] - a[1])) / l <= tol for p in run)

def _bogen(run):
    """Bogen mit einem Feilenradius durch Anfang und Ende des Laufs, der alle Punkte trifft; sonst None."""
    a, b = run[0], run[-1]; c = math.dist(a, b)
    if c < 4: return None
    m = run[len(run) // 2]
    # Seite der Kruemmung
    s = (b[0] - a[0]) * (m[1] - a[1]) - (b[1] - a[1]) * (m[0] - a[0])
    beste = None
    for R in RADIEN:
        if R * 2 < c: continue
        h = math.sqrt(max(0, R * R - c * c / 4)); mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        nx, ny = -(b[1] - a[1]) / c, (b[0] - a[0]) / c
        for k in (1, -1):        # kleiner Bogen (Mittelpunkt gegenueber der Ausbuchtung)
            cx, cy = mx + nx * h * k, my + ny * h * k
            # der Mittelpunkt liegt auf der Seite, zu der sich der Lauf kruemmt
            sc = (b[0] - a[0]) * (cy - a[1]) - (b[1] - a[1]) * (cx - a[0])
            if s * sc <= 0 and abs(s) > 1e-6: continue
            f = max(abs(math.dist(p, (cx, cy)) - R) for p in run)
            if f <= TOL and (beste is None or f < beste[0]): beste = (f, R, (cx, cy))
    return beste

def _bogen_kubik(pen, a, b, M, R, mitte=None):
    a0 = math.atan2(a[1] - M[1], a[0] - M[0]); a1 = math.atan2(b[1] - M[1], b[0] - M[0])
    cr = (a[0] - M[0]) * (b[1] - M[1]) - (a[1] - M[1]) * (b[0] - M[0])
    d = (a1 - a0) % (2 * math.pi)          # gegen den Uhrzeigersinn
    if mitte is not None:                  # die Richtung nehmen, deren Bogenmitte am Lauf liegt
        def mp(dd): t = a0 + dd / 2; return (M[0] + R * math.cos(t), M[1] + R * math.sin(t))
        if math.dist(mp(d - 2 * math.pi), mitte) < math.dist(mp(d), mitte): d -= 2 * math.pi
    elif cr < 0: d -= 2 * math.pi
    n = max(1, int(math.ceil(abs(d) / (math.pi / 2)))); st = d / n; k = 4 / 3 * math.tan(st / 4)
    t0 = a0
    for i in range(n):
        t1 = t0 + st
        p0 = (M[0] + R * math.cos(t0), M[1] + R * math.sin(t0)); p3 = (M[0] + R * math.cos(t1), M[1] + R * math.sin(t1))
        p1 = (p0[0] - k * R * math.sin(t0), p0[1] + k * R * math.cos(t0)); p2 = (p3[0] + k * R * math.sin(t1), p3[1] - k * R * math.cos(t1))
        if i == n - 1: p3 = b
        pen.curveTo(p1, p2, p3); t0 = t1

def _feile_lauf(pen, run):
    """Lauf zwischen zwei Ecken in Stuecke zerlegen: gerade nur, wo es wirklich gerade ist (flache Feile),
    sonst der laengste Bogen mit einem festen Feilenradius (halbrunde Feile)."""
    i = 0; n = len(run)
    while i < n - 1:
        best = None
        j = i + 2
        while j < n:
            r = run[i:j + 1]
            if _passt_gerade(r): best = (j, "l", None)
            else:
                bg = _bogen(r)
                if bg: best = (j, "b", bg)
                elif best is not None and j - best[0] > 6: break
            j += 1
        if best is None: pen.lineTo(run[i + 1]); i += 1; continue
        j, art, bg = best
        if art == "l": pen.lineTo(run[j])
        else: _bogen_kubik(pen, run[i], run[j], bg[2], bg[1], run[(i + j) // 2])
        i = j

def feilen(path):
    neu = pathops.Path(); neu.fillType = path.fillType; pen = neu.getPen()
    aussen = max((c.area for c in path.contours), key=abs, default=0)
    for cont in path.contours:
        pts = _dicht(cont)
        if len(pts) < 8 or cont.area * aussen < 0:   # geschlossene Innenraeume hat die Gegenpunze geschlagen, die Feile kommt nicht hinein
            cont.draw(pen); continue
        ecken = _ecken(pts)
        if not ecken: ecken = [0]
        n = len(pts); start = ecken[0]
        pen.moveTo(pts[start])
        for k in range(len(ecken)):
            a = ecken[k]; b = ecken[(k + 1) % len(ecken)]
            if b <= a: b += n
            run = [pts[i % n] for i in range(a, b + 1)]
            _feile_lauf(pen, run)
        pen.closePath()
    return neu

def _schleifen(run, runden=80):
    # Polierstein: Knicke zwischen zwei Feilenzuegen glaetten, Anfang und Ende (harte Ecken) bleiben
    p = list(run)
    for _ in range(runden):
        p = [p[0]] + [((p[i - 1][0] + 2 * p[i][0] + p[i + 1][0]) / 4, (p[i - 1][1] + 2 * p[i][1] + p[i + 1][1]) / 4) for i in range(1, len(p) - 1)] + [p[-1]]
    return p

def _glatt_ziehen(pen, run, abstand=40.0):
    if _passt_gerade(run, tol=0.8):
        pen.lineTo(run[-1]); return
    run = _schleifen(run)
    # Stuetzpunkte etwa alle `abstand` Einheiten, dann Catmull-Rom als Kubik (tangentenstetig)
    st = [run[0]]; acc = 0
    for i in range(1, len(run) - 1):
        acc += math.dist(run[i - 1], run[i])
        if acc >= abstand: st.append(run[i]); acc = 0
    if len(st) > 1 and math.dist(st[-1], run[-1]) < abstand * .4: st.pop()
    st.append(run[-1])
    if len(st) == 2:
        pen.lineTo(st[1]); return
    for i in range(len(st) - 1):
        p0 = st[i - 1] if i > 0 else st[i]; p1 = st[i]; p2 = st[i + 1]; p3 = st[i + 2] if i + 2 < len(st) else st[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        pen.curveTo(c1, c2, p2)

def polieren(path, vorlage=None):
    """Nach dem Feilen: der Stempelschneider schleift die Knicke zwischen den Feilenzuegen weg.
    Harte Ecken (Serifen, Anschluesse) bleiben, Geraden bleiben gerade."""
    neu = pathops.Path(); neu.fillType = path.fillType; pen = neu.getPen()
    aussen = max((c.area for c in path.contours), key=abs, default=0)
    for cont in path.contours:
        pts = _dicht(cont, 3.0)
        if len(pts) < 8 or cont.area * aussen < 0:
            cont.draw(pen); continue
        ecken = _ecken(pts)
        if vorlage is not None:   # nur Ecken, die schon die Feder hatte, bleiben hart; Feilenknicke werden geschliffen
            ecken = [i for i in ecken if any(math.dist(pts[i], q) < 8 for q in vorlage)]
        ecken = ecken or [0]
        n = len(pts)
        pen.moveTo(pts[ecken[0]])
        for k in range(len(ecken)):
            a = ecken[k]; b = ecken[(k + 1) % len(ecken)]
            if b <= a: b += n
            _glatt_ziehen(pen, [pts[i % n] for i in range(a, b + 1)])
        pen.closePath()
    return neu

def ecken_von(path):
    res = []
    for cont in path.contours:
        pts = _dicht(cont, 3.0)
        if len(pts) >= 8: res += [pts[i] for i in _ecken(pts)]
    return res

# ---------------------------------------------------------------- Feilen in einem Zug
# Der Stempelschneider setzt die naechste Feile dort an, wo die letzte aufgehoert hat, und in derselben Richtung.
# So entsteht eine Kette aus Bogen mit festen Feilenradien (und Geraden), ohne Knick zwischen den Zuegen.

def _zug(pen, run, tol=1.2):
    n = len(run)
    if n < 3 or _passt_gerade(run, tol=0.8):
        pen.lineTo(run[-1]); return
    P = run[0]; k0 = min(4, n - 1)
    T = (run[k0][0] - P[0], run[k0][1] - P[1]); l = math.hypot(*T); T = (T[0] / l, T[1] / l)
    i = 0
    while i < n - 1:
        best = None
        # Flachfeile: gerade weiter
        k = i + 1
        while k < n and abs((run[k][0] - P[0]) * T[1] - (run[k][1] - P[1]) * T[0]) <= tol and ((run[k][0] - P[0]) * T[0] + (run[k][1] - P[1]) * T[1]) > 0: k += 1
        best = (k - 1, None, None) if math.dist(P, run[k - 1]) >= 30 else (i, None, None)   # Flachfeile nur fuer echte Geraden
        for R in RADIEN:
            for s in (1, -1):
                C = (P[0] - s * T[1] * R, P[1] + s * T[0] * R)
                k = i + 1; ok = None; a0 = math.atan2(P[1] - C[1], P[0] - C[0])
                while k < n:
                    q = run[k]; d = math.dist(q, C)
                    if abs(d - R) > tol: break
                    w = (math.atan2(q[1] - C[1], q[0] - C[0]) - a0) * s
                    w = (w + math.pi) % (2 * math.pi) - math.pi
                    if w <= 0 or w > math.pi / 2: break
                    # die Feile muss am Ende in Richtung des Strichs laufen, sonst knickt der naechste Zug
                    if 0 < k < n - 1:
                        tx, ty = run[k + 1][0] - run[k - 1][0], run[k + 1][1] - run[k - 1][1]
                        rx, ry = (q[0] - C[0]) / d, (q[1] - C[1]) / d
                        ax, ay = -ry * s, rx * s
                        if abs(math.atan2(ax * ty - ay * tx, ax * tx + ay * ty)) > math.radians(4): k += 1; continue
                        ok = k
                    k += 1
                kk = ok if ok is not None else k - 1
                if k - 1 == n - 1: kk = n - 1
                if kk > best[0] or (kk == best[0] and best[1] is not None and R > best[1]): best = (kk, R, (C, s))
        k, R, cs = best
        if k <= i:   # keine Feile passt: kurzer Ansatz auf den Strich, Richtung neu aufnehmen
            k = min(i + 2, n - 1); q = run[k]; pen.lineTo(q)
            tx, ty = run[min(k + 1, n - 1)][0] - run[k - 1][0], run[min(k + 1, n - 1)][1] - run[k - 1][1]; l = math.hypot(tx, ty) or 1
            T = (tx / l, ty / l); P = q; i = k; continue
        q = run[k]
        if R is None:
            t = (q[0] - P[0]) * T[0] + (q[1] - P[1]) * T[1]
            E = (P[0] + T[0] * t, P[1] + T[1] * t) if t > 0 else q
            if k == n - 1: E = q
            pen.lineTo(E)
            if E is q and math.dist(P, q) > 1e-6:
                T = ((q[0] - P[0]) / math.dist(P, q), (q[1] - P[1]) / math.dist(P, q))
        else:
            C, s = cs; d = math.dist(q, C)
            E = (C[0] + (q[0] - C[0]) * R / d, C[1] + (q[1] - C[1]) * R / d)
            _bogen_s(pen, P, E, C, R, s)
            r = ((E[0] - C[0]) / R, (E[1] - C[1]) / R); T = (-r[1] * s, r[0] * s)
        P = E; i = k
    if math.dist(P, run[-1]) > .05: pen.lineTo(run[-1])

def _bogen_s(pen, a, b, M, R, s):
    a0 = math.atan2(a[1] - M[1], a[0] - M[0]); a1 = math.atan2(b[1] - M[1], b[0] - M[0])
    d = (a1 - a0) % (2 * math.pi)
    if s < 0: d -= 2 * math.pi
    if abs(d) < 1e-9: pen.lineTo(b); return
    n = max(1, int(math.ceil(abs(d) / (math.pi / 2)))); st = d / n; kk = 4 / 3 * math.tan(st / 4); t0 = a0
    for j in range(n):
        t1 = t0 + st
        p0 = (M[0] + R * math.cos(t0), M[1] + R * math.sin(t0)); p3 = (M[0] + R * math.cos(t1), M[1] + R * math.sin(t1))
        p1 = (p0[0] - kk * R * math.sin(t0), p0[1] + kk * R * math.cos(t0)); p2 = (p3[0] + kk * R * math.sin(t1), p3[1] - kk * R * math.cos(t1))
        if j == n - 1: p3 = b
        pen.curveTo(p1, p2, p3); t0 = t1

def feilen_zug(path):
    neu = pathops.Path(); neu.fillType = path.fillType; pen = neu.getPen()
    aussen = max((c.area for c in path.contours), key=abs, default=0)
    for cont in path.contours:
        pts = _dicht(cont, 3.0)
        if len(pts) < 8 or cont.area * aussen < 0:
            cont.draw(pen); continue
        ecken = _ecken(pts) or [0]
        n = len(pts)
        pen.moveTo(pts[ecken[0]])
        for k in range(len(ecken)):
            a = ecken[k]; b = ecken[(k + 1) % len(ecken)]
            if b <= a: b += n
            _zug(pen, [pts[j % n] for j in range(a, b + 1)])
        pen.closePath()
    return neu
