"""The archive's writing format, the same as Desiring Machines' (desiringmachines.com, ~/web/build.py, whose
formatting functions are copied here unchanged), so a piece can move between the two as it is.

Each piece is a text file in content/archive/, named YYYY-MM-DD-slug.txt:

    Title of the Piece
    author: Name
    link: https://their.site
    <subtitle>optional, italic, under the title</subtitle>

    The text...

A file starting with a <music> line is a track on Bandcamp, shown as a player card: give "url:" (the
track's page), "album:", "bandcamp:" (the track's number, from its embed code) and "art:" (a file in
static/images/). A file starting with a <video> line is a video on YouTube or Vimeo: give "url:" (the
video's own page); it is shown in the site's own frame, with any text after the header set below it as a
poem. A file starting with a <pages> line is a zine or other work shown as pictures of its pages: give
"pages:", the name of its folder in static/images/zines/, which holds one image per page (01.jpg, 02.jpg, …, in
order); any text after the header is set below the pages, as a poem. Otherwise pieces are poems unless the file starts with a <prose> line, or a <poems> line: several poems as one piece,
each beginning with a <title>...</title> line and optionally a <date>YYYY-MM-DD</date> line (set under it). Poems keep their line breaks and indentation
(leading spaces indent; a long line wraps with its overflow indented under it); a blank line starts a stanza;
"| text" centres a line; <annotation>...</annotation> sets a note flush right;
<note>...</note> wraps a note flush left without a hanging indent. Prose: a blank line starts a
paragraph (set like a book: justified, first lines indented); \"\"\"...\"\"\" is a block quote and <poem>...</poem>
a passage of verse. Anywhere: *italic*, **bold**, [words](https://address) for a link, <sanskrit>SLP1</sanskrit> (Devanagari),
<epigraph>...</epigraph>. Footnotes: [^1] where the mark goes, and a paragraph "[^1]: the note" at the end.
Pictures in the text: <image right 50%>folder/01.jpg</image> (a file in static/images/pieces/), at the word where it
should begin, set to the right (or left) of the text, which wraps around it, at that share of the column's width (two
written together sit side by side); on
its own as a paragraph, <image center 66%>...</image> sets it alone, centred. On phones each takes the whole width.

A file whose name starts with "_" is an example: shown on Humanize 2.0 (a design page) to demonstrate the
format, and left out of everything else.
"""
import html
import re
import unicodedata
from datetime import date
from pathlib import Path


# SLP1 -> Devanagari. Consonants carry an inherent "a"; other vowels after a
# consonant become vowel signs, and a consonant with no vowel gets a virama.
SLP1_VOWELS = {
    "a": ("अ", ""), "A": ("आ", "ा"), "i": ("इ", "ि"), "I": ("ई", "ी"),
    "u": ("उ", "ु"), "U": ("ऊ", "ू"), "f": ("ऋ", "ृ"), "F": ("ॠ", "ॄ"),
    "x": ("ऌ", "ॢ"), "X": ("ॡ", "ॣ"), "e": ("ए", "े"), "E": ("ऐ", "ै"),
    "o": ("ओ", "ो"), "O": ("औ", "ौ"),
}
SLP1_CONSONANTS = dict(zip(
    "kKgGNcCjJYwWqQRtTdDnpPbBmyrlvSzshL",
    "कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ",
))
SLP1_OTHER = {
    "M": "ं", "H": "ः", "~": "ँ", "'": "ऽ", "||": "॥", "|": "।", "..": "॥", ".": "।",
    **{str(d): chr(0x0966 + d) for d in range(10)},
}
SANSKRIT_RE = re.compile(r"<sanskrit>(.*?)<[/\\]sanskrit>", re.DOTALL)


def slp1_to_devanagari(text):
    out, i = [], 0
    while i < len(text):
        c = text[i]
        if c in SLP1_CONSONANTS:
            out.append(SLP1_CONSONANTS[c])
            nxt = text[i + 1] if i + 1 < len(text) else ""
            if nxt in SLP1_VOWELS:
                out.append(SLP1_VOWELS[nxt][1])
                i += 1
            else:
                out.append("्")
        elif c in SLP1_VOWELS:
            out.append(SLP1_VOWELS[c][0])
        elif c == "." and text[i - 1:i].isdigit() and text[i + 1:i + 2].isdigit():
            out.append(".")  # keep the point in verse numbers like 2.47
        elif text[i:i + 2] in SLP1_OTHER:
            out.append(SLP1_OTHER[text[i:i + 2]])
            i += 1
        else:
            out.append(SLP1_OTHER.get(c, c))
        i += 1
    return "".join(out)


def read_text(path):
    """Read a UTF-8 file, composing accents (e.g. a + combining acute -> á) so
    fonts use their precomposed letters, which are better drawn, and turning
    <sanskrit>SLP1</sanskrit> into Devanagari."""
    text = unicodedata.normalize("NFC", path.read_text(encoding="utf-8"))
    text = SANSKRIT_RE.sub(lambda m: slp1_to_devanagari(m.group(1)), text)
    if "<sanskrit>" in text:
        print(f"  warning: {path.name} has a <sanskrit> tag that is never closed")
    return text


LINK_RE = re.compile(r"\[([^\]^][^\]]*)\]\((https?://[^)\s]+|mailto:[^)\s]+)\)")
NOTE_REF_RE = re.compile(r"\[\^(\w+)\](?!:)")
IMAGE_RE = re.compile(r"<image(?:\s+(left|right|center))?(?:\s+(\d{1,3})%)?\s*>\s*([\w./-]+?)\s*<[/\\]image>")
PIECE_IMAGES = Path(__file__).resolve().parent / "static" / "images" / "pieces"


def image_tag(m):
    """<image right 50%>folder/01.jpg</image>: a picture the text wraps around (see the top of this file)."""
    side, width, src = m.group(1) or "center", m.group(2), m.group(3)
    if ".." in src.split("/"):
        return ""
    path = PIECE_IMAGES / src
    size = image_size(path) if path.is_file() else None
    if not size:
        print(f"  warning: no picture at static/images/pieces/{src}")
    wh = f' width="{size[0]}" height="{size[1]}"' if size else ""
    style = f' style="--w:{min(int(width), 100)}%"' if width else ""
    return (f'<img class="inset {side}" src="/static/images/pieces/{html.escape(src, quote=True)}"{wh}{style} '
            f'alt="" loading="lazy">')


def inline(text):
    """Escape HTML, then turn **words** into bold, *words* into italics, [words](https://...) into a link
    (opening in a new tab, so the page stays where it was), and [^1] into a footnote mark."""
    links = []

    def keep(m):   # links are set aside first, so a * in an address can't be read as italics
        links.append((m.group(1), m.group(2)))
        return f"\x00{len(links) - 1}\x00"

    images = []

    def keep_image(m):
        images.append(image_tag(m))
        return f"\x01{len(images) - 1}\x01"

    text = IMAGE_RE.sub(keep_image, text)
    text = LINK_RE.sub(keep, text)
    text = re.sub(r"\*\*(\S(?:.*?\S)?)\*\*", r"<strong>\1</strong>", html.escape(text))
    text = re.sub(r"\*(\S(?:.*?\S)?)\*", r"<em>\1</em>", text)
    text = NOTE_REF_RE.sub(r'<sup class="fnref"><a href="#fn-\1" data-fn="\1">\1</a></sup>', text)

    def link(m):
        words, url = links[int(m.group(1))]
        words = re.sub(r"\*(\S(?:.*?\S)?)\*", r"<em>\1</em>", html.escape(words))
        return f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">{words}</a>'

    text = re.sub(r"\x00(\d+)\x00", link, text)
    text = re.sub(r"\x01(\d+)\x01", lambda m: images[int(m.group(1))], text)
    return PAIR_RE.sub(same_height, text)


PAIR_RE = re.compile(r'(<img class="inset (left|right)"[^>]*>)(<img class="inset \2"[^>]*>)')
SIZE_RE = re.compile(r' width="(\d+)" height="(\d+)"')
WIDTH_RE = re.compile(r'--w:(\d+)%')


def same_height(m):
    """Two pictures side by side (a pair) stand the same height: the room the two take together (the sum of their
    widths) is shared between them in proportion to their shapes, after their frames (.3rem each side) and the
    gap between them (.6rem), so neither is cropped."""
    imgs = [m.group(1), m.group(3)]
    sizes, widths = [SIZE_RE.search(i) for i in imgs], [WIDTH_RE.search(i) for i in imgs]
    if not all(sizes):
        return m.group(0)
    total = sum(int(w.group(1)) if w else 50 for w in widths)
    shapes = [int(sz.group(1)) / int(sz.group(2)) for sz in sizes]
    out = []
    for img, shape in zip(imgs, shapes):
        share = f"--w:calc(({total}% - 1.8rem) * {shape / sum(shapes):.4f} + .6rem)"
        out.append(WIDTH_RE.sub(share, img) if WIDTH_RE.search(img) else img.replace("<img ", f'<img style="{share}" ', 1))
    return "".join(out)


def blocks(text):
    """Split text into blocks separated by one or more blank lines."""
    return [b for b in re.split(r"\n\s*\n", text.strip("\n")) if b.strip()]


ANNOTATION_RE = re.compile(r"<(?:right-)?annotation>(.*?)<[/\\](?:right-)?annotation>")


def render_poem(body):
    stanzas = []
    for stanza in blocks(body):
        lines = []
        for line in stanza.rstrip().splitlines():
            note = re.fullmatch(r"<note>(.*?)</note>", line.strip())
            if note:
                lines.append(f'<span class="line note">{inline(note.group(1))}</span>')
                continue
            # <annotation>...</annotation>: set flush right, level with the line
            notes = "".join(f'<span class="annot">{inline(n.strip())}</span>'
                            for n in ANNOTATION_RE.findall(line))
            line = ANNOTATION_RE.sub("", line).rstrip()
            stripped = line.lstrip(" \t")
            if stripped.startswith("|"):  # "| text" = centered line
                lines.append(f'<span class="line center">{notes}{inline(stripped[1:].strip())}</span>')
                continue
            indent = len(line[: len(line) - len(stripped)].expandtabs(4))
            style = f' style="--indent:{indent * 0.5:g}em"' if indent else ""   # capped by the stylesheet
            text = inline(stripped) or "&nbsp;"
            lines.append(f'<span class="line"{style}>{notes}{text}</span>')
        stanzas.append('<p class="stanza">\n' + "\n".join(lines) + "\n</p>")
    return '<div class="poem">\n' + "\n".join(stanzas) + "\n</div>"


def render_paragraphs(text, continues=False):
    """continues=True: the first block carries on a paragraph interrupted by a quote."""
    paragraphs = []
    for i, b in enumerate(blocks(text)):
        b = " ".join(b.split())
        note = re.match(r"\[\^(\w+)\]:\s*(.*)", b)
        if note:  # "[^1]: text" = the footnote itself, set small at the end, leading back to its mark
            paragraphs.append(f'<p class="footnote" id="fn-{note.group(1)}" data-fn-note="{note.group(1)}">'
                              f'<span class="fn-num">{note.group(1)}</span> {inline(note.group(2))} '
                              f'<a class="fn-back" href="#fnref-{note.group(1)}" data-fn-back="{note.group(1)}">&#8617;&#xFE0E;</a></p>')
        elif IMAGE_RE.fullmatch(b):  # a picture on its own, between paragraphs
            paragraphs.append(f'<p class="pic">{inline(b)}</p>')
        elif b.startswith("|"):  # "| text" = centered paragraph
            paragraphs.append(f'<p class="center">{inline(b[1:].strip())}</p>')
        elif i == 0 and continues:
            paragraphs.append(f'<p class="cont">{inline(b)}</p>')
        else:
            paragraphs.append(f"<p>{inline(b)}</p>")
    return "\n".join(paragraphs)


BLOCK_RE = re.compile(r'"""(.*?)"""|<poem>(.*?)<[/\\]poem>', re.DOTALL)


def render_prose(text):
    """Paragraphs, with \"\"\"...\"\"\" as a block quote and <poem>...</poem> as an
    inset passage of verse (same rules as a poem file)."""
    html_parts, pos = [], 0

    def add_paragraphs(chunk, after_block):
        if chunk.strip():
            # Text straight after a quote or poem (no blank line) continues the paragraph
            continues = after_block and not re.match(r"[ \t]*\n[ \t]*\n", chunk)
            html_parts.append(render_paragraphs(chunk, continues))

    for m in BLOCK_RE.finditer(text):
        add_paragraphs(text[pos:m.start()], after_block=pos > 0)
        if m.group(1) is not None:
            html_parts.append(f"<blockquote>\n{render_paragraphs(m.group(1))}\n</blockquote>")
        else:
            html_parts.append(f'<blockquote class="verse">\n{render_poem(m.group(2))}\n</blockquote>')
        pos = m.end()
    rest = text[pos:]
    for marker in ('"""', "<poem>"):
        if marker in rest:
            print(f"  warning: unmatched {marker} (left open)")
    add_paragraphs(rest, after_block=pos > 0)
    return "\n".join(html_parts)


PART_TITLE_RE = re.compile(r"^[ \t]*<title>(.*?)<[/\\]title>[ \t]*\n?", re.M)
PART_DATE_RE = re.compile(r"[ \t]*<date>(.*?)<[/\\]date>[ \t]*\n?")


def render_sequence(body):
    """Several poems set as one piece (a file starting with a <poems> line). Each poem begins with a
    <title>...</title> line, then optionally a <date>YYYY-MM-DD</date> line, then its text, laid out like a
    poem file; its date is set under it. Text before the first <title> is set as a poem, as a preface."""
    parts = PART_TITLE_RE.split(body)
    out = [render_poem(parts[0])] if parts[0].strip() else []
    for title, text in zip(parts[1::2], parts[2::2]):
        when = ""
        m = PART_DATE_RE.match(text)
        if m:
            when = fmt_date(date.fromisoformat(m.group(1).strip()))
            text = text[m.end():]
        dated = f'\n<p class="part-date">{when}</p>' if when else ""
        out.append(f'<section class="part">\n<h2 class="part-title">{inline(title.strip())}</h2>\n'
                   f'{render_poem(text)}{dated}\n</section>')
    return "\n".join(out)


HEADER_KEYS = ("date", "author", "link", "url", "album", "bandcamp", "art", "pages", "formerly", "archived")
TAG_RE = {k: re.compile(rf"<{k}>(.*?)<[/\\\\]{k}>[ \t]*\n?", re.S) for k in ("subtitle", "epigraph")}
DATE_PREFIX_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-")


def render_music(meta, body):
    """A track on Bandcamp, as a card like Bandcamp Daily's: the cover, Bandcamp's own player (in black and
    white), and Buy / wishlist / Go to album. Any text after the header is set below it, as a poem."""
    track, url, album = meta.get("bandcamp", ""), meta.get("url", ""), meta.get("album", "") or meta.get("url", "")
    art = f'<img class="bc-art" src="/static/images/{html.escape(meta["art"])}" alt="">' if meta.get("art") else ""
    # data-src: on Hurricane 2.0 it plays only while its work is open (leaving the work unloads it, as for videos)
    src = (f"https://bandcamp.com/EmbeddedPlayer/track={html.escape(track)}/size=large/bgcol=000000/linkcol=ffffff/"
           f"artwork=none/transparent=true/")
    player = (f'<iframe title="Bandcamp player" loading="lazy" src="{src}" data-src="{src}"></iframe>') if track else ""
    side = (f'<a href="{html.escape(url)}">Buy</a><a href="{html.escape(url)}" aria-label="Wishlist, on Bandcamp">&#9825;</a>'
            f'<a href="{html.escape(album)}">Go to album</a>')
    card = f'<figure class="bc-card">{art}<div class="bc-player">{player}</div><nav class="bc-side">{side}</nav></figure>'
    return card + ("\n" + render_poem(body) if body.strip() else "")


VIDEO_RE = (
    (re.compile(r"^https://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:.*&)?v=|shorts/|embed/|live/)|youtu\.be/)([\w-]{11})"),
     "https://www.youtube-nocookie.com/embed/{}"),
    (re.compile(r"^https://(?:www\.)?vimeo\.com/(?:video/)?(\d+)"), "https://player.vimeo.com/video/{}"),
)


def video_embed(url):
    """The player address for a YouTube or Vimeo page, or "" for anything else."""
    for rx, embed in VIDEO_RE:
        m = rx.match(url.strip())
        if m:
            return embed.format(m.group(1))
    return ""


def render_video(meta, body):
    """A video on YouTube or Vimeo, in a 16:9 frame. On Hurricane 2.0 it plays only while its work is open
    (data-src: leaving the work unloads it). Any text after the header is set below it, as a poem."""
    url = meta.get("url", "")
    src = video_embed(url)
    frame = (f'<figure class="video-card"><iframe title="Video" loading="lazy" src="{html.escape(src)}" '
             f'data-src="{html.escape(src)}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen>'
             f'</iframe></figure>') if src else f'<p><a href="{html.escape(url)}">Watch the video</a></p>'
    return frame + ("\n" + render_poem(body) if body.strip() else "")


ZINES = Path(__file__).resolve().parent / "static" / "images" / "zines"
PAGE_TYPES = (".jpg", ".jpeg", ".png", ".webp")


def image_size(path):
    """(width, height) of a JPEG or PNG, read from its header, or None: so the page holds its place before the
    picture arrives."""
    data = path.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    i = 2
    while data[:2] == b"\xff\xd8" and i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker, length = data[i + 1], int.from_bytes(data[i + 2:i + 4], "big")
        if marker in (0xC0, 0xC1, 0xC2):
            return int.from_bytes(data[i + 7:i + 9], "big"), int.from_bytes(data[i + 5:i + 7], "big")
        i += 2 + length
    return None


def render_pages(meta, body):
    """A zine (or any work made of pages), as pictures of its pages one under another, each the width of the
    text. The pages are the images in static/images/zines/<pages:>/, in the order of their names. Any text
    after the header is set below them, as a poem."""
    folder = meta.get("pages", "").strip().strip("/")
    files = sorted(f for f in (ZINES / folder).iterdir() if f.suffix.lower() in PAGE_TYPES) if folder and (ZINES / folder).is_dir() else []
    if not files:
        print(f"  warning: no page images in static/images/zines/{folder}/")
    imgs = []
    for n, f in enumerate(files, 1):
        size = image_size(f)
        wh = f' width="{size[0]}" height="{size[1]}"' if size else ""
        lazy = "" if n == 1 else ' loading="lazy"'
        imgs.append(f'<img class="zine-page" src="/static/images/zines/{html.escape(folder)}/{html.escape(f.name)}"{wh} '
                    f'alt="Page {n} of {len(files)}"{lazy}>')
    return f'<figure class="zine-pages">{"".join(imgs)}</figure>' + ("\n" + render_poem(body) if body.strip() else "")


def fmt_date(d):
    return f"{d.day} {d.strftime('%B %Y')}"


def parse_piece(path):
    """A piece file: optional <poem> or <prose> line, title line, optional "date:", "author:" and "link:"
    lines ("date: none" shows no date), blank line, text."""
    text = read_text(path).strip()
    kind = "poem"
    m = re.match(r"<(poems|poem|prose|music|video|pages)>[ \t]*\n", text)
    if m:
        kind = {"poem": "poem", "prose": "essay", "poems": "sequence", "music": "music", "video": "video", "pages": "pages"}[m.group(1)]
        text = re.sub(r"\n[ \t]*<[/\\](poems|poem|prose|music|video|pages)>$", "", text[m.end():])
    tags = {}
    for k, rx in TAG_RE.items():
        m2 = rx.search(text)
        if m2:
            tags[k] = m2.group(1).strip()
            text = rx.sub("", text, count=1)
    header, _, body = re.split(r"(\n[ \t]*\n)", text + "\n\n", 1)
    title, *meta_lines = header.splitlines()
    meta = {}
    for line in meta_lines:
        key, sep, value = line.partition(":")
        key = key.strip().lower()
        if sep and key in HEADER_KEYS:
            meta[key] = value.strip()
        else:
            print(f"  warning: {path.name}: ignoring header line {line!r}")
    name = path.stem.lstrip("_")
    m = DATE_PREFIX_RE.match(name)
    undated = meta.get("date", "").lower() == "none"   # "date: none": no date shown (the file name's still orders it)
    when = (None if undated else meta.get("date")) or (m and m.group(1))
    d = date.fromisoformat(when) if when else None
    rendered_title = inline(title.strip())
    plain_title = html.unescape(re.sub(r"</?(?:em|strong)>", "", rendered_title))
    return {
        "slug": DATE_PREFIX_RE.sub("", name),
        "title": plain_title,
        "title_html": rendered_title,
        "author": meta.get("author", ""),
        "author_url": meta.get("link", ""),
        "when": d,
        "date": fmt_date(d) if d and not undated else "",
        "kind": kind,
        "html": render_music(meta, body) if kind == "music" else render_video(meta, body) if kind == "video" else
                render_pages(meta, body) if kind == "pages" else
                {"poem": render_poem, "essay": render_prose, "sequence": render_sequence}[kind](body),
        "formerly": meta.get("formerly", "").replace(",", " ").split(),   # its old addresses, which forward to it
        "example": path.name.startswith("_"),
        "archived": meta.get("archived", "").lower() in ("yes", "true"),   # "archived: yes": kept, by its link, but off the Work list
        "subtitle": tags.get("subtitle", ""),
        "epigraph": tags.get("epigraph", ""),
    }


def load_archive(folder):
    """Every piece in the folder, newest first."""
    pieces = [parse_piece(p) for p in sorted(Path(folder).glob("*.txt"))]
    return sorted(pieces, key=lambda p: (p["when"] or date.min), reverse=True)


def load_featured(folder, pieces):
    """Featured pieces (content/featured/*.txt): several works shown together as one article, under a title of
    their own. Each file: the title, a blank line, then the works in order, one slug per line. Newest first."""
    by_slug = {p["slug"]: p for p in pieces}
    featured = []
    for path in sorted(Path(folder).glob("[0-9]*.txt")):
        title, _, rest = path.read_text(encoding="utf-8").strip().partition("\n")
        works = []
        for slug in (l.strip() for l in rest.splitlines()):
            if not slug:
                continue
            if slug in by_slug:
                works.append(by_slug[slug])
            else:
                print(f"  warning: {path.name}: no work called {slug!r} in the archive")
        m = DATE_PREFIX_RE.match(path.stem)
        featured.append({
            "slug": DATE_PREFIX_RE.sub("", path.stem),
            "title": title.strip(),
            "when": date.fromisoformat(m.group(1)) if m else date.min,
            "works": works,
        })
    return sorted(featured, key=lambda f: f["when"], reverse=True)
