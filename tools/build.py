#!/usr/bin/env python3
"""Build the course: content/ + widgets/ + assets/ -> site/.

Usage:  python3 tools/build.py

A placeholder is a line of its own in a markdown file, with an empty line before and after:

    {{ sim: newton-cannon }}               embeds widgets/newton-cannon.html
    {{ figure: horizon | The caption. }}   inlines content/figures/horizon.svg
    {{ lessons }}                          lists every lesson (for the home page)

The text of a figure for screen readers is its <title>. All figures of a lesson share one page, so
start every id in an SVG with the name of its file.

A lesson file that has front matter but no text is a planned lesson: it is listed, but it gets
no page. Every problem found is printed, and any problem makes the exit code 1. The site is
still written, so a half-finished draft can be previewed.
"""
import html
import re
import shutil
import sys
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from string import Template
from urllib.parse import unquote, urlsplit

import markdown

ROOT = Path(__file__).resolve().parent.parent
CONTENT, WIDGETS, ASSETS, SITE = (ROOT / d for d in ("content", "widgets", "assets", "site"))
PAGE = Template((ROOT / "tools" / "page.html").read_text(encoding="utf-8"))

PLACEHOLDER = re.compile(r"<p>\{\{\s*(\w+)\s*(?::\s*([\w-]+)\s*)?(?:\|\s*(.+?)\s*)?\}\}</p>", re.S)
MAX_QUESTIONS = 3

problems = []


def problem(where, text):
    problems.append(f"{where}: {text}")


# ------------------------------------------------------------------ content --

@dataclass
class Lesson:
    path: Path
    title: str
    lede: str
    short: str
    text: str

    @property
    def number(self):
        return int(self.path.name[:2])

    @property
    def url(self):
        return f"lessons/{self.path.stem}.html"

    @property
    def planned(self):
        return not self.text


def read_page(path, keys):
    """Split a markdown file into its front matter fields and its text."""
    name = path.relative_to(ROOT)
    match = re.match(r"---\n(.*?)\n---\n?(.*)", path.read_text(encoding="utf-8"), re.S)
    head, text = match.groups() if match else ("", "")
    if not match:
        problem(name, "has no front matter between two --- lines")
    fields = {}
    for line in head.splitlines():
        key, colon, value = line.partition(":")
        if colon:
            fields[key.strip()] = value.strip()
    for key in keys:
        if not fields.get(key):
            problem(name, f"front matter has no '{key}'")
    return {key: fields.get(key, "") for key in keys}, text.strip()


def read_lessons():
    lessons = []
    for path in sorted((CONTENT / "lessons").glob("*.md")):
        if not re.fullmatch(r"\d\d-[a-z0-9-]+\.md", path.name):
            problem(path.relative_to(ROOT), "name must look like 01-some-slug.md")
            continue
        fields, text = read_page(path, ("title", "lede", "short"))
        lessons.append(Lesson(path=path, text=text, **fields))
    return lessons


def check_anatomy(lesson):
    """Check the parts that every lesson must have (see "Lesson anatomy" in CLAUDE.md)."""
    name = lesson.path.relative_to(ROOT)
    lines = [line for line in lesson.text.splitlines() if line.strip()]
    for line, following in zip(lines, lines[1:] + [""]):
        if re.match(r"\{\{\s*sim\b", line) and not following.startswith("**What to look for"):
            problem(name, f"no '**What to look for**' paragraph right after {line}")
    sections = re.split(r"^## +", lesson.text, flags=re.M)[1:]
    if [s.splitlines()[0].strip() for s in sections[-2:]] != ["Glossary", "Check yourself"]:
        problem(name, "the last two sections must be '## Glossary' and '## Check yourself'")
    elif not 1 <= sections[-1].count("<details") <= MAX_QUESTIONS:
        problem(name, f"'Check yourself' needs 1 to {MAX_QUESTIONS} <details> answers")


# --------------------------------------------------------------------- HTML --

def lesson_label(lesson, root, text):
    """A link to a lesson, or plain text while the lesson is only planned."""
    text = html.escape(text)
    if lesson.planned:
        return f'{text} <span class="planned">(not written yet)</span>'
    return f'<a href="{root}{lesson.url}">{text}</a>'


def lesson_list(lessons, root):
    items = "\n".join(
        f'<li value="{x.number}">{lesson_label(x, root, x.title)}<br>{html.escape(x.lede)}</li>'
        for x in lessons)
    return f'<ol class="lessons">\n{items}\n</ol>'


def lesson_menu(lessons, root):
    items = "\n".join(f'<li value="{x.number}">{lesson_label(x, root, x.short)}</li>' for x in lessons)
    return f"<ol>\n{items}\n</ol>"


def next_lesson(lesson, root):
    return (f'<section class="next">\n<h2>Next lesson</h2>\n'
            f"<p>{lesson_label(lesson, root, f'{lesson.number}. {lesson.title}')}<br>"
            f"{html.escape(lesson.lede)}</p>\n</section>")


def embed_sim(name, root, where):
    path = WIDGETS / f"{name}.html"
    if not path.is_file():
        problem(where, f"there is no widgets/{name}.html")
        return ""
    match = re.search(r"<title>(.+?)</title>", path.read_text(encoding="utf-8"), re.S)
    title = match[1].strip() if match else name     # already HTML: it comes from an HTML file
    if not match:
        problem(path.relative_to(ROOT), "has no <title>")
    url = f"{root}widgets/{name}.html"
    return (f'<figure class="sim">\n<iframe src="{url}" title="{title}" loading="lazy"></iframe>\n'
            f'<figcaption><a href="{url}">Open this simulator on its own</a></figcaption>\n</figure>')


def embed_figure(name, caption, where):
    path = CONTENT / "figures" / f"{name}.svg"
    if not path.is_file():
        problem(where, f"there is no content/figures/{name}.svg")
        return ""
    source = path.read_text(encoding="utf-8")
    svg = source[source.find("<svg"):].strip()      # drop the XML header, if any
    if "<title>" not in svg:
        problem(path.relative_to(ROOT), "has no <title>, which screen readers read out")
    if not caption:
        problem(where, f"figure '{name}' has no caption")
    svg = svg.replace("<svg", '<svg role="img"', 1)
    return f'<figure class="figure">\n{svg}\n<figcaption>{caption or ""}</figcaption>\n</figure>'


def render(text, lessons, root, where):
    """Markdown with placeholders -> HTML."""
    def embed(match):
        kind, name, caption = match.groups()
        if kind == "sim" and name:
            return embed_sim(name, root, where)
        if kind == "figure" and name:
            return embed_figure(name, caption, where)
        if kind == "lessons":
            return lesson_list(lessons, root)
        return match[0]                             # reported just below

    body = markdown.markdown(text, extensions=["extra", "toc"], output_format="html")
    body = PLACEHOLDER.sub(embed, body)
    for left in re.findall(r"\{\{.*?\}\}", re.sub(r"<code.*?</code>", "", body, flags=re.S), re.S):
        problem(where, f"placeholder not understood (is it alone on its line?): {left}")
    return body


def write_page(url, lessons, *, title, lede, kicker="", body):
    root = "../" * url.count("/")
    path = SITE / url
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(PAGE.substitute(
        root=root, title=html.escape(title), lede=html.escape(lede), kicker=kicker,
        menu=lesson_menu(lessons, root), body=body), encoding="utf-8")


# ------------------------------------------------------------------- checks --

class PageScan(HTMLParser):
    """Collects the ids of a page, what it links to and what it loads."""

    def __init__(self, path):
        super().__init__()
        self.ids, self.links, self.loads = [], [], []
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if attrs.get("id"):
            self.ids.append(attrs["id"])
        if attrs.get("src"):
            self.loads.append(attrs["src"])
        if attrs.get("href"):
            (self.loads if tag == "link" else self.links).append(attrs["href"])


def check_site():
    """Every page must work offline, and every link inside the site must lead somewhere."""
    pages = {path: PageScan(path) for path in sorted(SITE.rglob("*.html"))}
    for path, page in pages.items():
        name = path.relative_to(ROOT)
        for twice in sorted({i for i in page.ids if page.ids.count(i) > 1}):
            problem(name, f"id '{twice}' is used more than once")
        for url in page.loads + page.links:
            parts = urlsplit(url)
            if parts.scheme or parts.netloc:
                if url in page.loads and parts.scheme != "data":
                    problem(name, f"loads {url} from the network; pages must work offline")
                continue
            target = (path.parent / unquote(parts.path)).resolve() if parts.path else path
            if not target.is_file():
                problem(name, f"broken link: {url}")
            elif parts.fragment and target in pages and parts.fragment not in pages[target].ids:
                problem(name, f"broken link: {url} (no such id on that page)")
        if path.parent.name == "widgets" and "../assets/motion.js" not in page.loads:
            problem(name, "does not load ../assets/motion.js")


# --------------------------------------------------------------------- main --

def main():
    lessons = read_lessons()

    shutil.rmtree(SITE, ignore_errors=True)
    shutil.copytree(ASSETS, SITE / "assets", ignore=shutil.ignore_patterns(".*"))
    (SITE / "widgets").mkdir()
    for widget in WIDGETS.glob("*.html"):
        shutil.copy(widget, SITE / "widgets")

    home, text = read_page(CONTENT / "index.md", ("title", "lede"))
    write_page("index.html", lessons, **home,
               body=render(text, lessons, "", "content/index.md"))

    written = 0
    for i, lesson in enumerate(lessons):
        if lesson.planned:
            continue
        check_anatomy(lesson)
        body = render(lesson.text, lessons, "../", lesson.path.relative_to(ROOT))
        if i + 1 < len(lessons):
            body += "\n" + next_lesson(lessons[i + 1], "../")
        write_page(lesson.url, lessons, title=lesson.title, lede=lesson.lede,
                   kicker=f'<p class="kicker">Lesson {lesson.number}</p>', body=body)
        written += 1

    check_site()
    for line in problems:
        print("problem:", line, file=sys.stderr)
    print(f"site/ built: {written} of {len(lessons)} lessons written, {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
