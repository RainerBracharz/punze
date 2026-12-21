# Punze (beta 0.9.1)

My first attempt at turning a type idea into an actual font. I am a consultant, not a type designer, so please read this as a learning project, not a finished typeface. Honest, harsh criticism is exactly what I am looking for.

![Punze specimen](specimen/specimen-a.png)

## Version 3 (work in progress, branch `version-3`)

Version 2 had the right idea but rough outlines: the simulated tools left faceted curves and small steps, and a broken counter in the U of the Text cut. Version 3 keeps the idea and redraws every letter with clean curves.

- **One contrast rule.** Pointed pen, vertical axis: downstrokes are thick, upstrokes and horizontals are thin, in every letter.
- **Blank and counterpunch.** Round letters are still a solid blank minus a counter that is squarer than the outside. That is the character of Punze, best seen in O and Q. The outside is now drawn directly as a smooth curve; the simulated file of Version 2 is gone.
- **Cuts.** Stem and hairline: 1000: 70/26, 750: 56/23, 585: 43/20, Text: 90/38 for sizes below about 44 px and small screens.
- **Characters.** A to Z, a to z, Ä Ö Ü ß ẞ, common accents, figures, punctuation, & § % € and basic maths signs.
- **Spacing.** Side bearings and kerning are measured from the white space between letters. Font Bakery (check-universal) reports no failures.

Source: `source/v3` (`python source/v3/punze3.py`). Fonts: `fonts/v3`.

![Version 2 and 3](specimen/v3/punze-3-vorher-nachher.png)

## Version 2 (branch `version-2`)

Ralf Herrmann pointed out that Punze lacks an understanding of stroke modulation: every stroke was thinned on its own (thick, thin, thick), instead of thick and thin coming from one evenly guided tool. He was right, and Version 2 is rebuilt around that.

- **One tool.** Every letter is a skeleton of centre lines. The outlines are the trace of one pointed pen with a vertical axis moved along those lines: thick and thin follow only from the direction of a stroke. No stroke is modulated by hand, and every diagonal (Z and ẞ included) uses the same pen.
- **Made like a punch.** The process follows real punchcutting. First the pen draws a solid blank. Then a counterpunch is struck into every counter, open or closed, round or straight (n, h, H, E, V, A, 4 and so on); letters that share a counter shape share one punch (b d p q g, h n u, O Q, P R). Last, the outside is filed: every outer contour is rebuilt in one continuous pass from a fixed set of files, flat ones for straights and half-round ones with fixed radii for curves, each file starting where and in the direction the last one stopped. The pen gives the contrast, the punch the inside, the file the outside.
- **Fixed measures.** Stem and hairline per grade: 1000: 70/22, 750: 56/20, 585: 42/18. Bowl tension 0.72 for all letters.
- **Sizes.** 1000 for text from about 8 pt, 750 from about 9 pt. 585 is a display grade for 14 pt and larger (negative: larger still); it stays deliberately light.
- **Checked.** Font Bakery (check-universal) without failures; every letter pair measured so that no pair touches.

Source: `source/v2/feder.py` (the pen) and `source/v2/punze2.py` (the letters). Fonts: `fonts/v2-spitz`. Currently A to Z, Ä Ö Ü, ẞ, figures, € and basic punctuation; the remaining accents will follow.

![Before and after](specimen/v2/punze-vorher-nachher.png)

## The idea

*Punze* is German for three things at once: the counter of a letter, a punch used to strike it, and the hallmark stamped on gold and silver. The font tries to carry all three:

- The counters are drawn tighter than the outer shapes, as if struck with a punch.
- There are three grades named after hallmark fineness: **1000**, **750** and **585**. From 1000 to 585 the strokes thin out more and more towards the middle.

It is a capitals-only display serif meant for headlines from about 24 px up. Lowercase input is mapped to the capitals.

## How it was made (please read)

This font was made with AI. I set the brief and made the decisions; Claude (Anthropic) designed the letters and constructed them in Python code (`source/`), point by point. Several rounds of AI reviewers judged the results against an established display serif. Before this beta, two people looked at it: one found it too angular and not particularly beautiful, the other pointed out that S was too narrow and R too wide (fixed in 0.9.1).

I am disclosing this up front because I think it matters for how you judge it, and because I am genuinely curious what people who draw type by hand see in it.

## What I would like to know

1. What do you notice first, good or bad?
2. Does it have a character of its own, or does it feel generic?
3. Which letters fall out of the family?
4. Is the spacing right?
5. Is the "angular" impression a flaw of the concept or of the execution?
6. Is there anything worth developing further, or should I stop here?

Feedback is welcome as a GitHub issue or in the TypeDrawers thread.

![Character set](specimen/specimen-b.png)
![In use](specimen/specimen-c.png)

## Contents

- `fonts/ttf`, `fonts/woff2`: Punze 1000, 750, 585 (one family, three styles)
- `source/`: the Python code that builds the outlines (comments in German). Needs fontmake, ufoLib2, fontTools and skia-pathops.
- 113 glyphs: Latin capitals, German and Central European accents, figures, basic punctuation, € and &.

Known limits: no lowercase, no hinting, no Ø/Æ/Œ, overlapping contours are removed at build time.

## License

SIL Open Font License 1.1, see `OFL.txt`.

Rainer Bracharz, Bracharz Consulting, Lower Austria · https://www.bracharz.com
