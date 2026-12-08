# Queue

Upcoming work for Legible Sans. The top item is next.

Items 1 and 2 come from feedback on the Reddit post (8 December 2026). Items 3 to 5 are the checks the Google Fonts checker (Fontspector) still fails, as of the run on 8 December 2026 (version 1.9.3). Items 3 and 4 fail the same way on Roboto itself. The "languages that can't be fully written" check passes: the letters for it are built by `add_extra_letters` in `build.py`.

The checker lives outside the project at `C:\Users\Alex 2\tools\fontspector\fontspector-dev-x86_64-pc-windows-gnu\fontspector.exe`. To rerun it: `fontspector.exe -p googlefonts -l fail LegibleSans-Regular.ttf LegibleSans-Medium.ttf LegibleSans-Bold.ttf`.

The goal for language support (decided 8 December 2026): cover as many languages as the font possibly can, and deliberately go beyond what Roboto covers. So "Roboto fails this too" is not a reason to skip an item.

1. Tune the kerning between capitals. A Reddit commenter named AT, FF and TT as wanting to be tighter and UR as loose, and Alex also sees ER. Capitals are a mix of three source fonts with Roboto's kerning and the extra 40 on top, and no capital pair has been measured yet. Measure all capital pairs, not only these five. Alex also wants a few overly tight spots between letters relaxed as a finishing touch: ask her which ones she sees.
2. Reword the tagline in the sample image and the opening of the readme so the font doesn't read as a replacement for monospaced fonts. Commenters took it that way. What Alex means: she finds monospaced fonts easier to read and wants that feeling in a font that looks nicer. The paragraphs in the sample image and the readme's research section were rewritten on 8 December 2026 (crowding as the reason, look-alike letters as the bonus), so what is left is the tagline ("The clarity of a monospaced font, without the stiffness.") and the readme's first paragraph and "The idea" section.
3. A Greek capital (U+1F4D) has no matching lowercase letter. Add the lowercase or find out why Roboto leaves it out.
4. About 130 letters have no small-capital version, so Roboto's small-capitals feature is incomplete. Decide between filling the gaps and removing the feature.
5. Raise the version number from 0.200 to 1.000 or higher, which Google requires. Do this last, when the font is ready to be called a first release.

## Ideas, not yet queued

- Say in the readme who the font may not suit (`RESEARCH.md` now does, in its "sweet spot" section). A Reddit commenter (8 December 2026) who reads fluently found the sample hard to follow: eyes jumping, refocusing before every word. This matches Korinth 2020, already in `RESEARCH.md`: wider letter spacing helps slower, letter-by-letter readers and disrupts fast readers who take in letters in chunks. The commenter saw the old sample image, before the word gap was widened, so it may be worth asking them to look again.

- Ask the reviewers on the Google Fonts submission (google/fonts issue 11638) whether items 3 and 4 are required for a font built on Roboto, since Roboto fails them too.
- Google's automatic reply on issue 11638 says the font can't go to human review until it is rebuilt from standard font sources (`.glyphs` or `.ufo`, built with Fontmake), not from the drawing and `build.py`. Decide whether to rebuild that way, or ask a human reviewer first whether the answer is final.
- The ten Church Slavic letters are assembled from other letters by measurement, not drawn by eye, and nobody who reads Church Slavic has looked at them. The roughest is the wave under Ꙁ ꙁ Ꙃ ꙃ, which sits close under the letter. Worth a pass in the drawing, or a look from someone who knows the script. The same goes for the letters added for Khanty, Abkhazian, Itelmen, Orok, Northern Yukaghir and Enets: no reader of those languages has seen them.
- The checker's language list is now clear: look for languages beyond it that the font still can't fully write, to go further than the checker asks.
- Cyrillic letters that Roboto draws as one shape (Ӈ, Ӄ, Ң's relatives and others) still have Roboto's proportions, while Н follows the new H, so they sit a little wider than the Н beside them. The new Ԩ ԩ are built from Ӈ ӈ and share this.
- The new tail and hook letters (Ԥ ԥ, Ԯ ԯ, Ԩ ԩ) have no kerning of their own after them.
- The rarer letters æ, œ, ß and þ are still Roboto's original shapes.
- Letters after f that Roboto doesn't kern (a, s, u and others) sit looser than they do in Roboto, and now looser than the kerned pairs like "fe" and "fo". The hand-set gap on the right of f (30 in `SPACING`) may want reducing, which would then mean easing the f pairs in `KERNING` to match.
- A stand-alone accent on a tall letter like b or k sits beside the tall stroke, not above it, because that is where Roboto puts its attachment point.
- Pairs with punctuation and numbers haven't been measured for over-wide gaps the way the lowercase pairs were.
- Every letter sits a little loose before j, because j's left gap is measured from its hook below the line, not from its stem. Reducing j's left gap in `SPACING` would fix all of them at once.
- The saved git sign-in on this computer is the wrong account, so every push needs a one-off workaround.
