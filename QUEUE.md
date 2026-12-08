# Queue

Upcoming work for Legible Sans. The top item is next.

The four numbered items are the checks the Google Fonts checker (Fontspector) still fails, as of the run on 8 December 2026 (version 1.9.3). Items 1 to 3 fail the same way on Roboto itself.

The checker lives outside the project at `C:\Users\Alex 2\tools\fontspector\fontspector-dev-x86_64-pc-windows-gnu\fontspector.exe`. To rerun it: `fontspector.exe -p googlefonts -l fail LegibleSans-Regular.ttf LegibleSans-Medium.ttf LegibleSans-Bold.ttf`.

The goal for language support (decided 8 December 2026): cover as many languages as the font possibly can, and deliberately go beyond what Roboto covers. So "Roboto fails this too" is not a reason to skip an item.

1. Clear what is left of the "languages that can't be fully written" check. Two languages remain. Khanty needs Ᲊ ᲊ (Tje, U+1C89 and U+1C8A): its exact shape has to be confirmed from the Unicode chart before it is built, because the pages that describe it couldn't be read. Church Slavic needs ten letters drawn from scratch: Ꙁ ꙁ, Ꙃ ꙃ, Ꙋ ꙋ, Ꙍ ꙍ, Ꙗ ꙗ. (The horn and the letters for Orok, Abkhazian, Itelmen, Northern Yukaghir and Enets are built by `add_extra_letters` in `build.py`.)
2. A Greek capital (U+1F4D) has no matching lowercase letter. Add the lowercase or find out why Roboto leaves it out.
3. About 130 letters have no small-capital version, so Roboto's small-capitals feature is incomplete. Decide between filling the gaps and removing the feature.
4. Raise the version number from 0.200 to 1.000 or higher, which Google requires. Do this last, when the font is ready to be called a first release.

## Ideas, not yet queued

- Ask the reviewers on the Google Fonts submission (google/fonts issue 11638) whether items 2 and 3 are required for a font built on Roboto, since Roboto fails them too. (Item 1 is being done regardless, because of the language goal above.)
- Once the checker's language list is clear, look for languages beyond it that the font still can't fully write, to go further than the checker asks.
- Cyrillic letters that Roboto draws as one shape (Ӈ, Ӄ, Ң's relatives and others) still have Roboto's proportions, while Н follows the new H, so they sit a little wider than the Н beside them. The new Ԩ ԩ are built from Ӈ ӈ and share this.
- The new tail and hook letters (Ԥ ԥ, Ԯ ԯ, Ԩ ԩ) have no kerning of their own after them.
- The rarer letters æ, œ, ß and þ are still Roboto's original shapes.
- Letters after f that Roboto doesn't kern (a, s, u and others) sit looser than they do in Roboto, and now looser than the kerned pairs like "fe" and "fo". The hand-set gap on the right of f (30 in `SPACING`) may want reducing, which would then mean easing the f pairs in `KERNING` to match.
- A stand-alone accent on a tall letter like b or k sits beside the tall stroke, not above it, because that is where Roboto puts its attachment point.
- Pairs with punctuation, numbers and capitals haven't been measured for over-wide gaps the way the lowercase pairs were.
- Every letter sits a little loose before j, because j's left gap is measured from its hook below the line, not from its stem. Reducing j's left gap in `SPACING` would fix all of them at once.
- The saved git sign-in on this computer is the wrong account, so every push needs a one-off workaround.
