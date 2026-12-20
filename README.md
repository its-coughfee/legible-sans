# Legible Sans

A sans-serif in seven weights from Thin to Bold, made by mixing three fonts from the Roboto family. Its letter widths are evened out, so it has some of the steady rhythm of a monospaced font without the stiffness.

![Sample of Legible Sans](proof.png)

## The idea

Monospaced fonts give every letter the same room: the skinny ones are widened and the wide ones are squeezed. That makes each letter easy to pick out, but forcing every letter into an identical width makes text look stiff and strange.

Legible Sans borrows both moves, gently:

- **The skinniest letters get wider.** Letters like i, j, l and t take their broader shapes from the monospaced font.
- **The widest letters get slightly narrower.** The capitals, and m and w, take a gentle reduction in width from the semi-condensed font.

Everything in between keeps its natural proportions, so the widths are evened out without being made identical. It is not a monospaced font: letters don't line up in columns, though the digits do.

## What it's good for

Short pieces of text that need to be clear at a glance and still fit a narrow space: task lists, labels, tickets, receipts, timetables, part numbers. I'm making it for a to-do list app, where short tasks and subtasks have to stay readable on a phone held upright.

Every letter and digit has its own shape. In many typefaces a capital "i", a lowercase "L" and the digit one are nearly the same vertical stroke, and only the surrounding words tell you which is which. Here each looks different, and the zero has a stripe, so a password, a street address or a part number reads correctly the first time.

It won't suit every reader. Some people find the extra room easier, and some find it slows them down. The research doesn't yet say clearly who is which: see [RESEARCH.md](RESEARCH.md).

## Why I made it

I find monospaced text easier to read, possibly because of ADHD, and I wanted that ease in a font that looks nicer. Nobody has tested this font on readers, so what follows is my educated guess at why it works for me, drawn from published research. It is not a proven claim.

Letters that sit close together interfere with one another. The eye tends to blend neighbouring shapes instead of reading each one, an effect researchers call crowding. In most sans-serifs the letters i, j, l, t and f are thin strokes with little room of their own, which makes them easy to merge into the letter beside them. Giving them wider shapes and more room is the main thing Legible Sans does.

What the research says, with fuller notes in [RESEARCH.md](RESEARCH.md):

- **Wider narrow letters are recognised more reliably.** A study of often-misread letters found that broadening letters such as t, l and j, and adding a serif to i, made them easier to identify ([Beier and Larson, 2010](https://www.microsoft.com/en-us/research/uploads/prod/2021/06/Beier-Larson-2010-Design-Improvements-for-Frequently-Misrecognized-Letters.pdf)).
- **People with ADHD may be more affected by crowding.** Two laboratory studies found that adults with ADHD identified a letter as well as other adults when it stood alone, and worse when it was surrounded by others ([Stevens and colleagues, 2012](https://www.cambridge.org/core/journals/journal-of-the-international-neuropsychological-society/article/abs/increased-sensitivity-to-perceptual-interference-in-adults-with-attention-deficit-hyperactivity-disorder/5ED8DDAE20A452827C9772762A3AC9B2); [a later study of crowding at the centre of vision](https://pubmed.ncbi.nlm.nih.gov/42308563/)). These tested single letters, not reading, and no study has yet tested a font on readers with ADHD.
- **More room between letters helps some readers.** Children with dyslexia read more accurately, and in some studies faster, with wider letter spacing ([Zorzi and colleagues, 2012](https://pubmed.ncbi.nlm.nih.gov/22665803/); [Stagg and colleagues, 2021](https://www.aru.ac.uk/news/extra-spacing-can-boost-childrens-reading-speed)). Not every later study found the same gain.
- **Too much room has a cost.** Wider spacing slows fast readers, because the eye has to stop on more words ([Korinth and colleagues, 2020](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7090332/)). So more room is not always better.

Stopping short of a fully monospaced font is a choice about looks, not research. Forcing every letter into one width cramps m and w and makes them look odd, so here they keep close to their natural widths.

## What it's made from

- **Capitals** are mostly Roboto Semi-Condensed. A, J, L, O, Q and R are Roboto, and C, D, G, H, I and K are Roboto Mono.
- **Lowercase** is mostly Roboto, with m and w from Roboto Semi-Condensed and c, d, g and q from Roboto Mono.
- **i, j, l, t, r and f** are Roboto Mono shapes, most of them redrawn to be narrower. The capital "i" has serifs (bars across its top and bottom) and the lowercase "L" has a foot, so capital "i", lowercase "L" and the digit one all look different.
- **The zero** is Roboto Mono's, with a stripe through it, so it can't be mistaken for a capital O. It keeps the width of Roboto's zero, so columns of numbers still line up.
- **Accented letters** are built from the letters above, so they change with them.
- **A few letters Roboto doesn't have** are put together from ones it does, so more languages can be written in full. They are listed under [Rare letters](#rare-letters) below.
- **Everything else** (the other digits, punctuation, symbols) is unchanged Roboto.

Spacing follows the source fonts, loosened slightly throughout, with hand-set spacing for I, i, j, l, t, r and f. The gap between words is widened to match. Kerning (the nudge between particular pairs of letters) is Roboto's, retuned for a handful of pairs that follow r, t and f, and tightened where the foot of I, i or l would otherwise leave a wide gap before letters like t, f and v. The joined-up fi, ff and ffi shapes are switched off.

## Rare letters

Legible Sans has these letters, which Roboto doesn't. Few free fonts include them, so if you came here looking for a font that can show one of them, this one can. Each was put together from shapes already in the font. I don't read these languages, so [tell me](https://github.com/its-coughfee/legible-sans/issues) if one looks wrong.

| Letter | Unicode name | Code | Used for |
|---|---|---|---|
| Ԥ ԥ | Cyrillic pe with descender | U+0524, U+0525 | Abkhazian |
| Ԯ ԯ | Cyrillic el with descender | U+052E, U+052F | Khanty, Itelmen |
| Ԩ ԩ | Cyrillic en with left hook | U+0528, U+0529 | Orok |
| Ԝ ԝ | Cyrillic we | U+051C, U+051D | Northern Yukaghir |
| Ᲊ ᲊ | Cyrillic tje | U+1C89, U+1C8A | Khanty |
| ˮ | Modifier letter double apostrophe | U+02EE | Enets |
| Ꙁ ꙁ | Cyrillic zemlya | U+A640, U+A641 | Church Slavic |
| Ꙃ ꙃ | Cyrillic dzelo | U+A642, U+A643 | Church Slavic |
| Ꙋ ꙋ | Cyrillic monograph uk | U+A64A, U+A64B | Church Slavic |
| Ꙍ ꙍ | Cyrillic broad omega | U+A64C, U+A64D | Church Slavic |
| Ꙗ ꙗ | Cyrillic iotified a | U+A656, U+A657 | Church Slavic |
| Ɔ ɔ | Latin open o | U+0186, U+0254 | Akan, Ewe, Lingala, Bambara and other African languages |
| Ɨ ɨ | Latin i with stroke | U+0197, U+0268 | |
| Ʒ ʒ | Latin ezh | U+01B7, U+0292 | Skolt Sami |
| Ɂ ɂ ʔ | Latin glottal stop | U+0241, U+0242, U+0294 | Several Canadian First Nations languages |
| ὅ | Greek omicron with dasia and oxia | U+1F45 | Ancient Greek |

The font also adds thirteen accents that can be typed on their own after a letter, including the Vietnamese horn (U+031B).

## Using it

Download and install the weights you want: [Thin](LegibleSans-Thin.ttf), [ExtraLight](LegibleSans-ExtraLight.ttf), [Light](LegibleSans-Light.ttf), [Regular](LegibleSans-Regular.ttf), [Medium](LegibleSans-Medium.ttf), [SemiBold](LegibleSans-SemiBold.ttf) and [Bold](LegibleSans-Bold.ttf). Open [test.html](test.html) in a browser to try the font without installing it.

On NixOS or Home Manager, add this repository as a flake input:

```nix
inputs.legible-sans = {
  url = "github:its-coughfee/legible-sans";
  inputs.nixpkgs.follows = "nixpkgs";
};
```

Then add `legible-sans.packages.${pkgs.stdenv.hostPlatform.system}.default` to `fonts.packages` (NixOS) or `home.packages` (Home Manager). There is also an overlay, `legible-sans.overlays.default`, which adds `pkgs.legible-sans`.

This is an early version. Accented letters (é, í, ñ, č and so on) follow the new shapes, with each accent moved to suit the letter under it. So do letters with a stroke through them (ł, ŧ, đ, ħ, ø), a hook under them (ą, ę, ų) or a horn (ơ, ư). Accents can also be typed on their own and will land on whichever letter comes before them. A few rarer letters, such as æ, œ, ß and þ, are still Roboto's original shapes.

## Requests

Requests are welcome: a letter that reads badly, a pair of letters spaced too tight or too loose, a language whose letters are missing, or anything else that would make the font more useful to you. [Open an issue](https://github.com/its-coughfee/legible-sans/issues) and tell me what you'd like. A screenshot or the exact text helps.

## Building it yourself

The letter shapes live in `Legible Sans.svg`, drawn in Inkscape. `build.py` reads that drawing and the Roboto fonts in `sources/`, then writes the fonts, the test page and the sample image above. The image is drawn by Chrome or Edge, and is skipped with a warning if neither is installed.

The drawing is Medium weight. For the other weights, untouched letters are taken from the source fonts at that weight, and the reshaped letters are rebuilt by repeating the drawing's edits by script.

```
py -m pip install fonttools
py build.py
```

The spacing and kerning numbers are near the top of `build.py`.

## Licence and credits

Legible Sans is licensed under the [SIL Open Font License, Version 1.1](OFL.txt). You can use, change and share it freely, but you can't sell the font on its own, and anything made from it must carry the same licence.

It is a modified version of [Roboto](https://github.com/googlefonts/roboto-classic) by Christian Robertson and [Roboto Mono](https://github.com/googlefonts/robotomono), both published by Google under the same licence. Roboto and Roboto Mono are trademarks of Google. Legible Sans is not affiliated with or endorsed by Google.
