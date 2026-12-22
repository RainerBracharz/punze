# -*- coding: utf-8 -*-
"""Punze: restliche Zeichen (Buchstaben, Ziffern, Satzzeichen, Akzente). Wird von punze.py geladen."""
import math
CAP = 700
def _unten(b): return -b.p["ov"] * .9

# ---- Buchstaben
def g_C(b):
    p = b.p; h = p["h"]; s = p["s"]; sr = s * p["rund"]; rx = (p["u"] + s) * .51; cx = p["sb"] * .37 + rx
    cy = CAP / 2; ry = CAP / 2 + p["ov"] - h / 2; rc = rx - sr / 2
    b.strich([(cx + rc * .92, cy + ry * .75, -.62, .78, h * 1.12), (cx + rc * .12, cy + ry, -1, 0, h, (1.02, 1)), (cx - rc, cy, 0, -1, sr),
              (cx + rc * .12, cy - ry, 1, 0, h, (1, 1.02)), (cx + rc * .97, cy - ry * .77, .62, .78, h * 1.1)], kend=0.42, kanf=0.42, keil=(-1, 1))
    return cx + rc * .98 + p["sb"] * .20
def g_D(b):
    p = b.p; x = p["sb"] + p["s"] / 2; u = p["u"]
    b.stamm(x, orr=False, ur=False); b.bauch(x, CAP, 0, x + u * 1.04); return x + u * 1.04 + p["sb"] * .42
def g_F(b):
    p = b.p; x = p["sb"] + p["s"] / 2; r = x + p["s"] / 2; u = p["u"]
    b.stamm(x, orr=False); b.arm(x, r + u * .60, CAP - p["h"] / 2, -1); b.arm(x, r + u * .42, CAP * .49, 2)
    return r + u * .60 + p["sb"] * .25
def g_J(b):
    p = b.p; s = p["s"]; h = p["h"]; xs = p["sb"] * .16 + p["u"] * .54
    b.stamm(xs, CAP * .28, CAP, unten=False, weiter=-1)
    b.strich([(xs, CAP * .281, 0, -1, b.duenn(s)), (xs - p["u"] * .25, -p["ov"] + h / 2, -1, 0, h, (1, 1.0)), (xs - p["u"] * .49, CAP * .145, -.42, .91, h * 1.12)], kanf=.60, kend=.44, keil=(0, 1))
    return xs + s / 2 + p["sb"]
def g_K(b):
    p = b.p; s = p["s"]; u = p["u"]; d = p["h"] * 1.25; x = p["sb"] + s / 2; xt = x + u * .80; y0 = CAP * .33
    b.stamm(x); b.diag(x, y0, xt, CAP, d, weiter=-1); b.serife(xt, CAP, -1)
    X = lambda y: x + (xt - x) * (y - y0) / (CAP - y0)
    yj = CAP * .53; fx = x + u * .93; b.bein(fx, X(yj), yj, s * .96, lambda a, q: a - X(q)); b.serife(fx, 0, +1, links=False)
    return fx + p["halb"] * .7 + p["sb"] * .3
def g_M(b):
    p = b.p; s = p["s"]; d = p["h"] * 1.36; dd = p["h"] * 1.25; x0 = p["sb"] + d / 2; x1 = x0 + p["u"] * 1.23; xm = (x0 + x1) / 2
    b.stamm(x0, w=d, orr=False); b.stamm(x1, w=s, ol=False)
    u = _unten(b); hw = lambda xa, xb, w: w * math.hypot(xb - xa, CAP - u) / (CAP - u) / 2; xo, xu = x1, xm
    for _ in range(6): xo = x1 - s / 2 + hw(xu, xo, dd); xu = xm - 8 + hw(xm - 8, x0 + 14, s * .94) - hw(xu, xo, dd)
    b.diag(xm - 8, u, x0 + 14, CAP, s * .94); b.diag(xu, u, xo, CAP, dd)
    return x1 + s / 2 + p["sb"]
def g_P(b):
    p = b.p; x = p["sb"] + p["s"] / 2; u = p["u"]
    b.stamm(x, orr=False); b.bauch(x, CAP, CAP * .425, x + u * .78); return x + u * .78 + p["sb"] * .38
def g_Q(b):
    from punze import g_O
    w = g_O(b); p = b.p; rx = (p["u"] + p["s"]) * .535; cx = p["sb"] * .42 + rx
    b.diag(cx + rx * .84, -116, cx + rx * .16, 6, p["s"] * .70, bug=11); return w - 12
def g_U(b):
    p = b.p; s = p["s"]; h = p["h"]; d = h * 1.5; xl = p["sb"] + s / 2; xr = xl + p["u"] * .90; xm = (xl + xr) / 2 + 4
    b.stamm(xl, CAP * .32, CAP, unten=False, weiter=-1); b.stamm(xr, CAP * .32, CAP, w=d, unten=False, weiter=-1)
    b.strich([(xl, CAP * .321, 0, -1, b.duenn(s)), (xm, -p["ov"] + h / 2, 1, 0, h), (xr, CAP * .321, 0, 1, b.duenn(d))], kanf=.60, kend=.60, dkf=.35)
    return xr + d / 2 + p["sb"]
def _v(b, xl, xr, xm, y0, yt, s, d, fuss=1):
    """Zwei Diagonalen, die unten auf Strichbreite s zusammenlaufen."""
    f = lambda x, m: math.hypot(x - m, yt - y0) / (yt - y0); e = s * fuss / 2; a = c = e
    for _ in range(6): a = s * f(xl, xm - e + a) / 2; c = d * f(xr, xm + e - c) / 2
    xb = xm - e + a; w = 2 * a; H = yt - y0
    X = lambda q, v: xb + (xl - xb) * (q - y0) / H + v * b.breite(w, (q - y0) / H) / 2
    q0 = y0; b.kanten[(round(xl), round(yt))] = ((xl - xb) / H, w / 2, H)
    while X(q0, 1) > xm + e: q0 += .5   # rechte Kante erst dort beginnen, wo sie unter der dünnen Diagonale liegt
    b.kontur([("k", [(X(y0 + H * i / 24, -1), y0 + H * i / 24) for i in range(25)]), ("k", [(X(q, 1), q) for q in [yt - (yt - q0) * i / 24 for i in range(25)]])])
    b.poly([(xm - e, y0), (xm + e, y0), (xm + e, q0 + 6), (X(q0, 1) - 4, q0 + 6)])
    b.diag(xm + e - c, y0, xr, yt, d)
def g_V(b):
    p = b.p; w = p["u"] * 1.06; xl = p["sb"] * .2 + p["halb"] * .5 + 18; xr = xl + w
    _v(b, xl, xr, xl + w * .51, _unten(b), CAP, p["s"], p["h"] * 1.25, .82); b.serife(xl, CAP, -1); b.serife(xr, CAP, -1)
    return xr + p["halb"] * .5 + 18 + p["sb"] * .2
def g_Y(b):
    p = b.p; w = p["u"] * 1.0; xl = p["sb"] * .2 + p["halb"] * .5 + 18; xr = xl + w; xm = xl + w * .51; y0 = CAP * .40
    b.stamm(xm, 0, y0 + 2, oben=False); _v(b, xl, xr, xm, y0, CAP, p["s"], p["h"] * 1.25); b.serife(xl, CAP, -1); b.serife(xr, CAP, -1)
    return xr + p["halb"] * .5 + 18 + p["sb"] * .2
def g_X(b):
    p = b.p; w = p["u"] * .94; xl = p["sb"] * .25 + p["halb"] * .6 + 14; xr = xl + w; d = p["h"] * 1.25
    b.diag(xr, 0, xl + 16, CAP, p["s"]); b.diag(xl, 0, xr - 20, CAP, d)
    for x, y, r in ((xl, 0, 1), (xr, 0, 1), (xl + 16, CAP, -1), (xr - 20, CAP, -1)): b.serife(x, y, r)
    return xr + p["halb"] * .6 + 14 + p["sb"] * .25
def g_sz(b):
    p = b.p; s = p["s"]; h = p["h"]; u = p["u"]; x = p["sb"] + s / 2; o = p["ov"]
    b.stamm(x, 0, CAP * .67, oben=False, ur=False, weiter=1); b.halbfuss(x)
    b.strich([(x, CAP * .669, 0, 1, b.duenn(s)), (x + u * .34, CAP - h / 2, 1, 0, h), (x + u * .75, CAP - h * .5, 1, 0, h)], kanf=.74, kend=.4, fk=(0, 1))
    b.diag(x + u * .40, CAP * .56 - h, x + u * .75, CAP, h * 1.42)
    b.strich([(x + u * .40, CAP * .56 - h / 2, 1, 0, h), (x + u * .95 - s * .55, CAP * .285, 0, -1, s * 1.08), (x + u * .52, -o + h / 2, -1, 0, h, (1, .95)),
              (x + u * .295, CAP * .105, -.55, .84, h * 1.1)], kanf=.62, k=.60, kend=.44, keil=(0, 1))
    return x + u * .95 + p["sb"] * .34

# ---- Ziffern, alle gleich breit
ZW = 530
def z_0(b):
    p = b.p; h = p["h"]; s = p["s"] * 1.08; cx = ZW / 2; rc = p["u"] * .392 - s / 2; ry = CAP / 2 + p["ov"] - h / 2; cy = CAP / 2
    b.strich([(cx + rc, cy, 0, 1, s), (cx, cy + ry, -1, 0, h), (cx - rc, cy, 0, -1, s), (cx, cy - ry, 1, 0, h)], zu=True, fk=(1, 3)); return ZW
def z_1(b):
    p = b.p; s = p["s"]; x = ZW / 2 + 18
    b.stamm(x, oben=False); w = p["h"] * 1.2; m = .74; f = math.hypot(1, m); x0 = x - s / 2; L = 145; T = (x0 - L, CAP - m * L)   # Fahne läuft bündig in die Stammecke
    b.poly([(x0, CAP), T, (T[0], T[1] - .85 * w * f), (x0 + 10, CAP + 10 * m - w * f), (x0 + 10, CAP)]); return ZW
def z_2(b):
    p = b.p; h = p["h"]; s = p["s"]; cx = ZW / 2; r = p["u"] * .36
    b.strich([(cx - r * .90, CAP * .85, .50, .87, h * 1.12), (cx - r * .02, CAP + p["ov"] - h / 2, 1, 0, h, (.91, 1)), (cx + r - s * .5, CAP * .735, 0, -1, s * 1.04),
              (cx - r * .92, h * .55, -.66, -.75, h * 1.2)], kanf=.44, k=.57, kend=.50, keil=(1, 0))
    b.arm(cx - r * .985, cx + r * 1.06, h / 2, +1); return ZW
def z_3(b):
    p = b.p; h = p["h"]; s = p["s"]; cx = ZW / 2; r = p["u"] * .36; ym = CAP * .535
    b.strich([(cx - r * .84, CAP * .855, .50, .87, h * 1.12), (cx - r * .02, CAP + p["ov"] - h / 2, 1, 0, h, (.91, 1)), (cx + r * .90 - s * .5, CAP * .765, 0, -1, s * .98),
              (cx - r * .20, ym, -1, 0, h * .55)], kanf=.44, k=.57, kend=.60, keil=(1, 0))
    b.strich([(cx - r * .20, ym, 1, 0, h * .55), (cx + r * 1.04 - s * .5, CAP * .265, 0, -1, s * 1.08), (cx - r * .04, -p["ov"] + h / 2, -1, 0, h, (1, .91)),
              (cx - r * .96, CAP * .150, -.50, .87, h * 1.12)], kanf=.60, k=.57, kend=.44, keil=(0, 1))
    return ZW
def z_4(b):
    p = b.p; h = p["h"]; s = p["s"]; xs = ZW / 2 + 92; xl = ZW / 2 - 225; yq = CAP * .265
    b.stamm(xs, oben=False); w = h * 1.35; xt = xs
    for _ in range(6): xt = xs - s / 2 + w * math.hypot(xt - xl - 24, CAP - yq + h / 2) / (CAP - yq + h / 2) / 2
    b.diag(xl + 24, yq - h / 2, xt, CAP, w); b.arm(xl + 34, xs + 130, yq, 2); return ZW
def z_5(b):
    p = b.p; h = p["h"]; s = p["s"]; cx = ZW / 2; r = p["u"] * .36; d = h * 1.35; xl = cx - r * .72
    b.arm(xl - d / 2, cx + r * .86, CAP - h / 2, -1); b.stab(CAP * .56, CAP - h * 1.02, d, lambda q, v: (xl + v, q)); b.rect(xl - d / 2, CAP - h * 1.03, xl + d / 2, CAP - h * .3); yf = CAP * .522 - h * .4 * .74; b.poly([(xl - d / 2, yf + 26), (xl + 2 + h * .4 * .67, yf), (xl + d / 2, yf + (d / 2 - 2 - h * .4 * .67) * .9 + 1), (xl + d / 2, CAP * .565), (xl - d / 2, CAP * .565)])
    b.strich([(xl + 2, CAP * .522, .74, .67, h * .8), (cx - r * .02, CAP * .622 - h / 2, 1, 0, h), (cx + r * 1.02 - s * .5, CAP * .305, 0, -1, s * 1.08),
              (cx - r * .06, -p["ov"] + h / 2, -1, 0, h, (1, .91)), (cx - r * .96, CAP * .150, -.50, .87, h * 1.12)], kanf=.45, k=.57, kend=.44, keil=(0, 1)); return ZW
def z_6(b):
    p = b.p; h = p["h"]; s = p["s"]; cx = ZW / 2; r = p["u"] * .385; xl = cx - r + s * .54
    b.strich([(cx + r * .88, CAP * .868, -.50, .87, h * 1.12), (cx + r * .16, CAP + p["ov"] - h / 2, -1, 0, h, (1.0, 1)), (xl, CAP * .40, 0, -1, s * 1.08),
              (cx + r * .02, -p["ov"] + h / 2, 1, 0, h), (cx + r - s * .52, CAP * .295, 0, 1, s * 1.04), (cx + r * .06, CAP * .605 - h / 2, -1, 0, h),
              (xl + 4, CAP * .43, -.50, -.87, h * .9)], kanf=.42, k=.58, kend=.5, keil=(-1, 0)); return ZW
def z_7(b):
    p = b.p; h = p["h"]; s = p["s"]; xl = ZW / 2 - 195; xr = ZW / 2 + 205
    b.arm(xr - s * .8, xl, CAP - h / 2, -1); b.diag(xl + 110, 0, xr - s * .54, CAP, s * .93); return ZW
def z_8(b):
    p = b.p; h = p["h"]; s = p["s"]; cx = ZW / 2; ym = CAP * .535
    for yo, yu, r, w in ((CAP + p["ov"], ym - h / 2, p["u"] * .325, s * .96), (ym + h / 2, -p["ov"], p["u"] * .385, s * 1.06)):
        cy = (yo + yu) / 2; ry = (yo - yu) / 2 - h / 2; rc = r - w / 2
        b.strich([(cx + rc, cy, 0, 1, w), (cx, cy + ry, -1, 0, h), (cx - rc, cy, 0, -1, w), (cx, cy - ry, 1, 0, h)], zu=True, fk=(1, 3), k=.60)
    return ZW
def z_9(b):
    b.abb = (-1, ZW, CAP); z_6(b); b.abb = (1, 0, 0); return ZW

# ---- Satzzeichen
def _r(b): return b.p["s"] * .74 * (1 - b.p["taille"] * .24)
def _punkt(b, x, y, r=None):
    r = r or _r(b); n = 48; b.kontur([("k", [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)])])
def _komma(b, x, y):
    r = _r(b); _punkt(b, x, y, r)
    b.strich([(x + r * .52, y + r * .1, 0, -1, r * .92), (x - r * .75, y - r * 3.1, -.66, -.75, 9)], kanf=.6, taille=False)
def s_period(b): r = _r(b); m = b.p["sb"] * .34; _punkt(b, m + r, r - 6); return 2 * (m + r)
def s_comma(b): r = _r(b); m = b.p["sb"] * .6; _komma(b, m + r, r - 6); return 2 * (m + r)
def s_colon(b): r = _r(b); m = b.p["sb"] * .65; _punkt(b, m + r, r - 6); _punkt(b, m + r, CAP * .56); return 2 * (m + r)
def s_semi(b): r = _r(b); m = b.p["sb"] * .65; _komma(b, m + r, r - 6); _punkt(b, m + r, CAP * .56); return 2 * (m + r)
def s_mitte(b): r = _r(b); m = b.p["sb"] * .6; _punkt(b, m + r, CAP * .5); return 2 * (m + r)
def s_bullet(b): r = _r(b) * 1.7; m = b.p["sb"] * .6; _punkt(b, m + r, CAP * .5, r); return 2 * (m + r)
def _strichlein(l):
    def f(b): m = b.p["sb"] * (.55 if l < 300 else .75); b.arm(m, m + l, CAP * .47); return 2 * m + l
    return f
def s_excl(b):
    p = b.p; r = _r(b); x = p["sb"] * .75 + r; o = p["s"] * .62; u = p["s"] * .20
    b.poly([(x - o, CAP), (x + o, CAP), (x + u, CAP * .225), (x - u, CAP * .225)]); _punkt(b, x, r - 6); return 2 * x
def s_quest(b):
    p = b.p; h = p["h"]; s = p["s"]; r = p["u"] * .31; cx = p["sb"] * .27 + r; rp = _r(b)
    b.strich([(cx - r * .88, CAP * .855, .50, .87, h * 1.12), (cx - r * .02, CAP + p["ov"] - h / 2, 1, 0, h, (.91, 1)), (cx + r - s * .5, CAP * .745, 0, -1, s * 1.02),
              (cx, CAP * .225, 0, -1, h)], kanf=.44, k=.57, kend=.50, keil=(1, 0))
    _punkt(b, cx, rp - 6); return cx + r + p["sb"] * .45
def _klammer(ri):
    def f(b):
        p = b.p; t = 135; m = p["sb"] * .62; xa, xi = (m + t, m + 24) if ri < 0 else (m, m + t - 24); q = -ri
        b.strich([(xa, CAP + 70, -.51 * q, -.86, h0(b)), (xi, CAP / 2 - 30, 0, -1, p["s"] * .8), (xa, -130, .51 * q, -.86, h0(b))], kanf=.40, kend=.40); return 2 * m + t
    return f
def h0(b): return b.p["h"] * .6
def s_slash(b): p = b.p; b.diag(40, -90, 330, CAP + 50, p["h"] * 1.3); return 370
def _hoch(n, dreh, unten=False):
    """Anführungszeichen aus dem Komma: 9-Form oder gedreht (6-Form)."""
    def f(b):
        r = _r(b); m = b.p["sb"] * .6; dx = r * 2 + 34; w = 2 * (m + r) + (n - 1) * dx; y = r - 6 if unten else CAP - r
        if dreh: b.abb = (-1, w, 2 * CAP - r * 4.1)
        for i in range(n): _komma(b, m + r + i * dx, y)
        b.abb = (1, 0, 0); return w
    return f
def _gerade(n):
    def f(b):
        s = b.p["s"]; m = b.p["sb"] * .6; w = 2 * m + s + (n - 1) * (s + 44)
        for i in range(n): x = m + s / 2 + i * (s + 44); b.poly([(x - s * .5, CAP), (x + s * .5, CAP), (x + s * .18, CAP * .70), (x - s * .18, CAP * .70)])
        return w
    return f
def _rechen(*ys):
    def f(b):
        m = b.p["sb"] * .6; l = ZW - 2 * m
        for y in ys: b.quer(m, m + l, CAP * y)
        return ZW
    return f
def s_plus(b): w = _rechen(.48)(b); b.stab(CAP * .48 - 215, CAP * .48 + 215, b.p["h"], lambda q, v: (ZW / 2 + v, q)); return w
def s_euro(b):
    p = b.p; h = p["h"]; s = p["s"]; cy = CAP / 2; ry = CAP / 2 + p["ov"] - h / 2; cx = ZW / 2 + 52; rc = 218
    b.strich([(cx + rc * .90, cy + ry * .75, -.60, .80, h * 1.12), (cx + rc * .12, cy + ry, -1, 0, h, (1.02, 1)), (cx - rc, cy, 0, -1, s * 1.05),
              (cx + rc * .12, cy - ry, 1, 0, h, (1, 1.02)), (cx + rc * .92, cy - ry * .77, .60, .80, h * 1.1)], kend=0.42, kanf=0.42, keil=(-1, 1))
    for y, l in ((.555, 150), (.445, 120)): b.arm(cx - rc - 75, cx - rc + 75 + l, CAP * y)
    return ZW

def s_und(b):
    p = b.p; h = p["h"]; s = p["s"]; o = p["ov"]; m = p["sb"] * .45
    b.diag(m + 478, 0, m + 478 - 150 * .90, 150, s * .94, weiter=1); b.serife(m + 478, 0, 1, links=False)
    b.strich([(m + 478 - 134, 149, -.67, .742, b.duenn(s * .94)), (m + 112 + s * .35, CAP * .775, 0, 1, s * .78), (m + 222, CAP + o - h / 2, 1, 0, h), (m + 318, CAP * .80, 0, -1, s * .74),
              (m + 175, CAP * .535, -.78, -.62, h), (m + s * .55, CAP * .245, 0, -1, s * 1.08), (m + 178, -o + h / 2, 1, 0, h), (m + 432, CAP * .44, .28, .96, h)], kanf=.40, k=.56, kend=.46)
    b.arm(m + 345, m + 520, CAP * .45); return m + 535 + p["sb"] * .25
def s_prozent(b):
    p = b.p; h = p["h"] * .85; s = p["s"] * .70; m = p["sb"] * .45; rx = 108; ry = 172
    for cx, cy in ((m + rx, CAP + 8 - ry), (m + rx + 392, ry - 8)):
        b.strich([(cx + rx - s / 2, cy, 0, 1, s), (cx, cy + ry - h / 2, -1, 0, h), (cx - rx + s / 2, cy, 0, -1, s), (cx, cy - ry + h / 2, 1, 0, h)], zu=True, fk=(1, 3), k=.60)
    b.diag(m + 128, 0, m + 478, CAP, p["h"] * 1.1); return 2 * m + 2 * rx + 392

# ---- Akzente: zeichnen um x, liefern nichts
AY = CAP + 62
def a_punkte(b, x): r = _r(b) * .74; [_punkt(b, x + d, AY + r + 10, r) for d in (-93, 93)]
def a_punkt(b, x): r = _r(b) * .9; _punkt(b, x, AY + r + 8, r)
def a_akut(b, x): s = b.p["s"]; b.poly([(x - 42, AY), (x - 16, AY), (x + 74, AY + 122), (x + 4, AY + 122)])
def a_grav(b, x): b.poly([(x + 42, AY), (x + 16, AY), (x - 74, AY + 122), (x - 4, AY + 122)])
def a_zirk(b, x): b.poly([(x - 108, AY), (x - 78, AY), (x, AY + 74), (x + 78, AY), (x + 108, AY), (x + 24, AY + 112), (x - 24, AY + 112)])
def a_haken(b, x): b.poly([(x - 108, AY + 112), (x - 78, AY + 112), (x, AY + 38), (x + 78, AY + 112), (x + 108, AY + 112), (x + 24, AY), (x - 24, AY)])
def a_ring(b, x):
    w = b.p["h"] * .95; r = 60; y = AY + r + 4; n = 48
    for q, l in ((r + w / 2, False), (r - w / 2, True)): b.kontur([("k", [(x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n)) for i in range(n + 1)])], loch=l)
def a_tilde(b, x):
    h = b.p["h"]; b.strich([(x - 112, AY + 22, .35, .94, h * .8), (x - 52, AY + 74, 1, -.02, h * 1.35), (x + 52, AY + 38, 1, .02, h * 1.35), (x + 112, AY + 90, .35, .94, h * .8)], kanf=.5, kend=.5, k=.5, taille=False)
def a_cedille(b, x):
    h = b.p["h"]; b.stab(-62, 4, h * .9, lambda q, v: (x + v, q))
    b.strich([(x - 4, -58, 1, 0, h * .8), (x + 58, -118, 0, -1, b.p["s"] * .72), (x - 62, -186, -.95, .30, h * .5)], kanf=.6, kend=.6, taille=False)

BUCH = {"C": g_C, "D": g_D, "F": g_F, "J": g_J, "K": g_K, "M": g_M, "P": g_P, "Q": g_Q, "U": g_U, "V": g_V, "X": g_X, "Y": g_Y, "ẞ": g_sz}
ZIFF = {str(i): f for i, f in enumerate((z_0, z_1, z_2, z_3, z_4, z_5, z_6, z_7, z_8, z_9))}
SATZ = {".": s_period, ",": s_comma, ":": s_colon, ";": s_semi, "·": s_mitte, "•": s_bullet, "-": _strichlein(210), "–": _strichlein(480), "—": _strichlein(720),
        "!": s_excl, "?": s_quest, "(": _klammer(-1), ")": _klammer(1), "/": s_slash, "’": _hoch(1, False), "‘": _hoch(1, True), "”": _hoch(2, False), "“": _hoch(2, True),
        "‚": _hoch(1, False, True), "„": _hoch(2, False, True), '"': _gerade(2), "'": _gerade(1), "+": s_plus, "−": _rechen(.48), "=": _rechen(.40, .56), "€": s_euro, "&": s_und, "%": s_prozent}
AKZ = {a_punkte: "ÄÖÜËÏŸ", a_punkt: "ŻĖĠĊ", a_akut: "ÁÉÍÓÚÝĆŃŚŹŔĹ", a_grav: "ÀÈÌÒÙ", a_zirk: "ÂÊÎÔÛ", a_haken: "ŠŽČŘĚŇĎŤ", a_ring: "ÅŮ", a_tilde: "ÃÑÕ", a_cedille: "ÇŞ"}
MITTE = {"A": -12, "L": -150, "E": 8, "R": -20, "D": -10, "C": 14, "G": 14}   # Akzentmitte gegen die Zeichenmitte
