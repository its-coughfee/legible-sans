# Queue

Upcoming work for Legible Sans. The top item is next.

The six numbered items are the checks the Google Fonts checker (Fontspector) still fails. Items 1 to 5 fail the same way on Roboto itself.

1. Join the stand-alone accent marks into the main font. The work is finished and saved as commit 7d8b7c5 on the side branch `standalone-accents`, built apart so it wouldn't disturb the kerning work going on in this folder. It clears the "missing accents" check. Join it once the kerning changes are committed, then rebuild and check both together. The branch changes `build.py`, `README.md`, the three fonts and `test.html`.
2. Clear what is left of the "languages that can't be fully written" check. With item 1 in, what remains is: the Vietnamese horn as a stand-alone accent (U+031B), and rare Cyrillic letters for Orok (Ԩ ԩ), Abkhazian (Ԥ ԥ), Itelmen and Khanty (Ԯ ԯ, Ᲊ ᲊ), Northern Yukaghir (Ԝ ԝ), Enets (ˮ) and Church Slavic (ten letters).
3. Two Cyrillic marks (U+0488 and U+0489) take up no width, which the checker flags. Find out whether that is correct for marks that wrap around another letter, and fix or leave.
4. A Greek capital (U+1F4D) has no matching lowercase letter. Add the lowercase or find out why Roboto leaves it out.
5. About 130 letters have no small-capital version, so Roboto's small-capitals feature is incomplete. Decide between filling the gaps and removing the feature.
6. Raise the version number from 0.200 to 1.000 or higher, which Google requires. Do this last, when the font is ready to be called a first release.

## Ideas, not yet queued

- Ask the reviewers on the Google Fonts submission (google/fonts issue 11638) whether items 2 to 5 are required for a font built on Roboto, since Roboto fails them too.
- The rarer letters æ, œ, ß and þ are still Roboto's original shapes.
- Letters after f that Roboto doesn't kern (a, s, u and others) sit looser than they do in Roboto, and now looser than the kerned pairs like "fe" and "fo". The hand-set gap on the right of f (30 in `SPACING`) may want reducing, which would then mean easing the f pairs in `KERNING` to match.
- The saved git sign-in on this computer is the wrong account, so every push needs a one-off workaround.
