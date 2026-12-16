# Punze (beta 0.9.1)

My first attempt at turning a type idea into an actual font. I am a consultant, not a type designer, so please read this as a learning project, not a finished typeface. Honest, harsh criticism is exactly what I am looking for.

![Punze specimen](specimen/specimen-a.png)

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
