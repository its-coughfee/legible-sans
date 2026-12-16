# Legible Sans

A font in seven upright weights, Thin to Bold, built by `build.py` from the drawing `Legible Sans.svg` and the Roboto fonts in `sources/`. `README.md` explains the design.

The queue (`QUEUE.md`) and spec (`SPEC.md`) are kept by the Lelebet plugin, which gives its rules at the start of each session.

## The Google Fonts checker

The Google Fonts checker (Fontspector) fails nothing, as of the run on 17 December 2026 on all seven weights (checker version 1.9.3): the last failure went when the font's version number was raised to 1.000. The "languages that can't be fully written" check passes: the letters for it are built by `add_extra_letters` in `build.py`. The small-capitals check passes because the feature was removed: Roboto's small capitals were its own shapes, not the new ones.

The checker lives outside the project at `C:\Users\Alex 2\tools\fontspector\fontspector-dev-x86_64-pc-windows-gnu\fontspector.exe`. To rerun it: `fontspector.exe -p googlefonts -l fail` followed by the seven `LegibleSans-*.ttf` files.
