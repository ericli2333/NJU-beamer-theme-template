# NJU HTML slides

Open [demo.html](demo.html) in a modern browser. The presentation uses a fixed
16:9 canvas, the NJU palette and crest, and a progress footer. The standalone
file includes its styles, navigation, logo, and math for offline viewing.

## Build

From the repository root, with Python 3.8 or newer and Pandoc for the example
formulas:

~~~sh
python3 html/build.py --title "NJU HTML Presentation" \
  --logo logo/NJU-logo-web.jpg --logo-alt "Nanjing University crest" \
  html/example.html html/demo.html
~~~

Write one top-level section per slide with class `slide` and a unique `id`.
The `data-chapter` attribute groups slides in the contents menu. Use the
`cover` and `divider` classes for title and section pages. Classes `compact`
and `roomy` adjust body text to the amount of content. Chapter links can
target another slide by its ID.

Use `--css` for deck-specific styles. The shared palette and layouts live in
`slides.css`. Author inline TeX with `\(...\)` and display math with `\[...\]`.
Pandoc converts the formulas to native MathML at build time.

## Present

Use the arrow keys or Page Up and Page Down to advance. Press `O` for contents
and `F` for full screen. A slide URL fragment opens that slide directly.
Browser printing expands all slides into a 16:9 document.
