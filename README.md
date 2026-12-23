# Punze 3

A display serif by a consultant who is not a type designer, made with AI. Punze started as a learning project and now sets all headlines on [bracharz.com](https://www.bracharz.com/). Honest, harsh criticism is still what helps most.

![Punze 3 specimen](specimen/v3/punze-3-specimen.png)

## Download

The fonts are in [`fonts/v3`](fonts/v3), as TTF and WOFF2.

| Cut | Stem / hairline | Use |
|---|---|---|
| Punze 3 1000 | 70 / 26 | headlines from about 44 px |
| Punze 3 750 | 56 / 23 | large headlines |
| Punze 3 585 | 43 / 20 | very large lines, stays deliberately light |
| Punze 3 Text | 90 / 38 | headlines below about 44 px and small screens |

339 characters plus spaces: A to Z, a to z, Ä Ö Ü ß ẞ, accented letters for most European languages in Latin script, figures, punctuation, @ # * & § % ‰, currency and maths signs, arrows and fractions.

![New characters in 3.1](specimen/v3/punze-31-characters.png)

## The idea

*Punze* is German for three things at once: the counter of a letter, a punch used to strike it, and the hallmark stamped on gold and silver. The font tries to carry all three.

- **Blank and counterpunch.** Round letters are a solid blank minus a counter that is squarer than the outside, as if struck with a punch. You see it best in O and Q.
- **One contrast rule.** Downstrokes are thick, upstrokes and horizontals are thin, as if written with a pointed pen with a vertical axis.
- **Three grades.** 1000, 750 and 585 are named after hallmark fineness. A fourth cut, Text, is for small sizes.

## How it was made (please read)

This font was made with AI. I set the brief and made the decisions; Claude (Anthropic) designed the letters and constructed them in Python code. AI reviewers judged the drafts blind, but the biggest step forward came from the criticism of a human who knows the craft.

- **Version 1** (16 December 2026): capitals only. A typographer on a type forum pointed out that it lacked an understanding of stroke modulation: every stroke was thinned on its own, instead of thick and thin coming from one evenly guided tool.
- **Version 2** (19 and 20 December): rebuilt with one simulated pen, punch and file, lowercase added. The idea was right, but the simulated tools left faceted curves and small steps.
- **Version 3** (21 and 22 December): every letter redrawn with few and clean curves. Spacing and kerning are measured from the white space between letters. Font Bakery (check-universal) reports no failures.
- **Version 3.1** (23 December): 216 more characters, drawn with the same tools. The existing letters and their spacing are unchanged.

![Version 2 and 3](specimen/v3/punze-3-vorher-nachher.png)

Whether typefaces drawn by an AI are protected by copyright is not settled. The license below gives you permission to use the font in any case.

## What I would like to know

1. Does it have a character of its own, or does it feel generic?
2. Which letters fall out of the family?
3. Is the spacing right?

Feedback is welcome as a GitHub issue.

## Contents

- `fonts/v3`, `source/v3`, `specimen/v3`: the current version. Build with `python source/v3/punze3.py` (needs fontTools and skia-pathops, comments in German).
- `fonts/v2-spitz`, `source/v2`: Version 2. The branch `version-2` keeps it as it was shown in the forum.
- `fonts/v1`, `source/v1`, `specimen/v1`: Version 1, also as release 0.9.1.

Known limits: no hinting, no Greek or Cyrillic.

## License

SIL Open Font License 1.1, see `OFL.txt`.

Rainer Bracharz, Bracharz Consulting, Lower Austria · https://www.bracharz.com
