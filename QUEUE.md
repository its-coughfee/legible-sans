# Queue

Upcoming work for Legible Sans. The top item is next.

Item 1 is the only check the Google Fonts checker (Fontspector) still fails, as of the run on 8 December 2026 (version 1.9.3). The "languages that can't be fully written" check passes: the letters for it are built by `add_extra_letters` in `build.py`. The small-capitals check passes because the feature was removed: Roboto's small capitals were its own shapes, not the new ones.

The checker lives outside the project at `C:\Users\Alex 2\tools\fontspector\fontspector-dev-x86_64-pc-windows-gnu\fontspector.exe`. To rerun it: `fontspector.exe -p googlefonts -l fail LegibleSans-Regular.ttf LegibleSans-Medium.ttf LegibleSans-Bold.ttf`.

The goal for language support (decided 8 December 2026): cover as many languages as the font possibly can, and deliberately go beyond what Roboto covers. So "Roboto fails this too" is not a reason to skip an item.

1. Raise the version number from 0.200 to 1.000 or higher, which Google requires. Do this last, when the font is ready to be called a first release.

## Ideas, not yet queued

- `RESEARCH.md` says fluent readers recognise words from their letters in parallel, not from the word's outline. That was written from memory, and the page says so. Check it against real sources and add a citation.

- A Reddit commenter (8 December 2026) who reads fluently found the sample hard to follow: eyes jumping, refocusing before every word. They saw the old sample image, before the word gap was widened, so it may be worth asking them to look again.

- Capital pairs with an open side facing a neighbour (FF, TT, ER, and anything after E, F, L or T) look a little gappy. Measured on 8 December 2026: all 676 capital pairs sit at Roboto's gap plus the extra 40, so nothing was broken by mixing the fonts; Roboto just barely kerns these. A rule that closes them by a share of the white they hold was built and looked better, then undone because it wasn't what was asked for. Worth doing if Alex wants it.
- Roboto's 251 small-capital shapes are still inside the font files, though nothing can reach them now the feature is gone. Deleting them would make each file a little smaller.
- Small capitals in the font's own design: shrink the new capitals and thicken their strokes to match, for every letter. A large job, and no language needs it.
- Ancient (polytonic) Greek. The font has just two of its roughly 230 accented letters: Ὅ, which Roboto has for no clear reason, and ὅ, added on 8 December 2026 as its partner. Adding the rest would let the font write Ancient Greek, which Roboto can't. It needs three accents the font doesn't have yet (the smooth breathing, the circumflex and the small iota underneath).
- Google's automatic reply on issue 11638 says the font can't go to human review until it is rebuilt from standard font sources (`.glyphs` or `.ufo`, built with Fontmake), not from the drawing and `build.py`. Decide whether to rebuild that way, or ask a human reviewer first whether the answer is final.
- The ten Church Slavic letters are assembled from other letters by measurement, not drawn by eye, and nobody who reads Church Slavic has looked at them. The roughest is the wave under Ꙁ ꙁ Ꙃ ꙃ, which sits close under the letter. Worth a pass in the drawing, or a look from someone who knows the script. The same goes for the letters added for Khanty, Abkhazian, Itelmen, Orok, Northern Yukaghir and Enets: no reader of those languages has seen them.
- The checker's language list is now clear: look for languages beyond it that the font still can't fully write, to go further than the checker asks.
- Two pairs of Latin letters that no current alphabet uses, asked for by a Reddit commenter on 8 December 2026: reversed ezh (Ƹ ƹ) and Ƣ ƣ. The letters living languages need from the same comment (Ɔ ɔ, Ɨ ɨ, Ʒ ʒ, Ɂ ɂ ʔ) were added that day.
- Archaic Greek letters, from the same commenter: digamma, heta, koppa, san, sampi and their relatives. None are in the font. No living language uses them; they belong with the Ancient Greek idea above.
- Cyrillic letters that Roboto draws as one shape (Ӈ, Ӄ, Ң's relatives and others) still have Roboto's proportions, while Н follows the new H, so they sit a little wider than the Н beside them. The new Ԩ ԩ are built from Ӈ ӈ and share this.
- The new tail and hook letters (Ԥ ԥ, Ԯ ԯ, Ԩ ԩ) have no kerning of their own after them.
- The rarer letters æ, œ, ß and þ are still Roboto's original shapes.
- Letters after f that Roboto doesn't kern (a, s, u and others) sit looser than they do in Roboto, and now looser than the kerned pairs like "fe" and "fo". The hand-set gap on the right of f (30 in `SPACING`) may want reducing, which would then mean easing the f pairs in `KERNING` to match.
- A stand-alone accent on a tall letter like b or k sits beside the tall stroke, not above it, because that is where Roboto puts its attachment point.
- Pairs with punctuation and numbers haven't been measured for over-wide gaps the way the lowercase pairs were.
- Every letter sits a little loose before j, because j's left gap is measured from its hook below the line, not from its stem. Reducing j's left gap in `SPACING` would fix all of them at once.
