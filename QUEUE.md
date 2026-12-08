# Queue

Upcoming work for Legible Sans. The top item is next.

The five numbered items are the checks the Google Fonts checker (Fontspector) still fails. Items 1 to 4 fail the same way on Roboto itself.

1. Clear what is left of the "languages that can't be fully written" check. What remains is: the Vietnamese horn as a stand-alone accent (U+031B), and rare Cyrillic letters for Orok (Ԩ ԩ), Abkhazian (Ԥ ԥ), Itelmen and Khanty (Ԯ ԯ, Ᲊ ᲊ), Northern Yukaghir (Ԝ ԝ), Enets (ˮ) and Church Slavic (ten letters).
2. Two Cyrillic marks (U+0488 and U+0489) take up no width, which the checker flags. Zero width turned out to be correct, since they wrap around the letter before them; the fault was that Roboto never labelled them as accents. `build.py` now labels them and the fonts are rebuilt. Left to do: commit, and run Fontspector to confirm the complaint is gone (it isn't installed on this computer).
3. A Greek capital (U+1F4D) has no matching lowercase letter. Add the lowercase or find out why Roboto leaves it out.
4. About 130 letters have no small-capital version, so Roboto's small-capitals feature is incomplete. Decide between filling the gaps and removing the feature.
5. Raise the version number from 0.200 to 1.000 or higher, which Google requires. Do this last, when the font is ready to be called a first release.

## Ideas, not yet queued

- Ask the reviewers on the Google Fonts submission (google/fonts issue 11638) whether items 1 to 4 are required for a font built on Roboto, since Roboto fails them too.
- The rarer letters æ, œ, ß and þ are still Roboto's original shapes.
- Letters after f that Roboto doesn't kern (a, s, u and others) sit looser than they do in Roboto, and now looser than the kerned pairs like "fe" and "fo". The hand-set gap on the right of f (30 in `SPACING`) may want reducing, which would then mean easing the f pairs in `KERNING` to match.
- A stand-alone accent on a tall letter like b or k sits beside the tall stroke, not above it, because that is where Roboto puts its attachment point.
- Pairs with punctuation, numbers and capitals haven't been measured for over-wide gaps the way the lowercase pairs were.
- Every letter sits a little loose before j, because j's left gap is measured from its hook below the line, not from its stem. Reducing j's left gap in `SPACING` would fix all of them at once.
- The saved git sign-in on this computer is the wrong account, so every push needs a one-off workaround.
