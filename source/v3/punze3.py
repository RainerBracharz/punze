#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Punze 3 bauen: python punze3.py [ausgabeordner]
Zeichen aus zeichen.py, Zurichtung und Unterschneidung werden am Weißraum gemessen (gleicher Lichtraum für jedes Paar)."""
import os, sys, statistics
HIER = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HIER)
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools import agl
import zeichen as Z

UPM = 2000; F = UPM / 1000
STUFE = {   # Stamm, Haarstrich, Luft (Zuschlag je Seite), kleinster Abstand zweier Zeichen (min Versalien, eng Kleinbuchstaben)
    "1000": dict(s=70, h=26, luft=0, min=26, eng=36),
    "750":  dict(s=56, h=23, luft=0, min=26, eng=36),
    "585":  dict(s=43, h=20, luft=0, min=28, eng=38),
    "Text": dict(s=90, h=38, luft=9, min=32, eng=42),
}
# Seitenformen: Serife, rund, diagonal, Arm, offen, Fahne (F f r), P, G, Punkt, Klammer innen, j
SB = dict(s=40, r=40, d=12, a=30, o=30, f=16, p=34, g=39, k=14, j=20, w=54)
SATZ_SB = 40
STAMM_G = 14   # gerade Versalstämme stehen zusätzlich offener (HH, IE, EN)
VERSAL = 7   # Versalien und Ziffern stehen meist in Versalzeilen: etwas mehr Luft je Seite
# Rainers Auge geht vor: Zuschlag auf den gemessenen Wert (Einheiten je 1000)
AUGE = {("L", "A"): -9, ("A", "A"): 6, ("R", "A"): -7, ("K", "A"): -6}
# Offene Paare in Versalzeilen: Schräge neben Schräge oder Arm rückt näher als der gemessene Mittelwert
OFFEN = {"AT TA": -20, "AV VA AW WA": -26, "AY YA": -20, "LT LV LW LY": -16, "RT RV RW RY": -6}
for _p, _k in OFFEN.items(): AUGE.update({(x[0], x[1]): _k for x in _p.split()})
GERADE = "BDEFHIKLMNPRUÞ"   # links ein gerader Stamm mit Serife

def name(c): return agl.UV2AGL.get(ord(c), f"uni{ord(c):04X}")
def punkte(p):
    out = []
    for c in p.contours:
        r = RecordingPen(); c.draw(r); a = s = None
        for op, q in r.value:
            if op == "moveTo": a = s = q[0]; continue
            if op == "closePath": q = [s]; op = "lineTo"
            if op == "lineTo":
                n = max(1, int(max(abs(q[0][0] - a[0]), abs(q[0][1] - a[1])) / 4))
                out += [(a[0] + (q[0][0] - a[0]) * i / n, a[1] + (q[0][1] - a[1]) * i / n) for i in range(n + 1)]
            else:
                P = [a] + list(q); m = len(P) - 1
                for i in range(41):
                    t = i / 40; R = P
                    while len(R) > 1: R = [((1 - t) * u[0] + t * v[0], (1 - t) * u[1] + t * v[1]) for u, v in zip(R, R[1:])]
                    out.append(R[0])
            a = q[-1]
    return out
BAND = 10
def profil(p, dx):
    L, R = {}, {}
    for x, y in punkte(p):
        b = int(y // BAND); x += dx; L[b] = min(L.get(b, 1e9), x); R[b] = max(R.get(b, -1e9), x)
    return L, R

def kernen(prof, breite, st):
    """Lichtraum je Paar: Mittel der Abstände über die gemeinsame Höhe, tiefe Einbuchtungen zählen nur bis TIEF."""
    TIEF = 165
    def licht(a, b, k):
        y0, y1 = (0, Z.CAP) if not (gr(a) == "k" or gr(b) == "k") else (0, Z.XH); R = prof[a][1]; L = prof[b][0]; w = breite[a] + k; g = []; mn = 1e9
        for i in range(-24, 90):
            r = R.get(i); l = L.get(i)
            # Nachbarhöhen zählen für den kleinsten Abstand mit
            rr = max((R.get(i + j, -1e9) for j in (-1, 0, 1))); 
            if l is not None and rr > -1e8: mn = min(mn, l + w - rr)
            if y0 <= i * BAND < y1:
                rv = max(0, breite[a] - r) if r is not None else TIEF; lv = max(0, l) if l is not None else TIEF
                g.append(min(rv, TIEF) + min(lv, TIEF))
        # Mittel mit stärkerem Gewicht auf enge Stellen
        return sum(min(x, 230) for x in g) / len(g) + k, mn
    def gr(c): b = Z.AKZENT.get(c, (c, 0))[0]; return "k" if b in Z.KLEIN else "g" if b in Z.GROSS else "z" if b in Z.ZIFFERN else "s"
    ziel = {"g": statistics.mean([licht(a, b, 0)[0] for a, b in ("HH", "HO", "OH", "OO")]), "k": statistics.mean([licht(a, b, 0)[0] for a, b in ("nn", "no", "on", "oo")])}
    out = {}
    bas = [c for c in prof if c not in Z.AKZENT and c not in Z.OHNE_KERN]
    for a in bas:
        for b in bas:
            ga, gb = gr(a), gr(b)
            if ga == "s" and gb == "s": continue
            if ga == "k" and gb in "gz": continue
            q = "k" if "k" in (ga, gb) else "g"
            l, mn = licht(a, b, 0); k = (ziel[q] - l) * (.86 if "s" not in (ga, gb) else .55)
            if "s" in (ga, gb) and (a in "-–—·+=×/&§%€" or b in "-–—·+=×/&§%€"): k *= .7
            k = max(min(k, 12 if "s" in (ga, gb) else 22), -150)
            enge = st["min"] + VERSAL if q == "g" else st["eng"]
            if a in "(„‘“" or b in ")’”": enge += 12
            if a == "t" and gb == "k" or a == "1" and b in ".,": enge += 10
            if a in "EZC" and b in GERADE: enge += 54     # Arm vor Stamm: gleicher Takt wie Stamm vor Stamm
            if mn + k < enge: k = min(max(k, enge - mn), 150 if b == "j" else 60)
            if a in Z.ZIFFERN and b in ".," or a in ".," and b in Z.ZIFFERN or a in "gjy" and b in ".,;": k += 18   # Zahlen und Unterlängen: Satzzeichen frei stellen
            k += AUGE.get((a, b), 0)
            if abs(k) >= 5: out[(a, b)] = k
    return out

def bauen(stufe, ordner):
    st = STUFE[stufe]; m = Z.Masse(st["s"], st["h"]); zs = list(Z.GROSS) + list(Z.KLEIN) + list(Z.ZIFFERN) + list(Z.SATZ) + list(Z.AKZENT)
    glyf, mtx, prof, br = {}, {}, {}, {}; cmap = {0x20: "space", 0xA0: "space"}; namen = [".notdef", "space"]
    t = TTGlyphPen(None)
    for q in (((100, 0), (100, 1400), (900, 1400), (900, 0)), ((160, 60), (840, 60), (840, 1340), (160, 1340))):
        t.moveTo(q[0]); [t.lineTo(x) for x in q[1:]]; t.closePath()
    glyf[".notdef"] = t.glyph(); mtx[".notdef"] = (1000, 100); glyf["space"] = TTGlyphPen(None).glyph(); mtx["space"] = (round((186 + st["luft"] * 2) * F), 0)
    for c in zs:
        p, l, r = Z.zeichnen(c, m); basis = Z.AKZENT.get(c, (c, 0))[0]
        x0, _, x1, _ = (Z.zeichnen("O" if c == "Q" else basis, m)[0] if (c in Z.AKZENT or c == "Q") and basis != "i" else p).bounds
        if c == "j": x0 = -m.s / 2 - m.l - 36   # Haken darf unter den Nachbarn reichen, sonst klafft der Wortabstand
        if c in Z.RECHTS_FREI: x1 = p.bounds[2]
        if c in Z.ISCHMAL: x0, x1 = -m.s / 2 - m.l, m.s / 2 + m.l
        if c in "ïĩīĭĵÏĨĪĬ": q = p.bounds; x0, x1 = (x0 if c == "ĵ" else min(x0, q[0] + 16)), max(x1, q[2] - 16)   # breiter Akzent braucht eigenen Raum
        sb = lambda f: (SATZ_SB if c in Z.SATZ and f == "p" else SB[f]) * (.92 if basis in Z.KLEIN else 1) + (VERSAL if basis in Z.GROSS or basis in Z.ZIFFERN else 0) + (STAMM_G if f == "s" and basis in Z.GROSS else 0) + st["luft"]
        a, b = sb(l), sb(r); w = x1 - x0 + a + b; gn = name(c); namen.append(gn); cmap[ord(c)] = gn
        tp = TTGlyphPen(None); p.draw(Cu2QuPen(TransformPen(tp, (F, 0, 0, F, (a - x0) * F, 0)), .6, reverse_direction=True)); glyf[gn] = tp.glyph()
        mtx[gn] = (round(w * F), 0); prof[c] = profil(p, a - x0); br[c] = w
    cmap[0xAD] = name("-"); cmap[0x2011] = name("-")
    fb = FontBuilder(UPM, isTTF=True); fb.setupGlyphOrder(namen); fb.setupCharacterMap(cmap); fb.setupGlyf(glyf)
    g = fb.font["glyf"]; fb.setupHorizontalMetrics({n: (w, getattr(g[n], "xMin", 0) if g[n].numberOfContours else 0) for n, (w, _) in mtx.items()})
    fb.setupHorizontalHeader(ascent=round(950 * F), descent=round(-250 * F))
    fam = f"Punze 3 {stufe}"
    fb.setupNameTable({"familyName": fam, "styleName": "Regular", "version": "Version 3.100", "uniqueFontIdentifier": f"Punze3-{stufe}", "psName": f"Punze3-{stufe}", "fullName": fam, "typographicFamily": "Punze 3", "typographicSubfamily": stufe,
                       "copyright": "Copyright 2026 Rainer Bracharz", "licenseDescription": "SIL Open Font License 1.1", "licenseInfoURL": "https://openfontlicense.org"}, mac=False)
    fb.setupOS2(sTypoAscender=round(950 * F), sTypoDescender=round(-250 * F), usWinAscent=round(980 * F), usWinDescent=round(260 * F), sCapHeight=round(Z.CAP * F), sxHeight=round(Z.XH * F), fsSelection=0x40 | 0x80, ulCodePageRange1=1, version=4)
    fb.font["OS/2"].recalcAvgCharWidth(fb.font); fb.setupPost(underlinePosition=-200, underlineThickness=60); fb.setupHead(unitsPerEm=UPM, lowestRecPPEM=9)
    from fontTools.ttLib import newTable
    from fontTools.ttLib.tables import ttProgram
    ga = newTable("gasp"); ga.gaspRange = {0xFFFF: 0x000F}; fb.font["gasp"] = ga
    pr = newTable("prep"); pr.program = ttProgram.Program(); pr.program.fromAssembly(["PUSHW[ ]", "511", "SCANCTRL[ ]", "PUSHB[ ]", "4", "SCANTYPE[ ]"]); fb.font["prep"] = pr
    from fontTools.misc.timeTools import timestampNow; fb.updateHead(fontRevision=3.1, created=timestampNow(), modified=timestampNow())
    kern = kernen(prof, br, st); links, rechts = {}, {}
    for c in zs:
        if c in Z.ISCHMAL: continue   # breiter Akzent über schmalem Stamm: nicht wie i unterschneiden
        b = Z.AKZENT.get(c, (c, 0))[0]; rechts.setdefault(b, []).append(name(c))
        if c not in Z.RECHTS_FREI: links.setdefault(b, []).append(name(c))
    def liste(a, b): return [n for n in links[a] if b not in "j)" or n not in tief]
    tief = {name(c): x for q, x in (("ĄąĘęĮįŲų", 134 - m.h * .6), ("ĻļŅņŖŗĶķŞşŢţȘșȚțÇç", 62 - m.h * .8)) for c in q}   # Haken unter der Zeile und j weichen einander aus
    z = [f"enum pos [{n}] [{' '.join(rechts['j'])}] {round((kern.get((a, 'j'), 0) + tief[n]) * F)};" for a in links for n in links[a] if n in tief]
    z += [f"enum pos [{n}] [{name(')')}] {round((kern.get((a, ')'), 0) + 34) * F)};" for a in links for n in links[a] if n in tief]
    z += [f"enum pos [{' '.join(liste(a, b))}] [{' '.join(rechts[b])}] {round(k * F)};" for (a, b), k in sorted(kern.items()) if liste(a, b)]
    addOpenTypeFeaturesFromString(fb.font, "languagesystem DFLT dflt; languagesystem latn dflt;\nfeature kern {\nlookup k useExtension {\n" + "\n".join(z) + "\n} k;\n} kern;\n")
    os.makedirs(ordner, exist_ok=True); ziel = os.path.join(ordner, f"Punze3-{stufe}.ttf"); fb.save(ziel)
    f = fb.font; f.flavor = "woff2"; f.save(ziel.replace(".ttf", ".woff2")); return ziel, len(kern)

if __name__ == "__main__":
    o = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HIER, "..", "..", "fonts", "v3")
    for s in STUFE: print(*bauen(s, o))
