"""Check the archive against Non Plus's posting conventions (see SKILL.md next to this file).

Run from the repo root:  python3 .claude/skills/post-to-non-plus/check.py
Prints one line per problem and exits 1 if there are any. It only reads; it never changes a file.
"""

import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from writing import video_embed  # noqa: E402  (the site's own reading of a video address)
KINDS = {"<prose>", "<poems>", "<music>", "<video>", "<pages>"}
NAME = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9]+(-[a-z0-9]+)*\.txt$")
EMOJI = re.compile("[\U0001F000-\U0001FAFF☀-➿️]")


def plain(title):
    """A title reduced to its letters, for comparing it with a first line."""
    title = re.sub(r"[*_\"“”‘’'|]", "", unicodedata.normalize("NFKD", title))
    return re.sub(r"\W+", " ", title).strip().lower()


def main():
    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    people = config.get("people", {})
    directory = config.get("directory", [])
    problems = []

    for site in directory:
        if site not in people:
            problems.append(f"config.json: {site} is in the directory but has no name in people")
    for site in people:
        if site not in directory:
            problems.append(f"config.json: {site} is in people but not in the directory")
        if site.startswith("http"):
            problems.append(f"config.json: write {site} without https://")
    site_of = {name: site for site, name in people.items()}
    unlinked = config.get("unlinked", [])   # authors in the Directory without a website
    for name in unlinked:
        if name in site_of:
            problems.append(f"config.json: {name} is in both people and unlinked; keep one")

    slugs = {}
    for path in sorted((ROOT / "content" / "archive").glob("*.txt")):
        if path.name.startswith("_"):
            continue
        where = f"content/archive/{path.name}"
        if not NAME.match(path.name):
            problems.append(f"{where}: name it YYYY-MM-DD-slug.txt, the slug in lower case with hyphens")
        slug = path.name[11:-4]
        if slug in slugs:
            problems.append(f"{where}: same slug as {slugs[slug]}")
        slugs[slug] = path.name

        lines = path.read_text(encoding="utf-8").split("\n")
        kind = lines[0].strip() if lines and lines[0].strip() in KINDS else ""
        head = lines[1:] if kind else lines
        title = head[0].strip() if head else ""
        if not title:
            problems.append(f"{where}: the first line must be the title")
            continue
        if EMOJI.search(title):
            problems.append(f"{where}: no emoji in the title")
        try:
            blank = head.index("")
        except ValueError:
            problems.append(f"{where}: one blank line must separate the header from the text")
            continue
        fields = dict(re.match(r"^(\w+):\s*(.*)$", l).groups() for l in head[1:blank] if re.match(r"^\w+:", l))
        author, link = fields.get("author", ""), fields.get("link", "")
        if not author:
            problems.append(f"{where}: no author: line")
        elif author in unlinked:
            if link:
                problems.append(f"{where}: {author} has no website in the Directory (unlinked), so leave out link:")
        elif author not in site_of:
            close = difflib.get_close_matches(author, [*site_of, *unlinked], n=1, cutoff=0.6)
            hint = f" Did you mean '{close[0]}'?" if close else ""
            problems.append(f"{where}: author '{author}' is not in the Directory (people in config.json); "
                            f"match an existing name exactly or add the new author.{hint}")
        elif link != "https://" + site_of[author]:
            problems.append(f"{where}: link: should be https://{site_of[author]}, {author}'s Directory address")
        if not link and author not in unlinked:
            problems.append(f"{where}: no link: line")
        if kind == "<music>":
            for key in ("url", "album", "bandcamp", "art"):
                if key not in fields:
                    problems.append(f"{where}: a Bandcamp track needs a {key}: line")
            art = fields.get("art")
            if art and not (ROOT / "static" / "images" / art).exists():
                problems.append(f"{where}: the cover static/images/{art} is missing")
        elif kind == "<pages>":
            folder = ROOT / "static" / "images" / "zines" / fields.get("pages", "").strip().strip("/")
            if not fields.get("pages") or not any(folder.glob("*.jpg")):
                problems.append(f"{where}: a zine needs a pages: line naming its folder of page images in static/images/zines/")
        elif kind == "<video>":
            if not video_embed(fields.get("url", "")):
                problems.append(f"{where}: a video needs a url: line with its YouTube or Vimeo page")
        else:
            body = [l for l in head[blank + 1:] if l.strip()]
            if body and plain(body[0]) == plain(title):
                problems.append(f"{where}: the text starts by repeating the title; the title line is the heading")

    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)" if problems else "All pieces follow the conventions.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
