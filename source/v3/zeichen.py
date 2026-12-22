# -*- coding: utf-8 -*-
"""Punze 3: alle Zeichen. Jede Funktion bekommt die Maße m und liefert (Pfad, Seitenform links, rechts)."""
from werkzeug import *

CAP, XH, ASC, DESC, OV = 700, 480, 750, -220, 12

IQ, IF = 1.35, .48   # Innenkante der S-Form: Zug der Schräge, Zug der Flanke
S_IQ, S_IF = 1.2, .55   # dasselbe für das kleine s
class Masse:
    def __init__(self, s, h, sb=0, luft=1.0):
        self.s, self.h = s, h                     # Stamm, Haarstrich
        self.d = s * .97                          # Diagonale im Abstrich
        self.n = h * 1.18                         # Diagonale im Aufstrich und feine Senkrechte
        self.t = max(9, h * .42)                  # Stärke der Serifenspitze
        self.L, self.B = 44, 84                   # Serife: Länge, Höhe der Kehlung
        self.l, self.b = 38, 62                   # dasselbe für Kleinbuchstaben
        self.V = 100                              # Schnabel an Armen und Bogenenden
        self.v = 72                               # Schnabel klein
        self.r = 9 + h * .1                       # Schliff der Punzenecken
        self.sb = sb; self.luft = luft

# ---------------------------------------------------------------- Bauteile
def serife(m, xl, xr, y, d=1, sl=0, sr=0, L=None, R=None, B=None):
    """Serife am Strichende mit den Kanten xl, xr auf der Linie y. d=1 Fuß, -1 Kopf. sl, sr: Neigung dx/dy der Kanten."""
    L = m.L if L is None else L; R = m.L if R is None else R; B = B or m.B; t = m.t
    k = K(xl - L, y).l(xr + R, y)
    if R: k.l(xr + R, y + d * t).c(xr + R * .45 + sr * d * t, y + d * t * 1.15, xr + sr * d * B * .42, y + d * B * .42, xr + sr * d * B, y + d * B)
    else: k.l(xr + sr * d * B, y + d * B)
    k.l(xl + sl * d * B, y + d * B)
    if L: k.c(xl + sl * d * B * .42, y + d * B * .42, xl - L * .45 + sl * d * t, y + d * t * 1.15, xl - L, y + d * t)
    return k.zu()
def stamm(m, x, y0=0, y1=CAP, fuss="lr", kopf="lr", w=None, L=None, B=None):
    w = w or m.s; a, b = x - w / 2, x + w / 2; L = L or m.L; t = [kasten(a, y0, b, y1)]
    if fuss: t.append(serife(m, a, b, y0, 1, L=L if "l" in fuss else 0, R=L if "r" in fuss else 0, B=B))
    if kopf: t.append(serife(m, a, b, y1, -1, L=L if "l" in kopf else 0, R=L if "r" in kopf else 0, B=B))
    return plus(*t)
def klein(m, x, y0=0, y1=XH, fuss="lr", kopf="l"): return stamm(m, x, y0, y1, fuss, kopf, L=m.l, B=m.b)
def arm(m, x0, x1, y, d, V=None):
    """Waagrechter Haarstrich von x0 zur Spitze x1; y ist die Außenkante, d die Richtung des Schnabels."""
    V = V or m.V; v = 1 if x1 > x0 else -1; t = m.t; r = V * .62
    return K(x0, y).l(x1, y, x1, y + d * V, x1 - v * t, y + d * V).c(x1 - v * t * 1.3, y + d * (m.h + (V - m.h) * .38), x1 - v * (t + r * .45), y + d * m.h, x1 - v * (t + r), y + d * m.h).l(x0, y + d * m.h).zu()
def mittelarm(m, x0, x1, y):
    h = m.h / 2; V = 48 + h * .3; t = m.t; r = 30
    k = K(x0, y - h).l(x1 - t - r, y - h).c(x1 - t - r * .4, y - h, x1 - t * 1.2, y - h - (V - h) * .4, x1 - t, y - V).l(x1, y - V, x1, y + V, x1 - t, y + V)
    return k.c(x1 - t * 1.2, y + h + (V - h) * .4, x1 - t - r * .4, y + h, x1 - t - r, y + h).l(x0, y + h).zu()
def balken(x0, x1, y, h): return kasten(x0, y - h / 2, x1, y + h / 2)
def hw(t, dx, dy):
    """waagrechte Breite eines schrägen Strichs der Stärke t."""
    return t * math.hypot(dx, dy) / abs(dy)
def winkel(m, x0, x1, xa, yo, yu, dl, dr, f=5, sl=True, sr=True, L=None, B=None, kopf=-1):
    """V-Form (kopf=-1, Spitze unten) oder A-Form (kopf=1, Spitze oben): voller Rohling minus Keilpunze.
    x0, x1: Außenkanten auf der Linie yo; xa: Spitze auf yu; dl, dr: Strichstärken."""
    bl = hw(dl, xa - f - x0, yu - yo); br = hw(dr, x1 - xa - f, yu - yo)
    nl = (xa - f - x0) / (yu - yo); nr = (xa + f - x1) / (yu - yo)
    roh = eck((x0, yo), (x1, yo), (xa + f, yu), (xa - f, yu))
    P = schneiden((x0 + bl, yo), (x0 + bl + nl, yo + 1), (x1 - br, yo), (x1 - br + nr, yo + 1))
    e = 5 * (1 if yo > yu else -1)
    p = minus(roh, eck((x0 + bl + nl * e, yo + e), (x1 - br + nr * e, yo + e), (P[0], P[1], m.r * 1.6)))
    d = 1 if kopf == 1 else -1
    if sl: p = plus(p, serife(m, x0, x0 + bl, yo, d, nl, nl, L=L, R=L, B=B))
    if sr: p = plus(p, serife(m, x1 - br, x1, yo, d, nr, nr, L=L, R=L, B=B))
    return p, (nl, nr, bl, br, P)
def schraeg(xo, yo, xu, yu, t):
    """Schräger Strich, (xo, yo) und (xu, yu) sind die linken Kanten oben und unten."""
    b = hw(t, xo - xu, yo - yu); return eck((xo, yo), (xo + b, yo), (xu + b, yu), (xu, yu)), b
def bauch(m, x, xr, yu, yo, s=None, flach=.36, innen=.288):
    """Bauch rechts am Stamm: Rohling und Punze (Innenkante des Stamms bei x)."""
    s = s or m.s; ym = (yu + yo) / 2; g = x + (xr - x) * flach; gi = x + (xr - s - x) * innen
    roh = K(x - 10, yu).l(g, yu).q(xr, ym, True).q(g, yo, False).l(x - 10, yo).zu()
    pz = K(x, yu + m.h).l(gi, yu + m.h).q(xr - s, ym, True, STEMPEL).q(gi, yo - m.h, False, STEMPEL).l(x, yo - m.h).zu()
    return roh, pz
def cform(m, L, R, yu, yo, xt, xb, eo, eu, s=None, V=None, cx=None, oben=True, unten=True):
    """C-Form in einem Zug: außen Feile, links innen Punze, rechts Schnäbel. eo/eu: Tiefe des Bogenendes unter der Kante."""
    s = s or m.s; V = V or m.V; h, t = m.h, m.t; cy = (yu + yo) / 2; cx = cx or (L + R) / 2 + 10
    ro = xt - cx; ru = xb - cx; ci = cx + 4
    k = K(xt, yo - eo).c(xt - ro * .22, yo - eo * .38, cx + ro * .42, yo, cx, yo).q(L, cy, True).q(cx, yu, False)
    k.c(cx + ru * .42, yu, xb - ru * .22, yu + eu * .38, xb, yu + eu).l(xb, yu + eu + V, xb - t, yu + eu + V)
    k.c(xb - t - ru * .10, yu + eu * .5 + V * .55, cx + ru * .56, yu + h, ci, yu + h).q(L + s, cy, True, STEMPEL).q(ci, yo - h, False, STEMPEL)
    k.c(cx + ro * .56, yo - h, xt - t - ro * .10, yo - eo * .5 - V * .55, xt - t, yo - eo - V).l(xt, yo - eo - V)
    return k.zu()
def sform(m, L1, R1, L2, R2, yu, yo, y1, y2, eo, eu, V, s=None, dicke=.92, iq=IQ, if_=IF):
    """S-Form: oberer Bogen L1..R1, unterer L2..R2; y1, y2 Höhe der Flanken."""
    s = s or m.s; h, t = m.h, m.t; c1 = (L1 + R1) / 2 + 4; c2 = (L2 + R2) / 2 - 4
    ym = (y1 + y2) / 2; xm = (L1 + R2) / 2; w = s * dicke / 2
    dx, dy = R2 - L1, (y2 - y1) * .62; n = math.hypot(dx, dy); dx /= n; dy /= n
    A = (xm + dy * w, ym - dx * w); B = (xm - dy * w, ym + dx * w); q = (R2 - L1) * .23
    ro = R1 - c1; ru = c2 - L2; k = K(R1, yo - eo)
    k.c(R1 - ro * .22, yo - eo * .38, c1 + ro * .42, yo, c1, yo).q(L1, y1, True)
    k.c(L1, y1 - (y1 - A[1]) * .50, A[0] - dx * q, A[1] - dy * q, *A).c(A[0] + dx * q * iq, A[1] + dy * q * iq, R2 - s, y2 + (A[1] - y2) * if_, R2 - s, y2)
    k.q(c2, yu + h, False, .66).c(c2 - ru * .56, yu + h, L2 + t + ru * .10, yu + eu * .5 + V * .55, L2 + t, yu + eu + V).l(L2, yu + eu + V, L2, yu + eu)
    k.c(L2 + ru * .22, yu + eu * .38, c2 - ru * .42, yu, c2, yu).q(R2, y2, True)
    k.c(R2, y2 + (B[1] - y2) * .50, B[0] + dx * q, B[1] + dy * q, *B).c(B[0] - dx * q * iq, B[1] - dy * q * iq, L1 + s, y1 - (y1 - B[1]) * if_, L1 + s, y1)
    k.q(c1, yo - h, False, .66).c(c1 + ro * .56, yo - h, R1 - t - ro * .10, yo - eo * .5 - V * .55, R1 - t, yo - eo - V).l(R1, yo - eo - V)
    return k.zu()

# ---------------------------------------------------------------- Versalien
U, O_ = -OV, CAP + OV
def g_I(m): return stamm(m, 0), "s", "s"
def g_H(m): b = 440; return plus(stamm(m, 0), stamm(m, b), balken(0, b, CAP * .515, m.h)), "s", "s"
def g_E(m):
    r = m.s / 2
    return plus(stamm(m, 0, fuss="l", kopf="l"), arm(m, 0, r + 290, CAP, -1), mittelarm(m, 0, r + 226, CAP * .515), arm(m, 0, r + 316, 0, 1, m.V * 1.08)), "s", "a"
def g_F(m):
    r = m.s / 2; return plus(stamm(m, 0, kopf="l"), arm(m, 0, r + 290, CAP, -1), mittelarm(m, 0, r + 222, CAP * .49)), "s", "f"
def g_L(m): return plus(stamm(m, 0, fuss="l"), arm(m, 0, m.s / 2 + 296, 0, 1, m.V * 1.12)), "s", "a"
def g_T(m): a = 262; return plus(stamm(m, 0, kopf=""), arm(m, 0, a, CAP, -1), arm(m, 0, -a, CAP, -1)), "a", "a"
def g_N(m):
    b = 474; n = m.n; l, r = -n / 2, b + n / 2; f = 10; w = hw(m.d, r - l, CAP + OV)
    ne = (r - f - l) / (CAP + OV)   # der Abstrich läuft unten rechts in eine Spitze wie bei V, W und M
    roh = kasten(l, U, r, CAP)
    p = minus(roh, eck((l + n, -99), (r - f + 87 * ne, -99), (l + n, CAP - n / ne, m.r)), eck((r - n, CAP + 99), (l + w - 99 * ne, CAP + 99), (r - n, CAP - (r - n - l - w) / ne, m.r)))
    p = plus(schnitt(p, kasten(-900, 0, b * .4, CAP)), schnitt(p, kasten(b * .4 - 1, U, 900, CAP)))
    return plus(p, serife(m, l, l + n, 0, 1), serife(m, l, l + n, CAP, -1, R=0), serife(m, r - n, r, CAP, -1)), "s", "s"
def g_M(m):
    b = 590; n = m.n; l = -n / 2; r = b + m.s / 2; xa = (l + r) / 2 - 8
    p, i = winkel(m, l, r, xa, CAP, U, m.d, m.n, sl=False, sr=False)
    p = plus(p, kasten(l, 0, l + n, CAP), kasten(r - m.s, 0, r, CAP))
    return plus(p, serife(m, l, l + n, 0, 1), serife(m, r - m.s, r, 0, 1), serife(m, l, l + n, CAP, -1, R=0), serife(m, r - m.s, r, CAP, -1, L=0)), "s", "s"
def _a(m, w=548):
    p, (nl, nr, bl, br, P) = winkel(m, 0, w, w * .485, 0, O_, m.n, m.d, kopf=1)
    y = CAP * .285; x0 = nl * y + bl / 2; x1 = w + nr * y - br / 2
    p = plus(p, eck((nl * y + 2, y), (w + nr * y - 2, y), (w + nr * (y + m.h) - 2, y + m.h), (nl * (y + m.h) + 2, y + m.h)))
    yi = y + m.h; r = m.r   # geschliffene Ecken der dreieckigen Punze
    voll = eck((nl * yi + bl - 1, yi - 1), (w + nr * yi - br + 1, yi - 1), (P[0], P[1] + 1))
    loch = eck((nl * yi + bl, yi, r), (w + nr * yi - br, yi, r), (P[0], P[1], r * 1.6))
    return minus(plus(p, voll), loch)
def g_A(m): return _a(m), "d", "d"
def g_V(m): return winkel(m, 0, 540, 274, CAP, U, m.d, m.n)[0], "d", "d"
def g_W(m):
    a, i = winkel(m, 0, 424, 218, CAP, U, m.d, m.n, sr=False); bl = i[2]
    x = 424 - i[3] - 2; b, j = winkel(m, x, x + 424, x + 218, CAP, U, m.d, m.n, sl=False)
    return plus(a, b), "d", "d"
def g_X(m):
    w = 490; a, bl = schraeg(0, CAP, w - 40, 0, m.d); c, br = schraeg(w - 14, CAP, 16, 0, m.n); na = -(w - 40) / CAP; nc = (w - 30) / CAP
    return plus(a, c, serife(m, 0, bl, CAP, -1, na, na), serife(m, w - 40, w - 40 + bl, 0, 1, na, na), serife(m, w - 14, w - 14 + br, CAP, -1, nc, nc), serife(m, 16, 16 + br, 0, 1, nc, nc)), "d", "d"
def g_Y(m):
    w = 520; xm = 266; ym = CAP * .41; p, i = winkel(m, 0, w, xm, CAP, ym - 70, m.d, m.n, f=m.s * .30)
    return plus(schnitt(p, kasten(-900, ym - 60, 2000, CAP)), schnitt(p, kasten(xm - m.s / 2, 0, xm + m.s / 2, CAP)), stamm(m, xm, 0, ym - 8, kopf="")), "d", "d"
def _ka(m, H, A, w, wf, yj, L, B):
    st = stamm(m, 0, 0, A, L=L, B=B, kopf="lr" if A == CAP else "l"); r = m.s / 2
    n = (w + 6 - r) / (H - yj); bo = hw(m.n, w + 6 - r, H - yj); yt = yj - (bo + 8) / n   # der Arm läuft in einem Stück bis in den Stamm
    o = schnitt(schraeg(w, H, w - n * (H - yt), yt, m.n)[0], kasten(0, -99, 3000, H))
    ya = yj + (H - yj) * .27; xa = r + n * (ya - yj); nb = -(wf - xa) / ya
    bein, bb = schraeg(xa + nb * 200, ya + 200, wf, 0, m.d); unter = eck((r - 400 * n + bo, yj - 400), (r + n * (H - yj) + bo * .6, H), (3000, H), (3000, yj - 400))
    return plus(st, o, schnitt(bein, unter), serife(m, w, w + bo, H, -1, n, n, L=L * 1.4, R=L, B=B), serife(m, wf, wf + bb, 0, 1, nb, nb, L=0, R=L, B=B))
def g_K(m): return _ka(m, CAP, CAP, 388, 404, CAP * .36, m.L, m.B), "s", "d"
def g_Z(m):
    w = 450; b = hw(m.d, w - 60, CAP); d = eck((0, 0), (b, 0), (w, CAP), (w - b, CAP))
    return plus(d, arm(m, w - b * .6, 6, CAP, -1), arm(m, b * .6, w + 14, 0, 1, m.V * 1.08)), "o", "a"
def _o(m, B=572): return minus(oval(0, U, B, O_), punze(m.s, U + m.h, B - m.s, O_ - m.h))
def g_O(m): return _o(m), "r", "r"
def g_Q(m):
    """Schweif als ein Abstrich außen am Rohling, die Punze bleibt frei. Er läuft flach in eine Spitze aus."""
    s = m.s; y = U + m.h * .5; q = (s - 70) * .8
    return plus(_o(m), K(286 - q / 2, y).c(344 - q / 2, -26, 392, -82, 442, -118).c(492, -154, 548, -166, 616, -156).l(616, -156 + m.t * 1.2).c(566, -146, 528 + q / 2, -120, 486 + q / 2, -80).c(456 + q / 2, -52, 424 + q / 2, -20, 392 + q / 2, y + m.h * .8).zu()), "r", "r"
def g_C(m): return cform(m, 0, 530, U, O_, 488, 500, 78, 70), "r", "o"
def g_G(m):
    s, h, t, V = m.s, m.h, m.t, m.V; R = 520; cx = 286; cy = CAP / 2; yk = CAP * .43; xt = 488; e = 78; ro = xt - cx
    k = K(xt, O_ - e).c(xt - ro * .22, O_ - e * .38, cx + ro * .42, O_, cx, O_).q(0, cy, True).q(cx, U, False).q(R, 226, True).l(R, yk, R - s, yk, R - s, 210)
    k.q(cx + 4, U + h, False, STEMPEL).q(s, cy, True, STEMPEL).q(cx + 4, O_ - h, False, STEMPEL).c(cx + ro * .56, O_ - h, xt - t - ro * .10, O_ - e * .5 - V * .55, xt - t, O_ - e - V).l(xt, O_ - e - V)
    return plus(k.zu(), serife(m, R - s, R, yk, -1, L=m.L * 1.5, R=m.L * .7, B=m.B * .8)), "r", "g"
def g_S(m): return sform(m, 8, 380, 0, 418, U, O_, CAP * .735, CAP * .262, 88, 92, m.V), "r", "r"
def _baeuche(m, *b, **kw):
    r = m.s / 2; roh = [kasten(-r, 0, r, CAP)]; pz = []
    for xr, yu, yo in b: a, c = bauch(m, r, xr, yu, yo, **kw); roh.append(a); pz.append(c)
    return minus(plus(*roh), *pz)
def g_D(m): return plus(_baeuche(m, (524, 0, CAP), innen=.42), stamm(m, 0, fuss="l", kopf="l")), "s", "r"
def g_B(m): y = CAP * .53; h = m.h / 2; return plus(_baeuche(m, (384, y - h, CAP), (436, 0, y + h)), stamm(m, 0, fuss="l", kopf="l")), "s", "r"
def g_P(m): return plus(_baeuche(m, (420, CAP * .435, CAP)), stamm(m, 0, kopf="l")), "s", "p"
def g_R(m):
    y = CAP * .435; xo = 196; xu = 404; n = (xo - xu) / (y + m.h * .5); d, b = schraeg(xo + n * 40, y + m.h * .5 + 40, xu, 0, m.d); d = minus(d, lage(bauch(m, m.s / 2, 420, y, CAP)[1], 0, -m.h * .45))   # endet mitten im Haarstrich des Bauchs
    return plus(_baeuche(m, (420, y, CAP)), stamm(m, 0, kopf="l"), d, serife(m, xu, xu + b, 0, 1, n, n, L=0, R=m.L * .8)), "s", "d"
def g_U(m):
    """Links Abstrich, rechts Aufstrich: der rechte Stamm ist fein wie bei N und M."""
    n = m.n; a, b = -m.s / 2, 440 + n / 2; y = 252; cx = (a + b) / 2 + 6
    roh = K(a, CAP).l(a, y).q(cx, U, False).q(b, y, True).l(b, CAP).zu()
    pz = K(a + m.s, CAP + 9).l(a + m.s, y).q(cx + 10, U + m.h, False, STEMPEL).q(b - n, y, True, .70).l(b - n, CAP + 9).zu()
    return plus(minus(roh, pz), serife(m, a, a + m.s, CAP, -1), serife(m, b - n, b, CAP, -1)), "s", "s"
def g_J(m):
    b = m.s / 2; y = 240; L = -262; cx = -96; h, t, V = m.h, m.t, m.V; e = 86
    k = K(b, CAP).l(b, y).q(cx, U, False).c(cx - 70, U, L + 34, U + e * .4, L, U + e).l(L, U + e + V, L + t, U + e + V)
    k.c(L + t + 14, U + e * .5 + V * .5, cx - 74, U + h, cx - 2, U + h).q(b - m.s, y, True, STEMPEL).l(b - m.s, CAP)
    return plus(k.zu(), serife(m, b - m.s, b, CAP, -1)), "o", "s"
def _scharf(m, H, ys, g, R1, R2, ym, xk, c2, L2, e, V, L, B):
    """ẞ und ß: Stamm mit Schulter, oberer Bauch und Einzug in einem Zug, darunter der große Bauch."""
    s, h, t = m.s, m.h, m.t; a = -s / 2; y1 = (H + ym) / 2 + 6; w = 34
    o = K(a, 0).l(a, ys).q(g, H, False).q(R1, y1, True).c(R1, y1 - (y1 - ym) * .72, R1 - (R1 - xk) * .41, ym + 8, xk + w, ym - h / 2).l(xk - w, ym - h / 2, xk - w, ym + h / 2, xk - 6, ym + h / 2)
    o.q(R1 - s, y1, True, .72).q(g + 6, H - h, False, .70).q(a + s, ys, True, STEMPEL).l(a + s, 0)
    y2 = (U + ym) / 2 + 2; ru = c2 - L2
    u = K(L2, U + e).c(L2 + ru * .24, U + e * .38, c2 - ru * .41, U, c2, U).q(R2, y2, True).c(R2, y2 + (ym - y2) * .52, R2 - (R2 - xk) * .32, ym - 6, xk + w, ym + h / 2).l(xk - w, ym + h / 2, xk - w, ym - h / 2, xk + 6, ym - h / 2)
    u.q(R2 - s, y2, True, .72).q(c2 - 2, U + h, False, STEMPEL).c(c2 - ru * .46, U + h, L2 + t + 14, U + e * .5 + V * .55, L2 + t, U + e + V).l(L2, U + e + V)
    return plus(o.zu(), u.zu(), serife(m, a, a + s, 0, 1, L=L, R=L, B=B))
def g_ESZ(m):
    """ẞ in der Dresdner Form: runde Schulter links, flaches Dach, scharfe Ecke rechts oben und Aufstrich als Schräge. So liest es sich nicht als B."""
    s, h, t, V = m.s, m.h, m.t, m.V; a = -s / 2; ys = CAP - 214; g = 208; X = 468; xl = 280; ym = CAP * .59; dw = hw(max(m.n, s * .52), X - xl, CAP - ym); db = dw * 1.25
    o = K(a, 0).l(a, ys).q(g, CAP, False).l(X, CAP, X - dw * .8, CAP - h, g + 8, CAP - h).q(a + s, ys, True, STEMPEL).l(a + s, 0)
    d = eck((xl, ym - h), (xl + db, ym - h), (X, CAP), (X - dw, CAP))
    L2, R2, c2 = 180, 534, 348; e = 72; y2 = (U + ym) / 2 + 2; ru = c2 - L2; w = 56
    u = K(L2, U + e).c(L2 + ru * .24, U + e * .38, c2 - ru * .41, U, c2, U).q(R2, y2, True).c(R2, y2 + (ym - y2) * .60, R2 - (R2 - xl) * .36, ym, xl + w, ym).l(xl + (X - dw - xl) / (CAP - ym + h) * h, ym, xl, ym - h, xl + w - 8, ym - h)
    u.q(R2 - s, y2, True, STEMPEL).q(c2 - 2, U + h, False, STEMPEL).c(c2 - ru * .46, U + h, L2 + t + 14, U + e * .5 + V * .55, L2 + t, U + e + V).l(L2, U + e + V)
    return plus(o.zu(), d, u.zu(), serife(m, a, a + s, 0, 1)), "s", "r"

# ---------------------------------------------------------------- Kleinbuchstaben
XO = XH + OV
def _schulter(m, xl, xr, y1=XH):
    """Bogen von n, h, m: aus dem Stamm (Innenkante xl) in den rechten Stamm (Außenkante xr)."""
    s, h = m.s, m.h; cx = xl + (xr - xl) * .50; yf = XH * .56; ci = xl + (xr - s - xl) * .50; dx = cx - xl
    k = K(xr, 0).l(xr, yf).q(cx, XO, False).c(cx - dx * .46, XO, xl + dx * .22, XO - 40, xl - 4, XH * .78)
    k.l(xl - 4, XH * .56, xl, XH * .56).c(xl, XH * .74, ci - (ci - xl) * STEMPEL * .92, XO - h, ci, XO - h).q(xr - s, yf - 14, True, STEMPEL).l(xr - s, 0)
    return k.zu()
def _n(m, b): r = m.s / 2; return plus(_schulter(m, r, b + r), klein(m, b, 0, 120, kopf=""))
def k_n(m): return plus(klein(m, 0), _n(m, 344)), "s", "s"
def k_h(m): return plus(klein(m, 0, 0, ASC), _n(m, 344)), "s", "s"
def k_m(m):
    b = 316; xl = b + m.s / 2 - 4; y = XH * .78; dx = b * .11 + 4; zw = eck((xl, y), (xl - dx * .85, y - 78 * .85), (xl - dx * .85, y - 110), (xl + 3, y - 110), (xl + 3, y - 20))
    return plus(klein(m, 0), _n(m, b), lage(_n(m, b), b), zw), "s", "s"
def k_r(m):
    r = m.s / 2; h, t = m.h, m.t; X = 262; cx = 196; V = m.v
    k = K(X, XO - 34).c(X - 16, XO - 10, cx + 34, XO, cx, XO).c(cx - 74, XO, r + 34, XO - 46, r - 4, XH * .74).l(r - 4, XH * .50, r, XH * .50).c(r + 2, XH * .74, r + 50, XO - h * 1.2, cx + 4, XO - h * 1.2)
    k.c(cx + 32, XO - h * 1.2, X - t - 8, XO - 50 - V * .5, X - t, XO - 34 - V).l(X, XO - 34 - V)
    return plus(klein(m, 0), k.zu()), "s", "f"
def _punkt(m, x, y, g=1.0): return scheibe(x, y, max(m.s * .60, 34) * g)
def k_i(m): return plus(klein(m, 0), _punkt(m, -3, XH + 152)), "s", "s"
def k_l(m): return klein(m, 0, 0, ASC), "s", "s"
def k_u(m):
    r = m.s / 2; b = 344; s, h = m.s, m.h
    p = drehen(_schulter(m, r, b + r), (b + 2 * r) / 2 + 0, XH / 2)     # dieselbe Punze wie n, umgedreht
    p = lage(p, -r - r + 0)                                             # rechte Innenkante liegt am rechten Stamm
    return plus(p, klein(m, 0, XH - 120, XH, fuss=""), klein(m, b, 0, XH, fuss="r")), "s", "s"
BB = 418
def _rund(m, B=BB, x=0): return oval(x, -OV, x + B, XO), punze(x + m.s, -OV + m.h, x + B - m.s, XO - m.h)
def k_o(m): a, p = _rund(m, 456); return minus(a, p), "r", "r"
def _schale(m, st, rechts):
    """b d p q g: ein Rund, dessen eine Flanke im Stamm liegt. Eine Punze für alle fünf."""
    a, p = _rund(m); x = m.s / 2 if rechts else BB - m.s / 2
    return minus(plus(a, st(x)), p)
def k_b(m): return _schale(m, lambda x: stamm(m, x, 0, ASC, fuss="", kopf="l", L=m.l, B=m.b), True), "s", "r"
def k_d(m): return _schale(m, lambda x: klein(m, x, 0, ASC, fuss="r"), False), "r", "s"
def k_p(m): return _schale(m, lambda x: klein(m, x, DESC, XH), True), "s", "r"
def k_q(m): return _schale(m, lambda x: klein(m, x, DESC, XH, kopf="r"), False), "r", "s"
def k_g(m):
    R = BB; s, h, t = m.s, m.h, m.t; D = DESC - 14; cx = 200; L = 34; e = 52; V = m.v; y = -70
    k = K(R, 200).l(R, y).q(cx, D, False).c(cx - 70, D, L + 34, D + e * .4, L, D + e).l(L, D + e + V, L + t, D + e + V)
    k.c(L + t + 12, D + e * .5 + V * .5, cx - 80, D + h, cx + 4, D + h).q(R - s, y + 20, True, STEMPEL).l(R - s, 200)
    p = _schale(m, lambda x: klein(m, x, 100, XH, fuss="", kopf="r"), False); return plus(p, k.zu()), "r", "s"
def k_c(m): return cform(m, 0, 400, -OV, XO, 366, 378, 58, 62, V=m.v, cx=222), "r", "o"
def k_e(m):
    s, h = m.s, m.h; R = 420; cx = R / 2 + 4; cy = XH / 2; yb = XH * .53; x = 398; sr = s * .82
    k = K(R, yb - h).l(R, yb).q(cx, XO, False).q(0, cy, True).q(cx, -OV, False).c(cx + 78, -OV, x - 34, 24, x, 96)
    k.l(x - h * .55, 96 + h * .5).c(x - 58, 48, cx + 92, -OV + h * 1.25, cx + 10, -OV + h * 1.25).q(s, cy - 10, True, STEMPEL).l(s, yb - h)
    pz = K(s, yb).q(cx, XO - h, False, STEMPEL).q(R - sr, yb, True, STEMPEL).zu()
    return minus(k.zu(), pz), "r", "r"
def k_a(m):
    s, h, t = m.s, m.h, m.t; b = 316; R = b + s / 2; I = R - s; cx = 176; L = 8; e = 64; V = m.v; y = XH * .66
    oben = K(R, 60).l(R, y).q(cx + 10, XO, False).c(cx - 60, XO, L + 40, XO - e * .4, L, XO - e).l(L, XO - e - V, L + t, XO - e - V)
    oben.c(L + t + 10, XO - e * .5 - V * .5, cx - 70, XO - h, cx, XO - h).q(I, y - 6, True, STEMPEL).l(I, 60)
    yo = XH * .575; cy = (yo - OV) / 2; Lb = -22
    roh = K(I + 4, yo).c(I - 120, yo - 6, Lb, yo - 30, Lb, cy - 8).q(138, -OV, False).c(210, -OV, I - 20, 30, I + 4, 96).zu()
    pz = K(I, yo - h).c(I - 80, yo - h - 6, Lb + s, yo - h - 22, Lb + s, cy - 10).q(150, -OV + h * 1.15, False, .70).c(212, -OV + h * 1.15, I, 60, I, 122).zu()
    return plus(oben.zu(), minus(roh, pz), klein(m, b, 0, 90, fuss="r", kopf="")), "o", "s"
def k_s(m): return sform(m, 6, 290, 0, 316, -OV, XO, XH * .735, XH * .262, 60, 64, m.v, s=m.s * .92, dicke=.88, iq=S_IQ, if_=S_IF), "r", "r"
def k_f(m):
    a, b = -m.s / 2, m.s / 2; T = ASC + OV; X = 212; cx = 140; e = 40; h, t, V = m.h, m.t, m.v; y = ASC - 160
    k = K(a, 0).l(a, y).q(cx, T, False).c(cx + 26, T, X - 14, T - e * .4, X, T - e).l(X, T - e - V, X - t, T - e - V).c(X - t - 8, T - e - V * .5, cx + 34, T - h, cx + 6, T - h).q(b, y - 10, True, STEMPEL).l(b, 0)
    return plus(k.zu(), serife(m, a, b, 0, 1, L=m.l, R=m.l, B=m.b), kasten(-98, XH - h, 142, XH)), "s", "f"
def k_t(m):
    a, b = -m.s / 2, m.s / 2; h = m.h; cx = 118; X = 204; T = XH + 126
    k = K(a, XH - h).l(a, 128).q(cx, -OV, False).c(cx + 36, -OV, X - 14, 16, X, 58).l(X - h * .62, 58 + h * .42).c(X - h * .62 - 16, 30, cx + 36, -OV + h * 1.15, cx + 6, -OV + h * 1.15).q(b, 134, True, STEMPEL)
    k.l(b, XH - h, 158, XH - h, 158, XH, b, XH, b, T, b - m.t, T).c(b - 26, XH + 62, a - 30, XH + 6, a - 62, XH - m.t).l(a - 62, XH - h)
    return k.zu(), "f", "o"
def k_j(m):
    b = m.s / 2; D = DESC - 14; h, t, V = m.h, m.t, m.v; L = -206; cx = -96; e = 48; y = -72
    k = K(b, XH).l(b, y).q(cx, D, False).c(cx - 40, D, L + 24, D + e * .4, L, D + e).l(L, D + e + V, L + t, D + e + V).c(L + t + 8, D + e * .5 + V * .5, cx - 44, D + h, cx - 2, D + h).q(b - m.s, y, True, STEMPEL).l(b - m.s, XH)
    return plus(k.zu(), serife(m, b - m.s, b, XH, -1, L=m.l, R=0, B=m.b), _punkt(m, -3, XH + 152)), "j", "s"
def k_k(m): return _ka(m, XH, ASC, 292, 320, XH * .36, m.l, m.b), "s", "d"
def k_v(m): return winkel(m, 0, 408, 208, XH, -OV, m.d, m.n, L=m.l, B=m.b)[0], "d", "d"
def k_w(m):
    a, i = winkel(m, 0, 326, 168, XH, -OV, m.d, m.n, sr=False, L=m.l, B=m.b); x = 326 - i[3] - 2
    return plus(a, winkel(m, x, x + 326, x + 168, XH, -OV, m.d, m.n, sl=False, L=m.l, B=m.b)[0]), "d", "d"
def k_x(m):
    w = 376; a, bl = schraeg(0, XH, w - 44, 0, m.d); c, br = schraeg(w - 22, XH, 12, 0, m.n); na = -(w - 44) / XH; nc = (w - 34) / XH; q = dict(L=m.l, R=m.l, B=m.b)
    return plus(a, c, serife(m, 0, bl, XH, -1, na, na, **q), serife(m, w - 44, w - 44 + bl, 0, 1, na, na, **q), serife(m, w - 22, w - 22 + br, XH, -1, nc, nc, **q), serife(m, 12, 12 + br, 0, 1, nc, nc, **q)), "d", "d"
def k_y(m):
    p, (nl, nr, bl, br, P) = winkel(m, 0, 408, 208, XH, -OV, m.d, m.n, L=m.l, B=m.b); D = DESC; x1 = 408 + nr * (D - XH)
    return plus(p, eck((x1 - br, D), (x1, D), (x1 + nr * (60 - D), 60), (x1 - br + nr * (60 - D), 60)), serife(m, x1 - br, x1, D, 1, nr, nr, L=m.l * 1.2, R=m.l, B=m.b)), "d", "d"
def k_z(m):
    w = 356; b = hw(m.d, w - 60, XH); return plus(eck((0, 0), (b, 0), (w, XH), (w - b, XH)), arm(m, w - b * .6, 4, XH, -1, m.v * 1.1), arm(m, b * .6, w + 12, 0, 1, m.v * 1.15)), "o", "a"
def k_sz(m): return _scharf(m, ASC + OV, ASC - 190, 150, 322, 382, XH * .87, 206, 246, 130, 62, m.v, m.l, m.b), "s", "r"

# ---------------------------------------------------------------- Ziffern
def z_0(m): B = 456; return minus(oval(0, U, B, O_), punze(m.s, U + m.h, B - m.s, O_ - m.h)), "r", "r"
def z_1(m):
    a = -m.s / 2; return plus(stamm(m, 0, kopf="", L=62), K(a, CAP).c(a - 40, CAP - 60, a - 84, CAP - 88, a - 138, CAP - 98).l(a - 138, CAP - 98 - m.h).c(a - 84, CAP - 98 - m.h * .8, a - 34, CAP - 94 - m.h * .5, a + 4, CAP - 58 - m.h).zu()), "o", "s"
def z_2(m):
    s, h, t, V = m.s, m.h, m.t, m.V; L = 14; R = 398; cx = 196; e = 92; y = CAP * .735
    k = K(L, O_ - e).c(L + 40, O_ - e * .38, cx - 76, O_, cx, O_).q(R, y, True).c(R, CAP * .52, 250, CAP * .36, h * 2.1 + 40, h - 1).l(h * 1.6, 0, 0, 0, 0, h * .5)
    k.c(150, CAP * .30, R - s, CAP * .50, R - s, y).q(cx - 4, O_ - h, False, STEMPEL).c(cx - 84, O_ - h, L + t + 18, O_ - e * .5 - V * .55, L + t, O_ - e - V).l(L, O_ - e - V)
    return plus(k.zu(), arm(m, h, R + 18, 0, 1, m.V * 1.05)), "o", "a"
def z_3(m):
    s, h, t, V = m.s, m.h, m.t, m.V; ym = CAP * .535; L = 22; cx = 190; R1 = 372; R2 = 404; e = 88
    y1 = (O_ + ym) / 2 + 4; y2 = (U + ym) / 2 + 2; w = 132
    o = K(L, O_ - e).c(L + 38, O_ - e * .38, cx - 72, O_, cx, O_).q(R1, y1, True).c(R1, y1 - 78, R1 - 52, ym + 14, cx + 40, ym - h / 2).l(w, ym - h / 2, w, ym + h / 2, cx - 10, ym + h / 2).q(R1 - s, y1 - 2, True, .72).q(cx - 4, O_ - h, False, STEMPEL)
    o.c(cx - 80, O_ - h, L + t + 16, O_ - e * .5 - V * .55, L + t, O_ - e - V).l(L, O_ - e - V)
    L2 = 0; c2 = 194
    u = K(L2, U + e).c(L2 + 40, U + e * .38, c2 - 76, U, c2, U).q(R2, y2, True).c(R2, y2 + 106, R2 - 60, ym - 12, cx + 40, ym + h / 2).l(w, ym + h / 2, w, ym - h / 2, cx - 10, ym - h / 2).q(R2 - s, y2, True, .72).q(c2 - 4, U + h, False, STEMPEL)
    u.c(c2 - 84, U + h, L2 + t + 18, U + e * .5 + V * .55, L2 + t, U + e + V).l(L2, U + e + V)
    return plus(o.zu(), u.zu()), "o", "r"
def z_4(m):
    s, h = m.s, m.h; X = 330; a = X - s / 2; b = X + s / 2; y = CAP * .27; r = m.r
    n = hw(m.n, a, CAP - y); roh = eck((0, y), (0, y + h), (a, CAP), (b, CAP), (b, y))
    ke = (CAP - y - h) / a; f = lambda x: y + h + ke * x
    dx = m.n * math.hypot(1, ke) / ke; yo = f(a - dx)
    pz = eck((dx, y + h, r), (a, y + h, r), (a, yo, r * 1.4))
    return plus(minus(roh, pz), stamm(m, X, 0, CAP, kopf=""), kasten(0, y, X + 128, y + h)), "o", "o"
def z_5(m):
    s, h, t, V = m.s, m.h, m.t, m.V; R = 398; cx = 190; e = 88; L = 0; yo = CAP * .615; y = (U + yo) / 2; xl = 48; n = m.n
    k = K(L, U + e).c(L + 40, U + e * .38, cx - 76, U, cx, U).q(R, y, True).q(cx + 14, yo, False).c(cx - 40, yo, xl + n + 26, yo - 14, xl + n, yo - 38).l(xl + n, CAP, xl, CAP, xl, yo - 78)
    k.c(xl + 42, yo - h - 14, cx - 40, yo - h, cx + 8, yo - h).q(R - s, y, True, STEMPEL).q(cx - 4, U + h, False, STEMPEL).c(cx - 84, U + h, L + t + 18, U + e * .5 + V * .55, L + t, U + e + V).l(L, U + e + V)
    return plus(k.zu(), arm(m, xl, 366, CAP, -1, m.V * .95)), "o", "r"
def z_6(m):
    """Rücken wie die linke Hälfte der 0 (aufrechte Achse), darin der gestempelte Bauch."""
    s, h, t, V = m.s, m.h, m.t, m.V; B = 424; yo = CAP * .60; y = CAP * .42; yb = (U + yo) / 2; cx = 232; X = 394; e = 84
    schale = minus(oval(0, U, B, yo), punze(s, U + h, B - s, yo - h))
    k = K(X, O_ - e).c(X - 34, O_ - e * .38, cx + 66, O_, cx, O_).q(0, y, True).l(0, yb, s, yb, s, y).q(cx + 4, O_ - h, False, STEMPEL).c(cx + 78, O_ - h, X - t - 16, O_ - e * .5 - V * .55, X - t, O_ - e - V).l(X, O_ - e - V)
    return plus(schale, k.zu()), "r", "r"
def z_9(m): p, a, b = z_6(m); return drehen(p, 212, CAP / 2), "r", "r"
def z_7(m):
    w = 396; xu = 100; b = hw(m.d * .9, w - xu, CAP); return plus(eck((xu, 0), (xu + b, 0), (w, CAP), (w - b * .96, CAP)), arm(m, w - b * .5, 0, CAP, -1)), "o", "o"
def z_8(m):
    s, h = m.s, m.h; B = 424; b = 372; x = (B - b) / 2; ym = CAP * .545
    return minus(plus(oval(0, U, B, ym + h / 2), oval(x, ym - h / 2, x + b, O_)), punze(s, U + h, B - s, ym - h / 2), punze(x + s * .95, ym + h / 2, x + b - s * .95, O_ - h)), "r", "r"

# ---------------------------------------------------------------- Satzzeichen
def R_(m): return max(m.s * .62, 36)
def s_punkt(m): r = R_(m); return scheibe(0, r - 6, r), "p", "p"
def komma(m, x, y, g=1.0):
    r = R_(m) * g; return plus(scheibe(x, y, r), K(x + r, y).c(x + r * 1.02, y - r * 1.5, x + r * .1, y - r * 2.5, x - r * .9, y - r * 3.1).l(x - r * 1.05, y - r * 2.8).c(x - r * .3, y - r * 2.1, x + r * .25, y - r * 1.4, x + r * .1, y - r * .7).zu())
def s_komma(m): return komma(m, 0, R_(m) - 6), "p", "p"
def s_doppel(m): r = R_(m); return plus(scheibe(0, r - 6, r), scheibe(0, XH - r, r)), "p", "p"
def s_semi(m): r = R_(m); return plus(komma(m, 0, r - 6), scheibe(0, XH - r, r)), "p", "p"
def s_mitte(m): return scheibe(0, CAP * .40, R_(m)), "p", "p"
def s_binde(m): y = CAP * .37; b = max(m.h * 1.17, 28); return kasten(0, y - b / 2, 190, y + b / 2), "p", "p"
def s_halb(m): y = CAP * .37; b = max(m.h * 1.17, 28); return kasten(0, y - b / 2, 440, y + b / 2), "p", "p"
def s_geviert(m): y = CAP * .37; b = max(m.h * 1.17, 28); return kasten(0, y - b / 2, 760, y + b / 2), "p", "p"
def s_ausruf(m):
    r = R_(m); a = m.s * .56; b = m.h * .6; return plus(eck((-a, CAP + OV), (a, CAP + OV), (b, 205), (-b, 205)), scheibe(0, r - 6, r)), "p", "p"
def s_frage(m):
    s, h, t = m.s, m.h, m.t; r = R_(m); L = 0; R = 336; cx = 160; e = 86; V = m.V * .9; y = CAP * .745; x = 158
    k = K(L, O_ - e).c(L + 34, O_ - e * .38, cx - 66, O_, cx, O_).q(R, y, True).c(R, CAP * .53, x + h * .62, CAP * .49, x + h * .62, 205).l(x - h * .62, 205)
    k.c(x - h * .62, CAP * .47, R - s, CAP * .56, R - s, y).q(cx - 4, O_ - h, False, STEMPEL).c(cx - 72, O_ - h, L + t + 14, O_ - e * .5 - V * .55, L + t, O_ - e - V).l(L, O_ - e - V)
    return plus(k.zu(), scheibe(x, r - 6, r)), "o", "o"
def _auf(m, x, y): return drehen(komma(m, x, y, .92), x, y)
def s_apo(m): return komma(m, 0, CAP - R_(m) + 14, .92), "p", "p"
def s_apoauf(m): r = R_(m) * .92; return _auf(m, 0, CAP - r * 3), "p", "p"
def _dq(m): return R_(m) * 2.65
def s_unten(m): y = R_(m) - 6; return plus(komma(m, 0, y, .92), komma(m, _dq(m), y, .92)), "p", "p"
def s_zu(m): y = CAP - R_(m) + 14; return plus(komma(m, 0, y, .92), komma(m, _dq(m), y, .92)), "p", "p"
def s_offen(m): y = CAP - R_(m) * 2.76; return plus(_auf(m, 0, y), _auf(m, _dq(m), y)), "p", "p"
def _strich(m, x): a = m.s * .46; b = m.h * .5; return eck((x - a, CAP + OV), (x + a, CAP + OV), (x + b, CAP * .68), (x - b, CAP * .68))
def s_einf(m): return _strich(m, 0), "p", "p"
def s_dopf(m): return plus(_strich(m, 0), _strich(m, m.s * 1.9)), "p", "p"
def s_klauf(m): s = m.s * .8; h = m.h * .8; return K(170, CAP + 60).c(56, CAP - 60, 0, CAP * .66, 0, CAP * .42).c(0, CAP * .18, 56, -50, 170, -170).l(170 + h * .3, -170 + h).c(96, -50, s, CAP * .2, s, CAP * .42).c(s, CAP * .64, 96, CAP - 60, 170 + h * .3, CAP + 60 - h).zu(), "p", "k"
def s_klzu(m): p = s_klauf(m)[0]; return drehen(p, 85, (CAP - 110) / 2), "k", "p"
def s_quer(m): return schraeg(300, CAP + 40, 0, -80, m.n)[0], "p", "p"
def s_plus(m): b = m.h * 1.15; y = CAP * .37; return plus(kasten(0, y - b / 2, 360, y + b / 2), kasten(180 - b / 2, y - 180, 180 + b / 2, y + 180)), "p", "p"
def s_mal(m):
    y = CAP * .37; b = m.h * .82; q = 135; return plus(eck((-q, y - q + b), (-q + b, y - q), (q, y + q - b), (q - b, y + q)), eck((q, y - q + b), (q - b, y - q), (-q, y + q - b), (-q + b, y + q))), "p", "p"
def s_gleich(m): b = m.h * 1.15; y = CAP * .37; return plus(kasten(0, y + 44, 340, y + 44 + b), kasten(0, y - 44 - b, 340, y - 44)), "p", "p"
def s_prozent(m):
    h = m.h; s = m.s * .72; B = 236; H = 330
    o = lambda x, y: minus(oval(x, y, x + B, y + H), punze(x + s, y + h * .9, x + B - s, y + H - h * .9))
    return plus(o(0, O_ - H), o(372, U), schraeg(452, O_, 128, U, m.n * .95)[0]), "r", "r"
def s_euro(m):
    p = cform(m, 0, 480, U, O_, 440, 450, 78, 70); b = m.h
    return plus(p, kasten(-66, CAP * .555, 300, CAP * .555 + b), kasten(-66, CAP * .425, 278, CAP * .425 + b)), "o", "o"
def s_und(m):
    """&: Abstrich als kräftige Diagonale, Aufstriche als Haarstriche, zwei gestempelte Augen."""
    s, h, n = m.s, m.h, m.n
    W = [((450, 358), (420, 190), (330, U + h / 2), (196, U + h / 2)), ((196, U + h / 2), (92, U + h / 2), (s / 2, 76), (s / 2, 176)), ((s / 2, 176), (s / 2, 290), (150, 350), (232, 408)),
         ((232, 408), (316, 466), (352, 508), (352, 574)), ((352, 574), (352, 650), (314, O_ - h / 2), (252, O_ - h / 2)), ((252, O_ - h / 2), (190, O_ - h / 2), (146, 652), (146, 578)), ((146, 578), (146, 500), (190, 440), (246, 366)), ((246, 366), (330, 254), (408, 150), (562, -49))]
    p = zug(W, [h * 1.1, h, s, h * 1.15, s * .72, h, s * .80, s, s])
    p = minus(p, kasten(400, -200, 900, 0))
    x = 524; b = hw(s, 116, 150)
    return plus(p, serife(m, x - b / 2, x + b / 2, 0, 1, -.77, -.77, L=0, R=m.L), serife(m, 452.8 - h * .56, 451.6 + h * .5, 366, -1, .225, .225, L=62, R=62, B=40)), "r", "d"
def s_par(m):
    """§: zwei S-Bögen um ein Auge."""
    s = m.s * .86; h, t = m.h, m.t; L = 0; R = 330; V = m.V * .72; cx = 165; T = O_; D = -92; cy = (T + D) / 2
    a, b, w = 30, 300, s
    W = [((172, T - h / 2), (96, T - h / 2), (a + 18, T - 62), (a + 18, T - 132)), ((a + 18, T - 132), (a + 18, T - 270), (b + 10, T - 270), (b + 10, cy - 28)),
         ((b + 10, cy - 28), (b + 10, cy - 78), (284, cy - 112), (204, cy - 146))]
    p = zug(W, [h, s, s, h]); X = 292; e = 60; ro = X - 172; v = V * 1.05
    p = plus(p, K(X, T - e).c(X - ro * .22, T - e * .38, 172 + ro * .42, T, 172, T).l(170, T, 170, T - h, 172, T - h).c(172 + ro * .56, T - h, X - t - ro * .10, T - e * .5 - v * .55, X - t, T - e - v).l(X, T - e - v).zu()); return plus(p, drehen(p, cx, cy)), "o", "o"

GROSS = {c: globals()["g_" + c] for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}; GROSS["ẞ"] = g_ESZ
KLEIN = {c: globals()["k_" + c] for c in "abcdefghijklmnopqrstuvwxyz"}; KLEIN["ß"] = k_sz
ZIFFERN = {c: globals()["z_" + c] for c in "0123456789"}
SATZ = {".": s_punkt, ",": s_komma, ":": s_doppel, ";": s_semi, "·": s_mitte, "-": s_binde, "–": s_halb, "—": s_geviert, "!": s_ausruf, "?": s_frage, "’": s_apo, "‘": s_apoauf, "„": s_unten, "“": s_offen, "”": s_zu, "'": s_einf, '"': s_dopf,
        "(": s_klauf, ")": s_klzu, "/": s_quer, "+": s_plus, "×": s_mal, "=": s_gleich, "%": s_prozent, "€": s_euro, "&": s_und, "§": s_par}
AKZENT = {}
for z_, b_ in zip("ÄÖÜäöü", "AOUaou"): AKZENT[z_] = (b_, "trema")
for z_, b_ in zip("ÁÉÍÓÚáéíóú", "AEIOUaeiou"): AKZENT[z_] = (b_, "akut")
for z_, b_ in zip("ÀÈÙàèù", "AEUaeu"): AKZENT[z_] = (b_, "grav")
for z_, b_ in zip("ÂÊÎÔÛâêîôû", "AEIOUaeiou"): AKZENT[z_] = (b_, "zirkumflex")
def punktlos(m): return klein(m, 0), "s", "s"
def zeichnen(c, m):
    b, akz = AKZENT.get(c, (c, None)); alle = {**GROSS, **KLEIN, **ZIFFERN, **SATZ}
    p, l, r = (punktlos if akz and b == "i" else alle[b])(m)
    if akz:
        x0, _, x1, _ = p.bounds; kl = b.islower(); y = XH + 74 if kl else CAP + (38 if akz == "trema" else 62)   # Punkte tief: Abstand zur Zeile darüber
        x = {"A": 266, "a": (x0 + x1) / 2 - 8, "U": 220, "i": -4, "I": 0, "E": (x0 + x1) / 2 + 8}.get(b, (x0 + x1) / 2)
        if akz == "trema": q = max(m.s * .47, 27); a = [scheibe(x - 88, y + q, q), scheibe(x + 88, y + q, q)]
        else:
            w = m.s * .92; H = 118; e = m.h * .5
            ak = lambda v, x, w=w: K(x - v * 34, y).l(x - v * 34 + v * e, y).c(x + v * 10, y + 40, x + v * 46, y + 78, x + v * (30 + w), y + H).l(x + v * 30, y + H).c(x + v * 4, y + 80, x - v * 18, y + 40, x - v * 34, y).zu()
            if akz == "akut": a = [ak(1, x)]
            elif akz == "grav": a = [ak(-1, x)]
            else: a = [eck((x - 92, y), (x - 92 + e * 2.4, y), (x, y + 84), (x + 92 - e * 2.4, y), (x + 92, y), (x + m.s * .3, y + H), (x - m.s * .3, y + H))]
        p = plus(p, *a)
    return p, l, r
