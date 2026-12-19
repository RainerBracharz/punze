# Punze (beta 0.9.1)

My first attempt at turning a type idea into an actual font. I am a consultant, not a type designer, so please read this as a learning project, not a finished typeface. Honest, harsh criticism is exactly what I am looking for.

![Punze specimen](specimen/specimen-a.png)

## Version 2 (work in progress, branch `version-2`)

Ralf Herrmann pointed out that Punze lacks an understanding of stroke modulation: every stroke was thinned on its own (thick, thin, thick), instead of thick and thin coming from one evenly guided tool. He was right, and Version 2 is rebuilt around that.

- **One tool.** Every letter is now a skeleton of centre lines. The outlines are the trace of a broad nib (a flat rectangle) moved along those lines at a fixed angle. Thick and thin follow only from the direction of a stroke relative to the nib. No stroke is modulated by hand any more.
- **Grades are nib angles.** 1000: 24°, 750: 16°, 585: 9°. The flatter the nib, the thinner the hairlines and the more upright the stress.
- **Two named pen manipulations, nothing else.** A steep pen (90° minus the base angle) for the thin verticals of N and M and for vertical serifs; a flat pen (0°) for the diagonal of Z.
- **Fixed measures.** Stem width, hairline, serif length and bracket radius are the same for every letter of a grade. Serifs are constructed (thickness = hairline), brackets are the only optical correction.
- **The punch stays.** All bowls share one taut curve tension (0.60 instead of 0.55 for a circle), so the counters still look struck rather than written.

Source: `source/v2/feder.py` (the nib) and `source/v2/punze2.py` (the letters). Fonts: `fonts/v2`. Currently A to Z, Ä Ö Ü, ẞ, figures, € and basic punctuation; the remaining accents will follow.

![Before and after](specimen/v2/punze-vorher-nachher.png)
![Skeleton and nib](specimen/v2/punze2-skelett-1000.png)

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
