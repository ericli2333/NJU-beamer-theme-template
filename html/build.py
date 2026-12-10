"""Bundle an authored slide fragment as a standalone HTML presentation."""

from __future__ import annotations

import argparse
from base64 import b64encode
from html import escape
from html.parser import HTMLParser
from itertools import accumulate
from mimetypes import guess_type
from pathlib import Path
import re
from string import Template
from subprocess import run


ROOT = Path(__file__).resolve().parent
TEX = re.compile(r"\\\(.+?\\\)|\\\[.+?\\\]", re.DOTALL)
MATHML = re.compile(r"<math\b[^>]*>.*?</math>", re.DOTALL)


class SlideSections(HTMLParser):
    def __init__(self, slides: str):
        super().__init__()
        self.offsets = [0, *accumulate(map(len, slides.splitlines(keepends=True)))]
        self.depth = 0
        self.chapter: str | None = None
        self.ends: list[tuple[int, str]] = []
        self.feed(slides)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag != "section":
            return
        if self.depth == 0:
            fields = dict(attrs)
            if fields.get("id") and "slide" in (fields.get("class") or "").split():
                self.chapter = fields.get("data-chapter") or ""
        self.depth += 1

    def handle_endtag(self, tag):
        if tag != "section" or self.depth == 0:
            return
        self.depth -= 1
        if self.depth == 0 and self.chapter is not None:
            line, column = self.getpos()
            self.ends.append((self.offsets[line - 1] + column, self.chapter))
            self.chapter = None


def add_slide_footers(slides: str, crest: str) -> str:
    sections = SlideSections(slides).ends
    total = len(sections)
    digits = max(2, len(str(total)))
    pieces = []
    last = 0
    for page, (end, chapter) in enumerate(sections, 1):
        label = f"{page:0{digits}d} / {total:0{digits}d}"
        pieces.extend((
            slides[last:end], crest,
            f'<footer class="slide-progress" style="--progress:{100 * page / total:.4f}%">'
            f'<div class="progress-label"><span>{escape(chapter)}</span><span>{label}</span></div>'
            f'<div class="progress-track" role="progressbar" aria-label="Slide progress" '
            f'aria-valuemin="0" aria-valuemax="{total}" aria-valuenow="{page}"></div></footer>\n',
        ))
        last = end
    return "".join(pieces) + slides[last:]


def typeset_math(slides: str) -> str:
    formulas = list(dict.fromkeys(match.group() for match in TEX.finditer(slides)))
    if not formulas:
        return slides
    try:
        converted = run(
            ["pandoc", "--mathml", "-f", "markdown-tex_math_dollars+tex_math_single_backslash", "-t", "html5"],
            input="\n\n".join(formulas),
            encoding="utf-8",
            capture_output=True,
            check=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("Install Pandoc to build slides that contain TeX math.") from exc
    rendered = MATHML.findall(converted.stdout)
    if len(rendered) != len(formulas):
        raise ValueError(f"Pandoc rendered {len(rendered)} of {len(formulas)} formulas.\n{converted.stderr.strip()}")
    math_by_source = dict(zip(formulas, rendered))
    return TEX.sub(lambda match: math_by_source[match.group()], slides)


def render(
    title: str,
    slides: str,
    extra_css: str = "",
    *,
    logo: Path | None = None,
    logo_alt: str = "",
) -> str:
    crest = ""
    if logo:
        media_type = guess_type(logo.name)[0]
        if not media_type or not media_type.startswith("image/"):
            raise ValueError("The logo must be an image.")
        data = b64encode(logo.read_bytes()).decode("ascii")
        extra_css += f'\n.deck {{ --crest: url("data:{media_type};base64,{data}"); }}\n'
        alt = f'role="img" aria-label="{escape(logo_alt, quote=True)}"' if logo_alt else 'aria-hidden="true"'
        crest = f'<span class="slide-crest" {alt}></span>\n'
    return Template((ROOT / "template.html").read_text(encoding="utf-8")).substitute(
        title=escape(title, quote=True),
        slides=add_slide_footers(typeset_math(slides), crest),
        styles=(ROOT / "slides.css").read_text(encoding="utf-8") + "\n" + extra_css,
        script=(ROOT / "slides.js").read_text(encoding="utf-8"),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--title", required=True)
    parser.add_argument("--css", type=Path)
    parser.add_argument("--logo", type=Path)
    parser.add_argument("--logo-alt", default="")
    parser.add_argument("slides", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    css = args.css.read_text(encoding="utf-8") if args.css else ""
    slides = args.slides.read_text(encoding="utf-8")
    output = render(args.title, slides, css, logo=args.logo, logo_alt=args.logo_alt)
    args.output.write_text(output, encoding="utf-8")


if __name__ == "__main__":
    main()
