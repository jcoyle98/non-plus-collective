"""Read a Bandcamp track page and write its piece for Non Plus: the file in content/archive/ and the cover in
static/images/. Only reads Bandcamp; never touches config.json or anyone else's files.

    python3 .claude/skills/add-music/bandcamp.py https://artist.bandcamp.com/track/name [--title "Title"]

The author is the Directory name (config.json) whose address is this artist's Bandcamp. If there isn't one,
it stops: add the artist to the Directory first (see the post-to-non-plus skill), then run it again.
"""

import argparse
import html
import json
import re
import sys
import unicodedata
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Non Plus posting script)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def slugify(text):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text.replace("'", "").replace("’", "").lower()).strip("-")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url", help="the track's own Bandcamp page (…/track/…)")
    parser.add_argument("--title", help="the title, if it should differ from Bandcamp's")
    args = parser.parse_args()
    if "/track/" not in args.url:
        sys.exit("Give the track's own page (…bandcamp.com/track/…), not an album or the artist's page.")

    page = fetch(args.url).decode("utf-8", "replace")
    m = re.search(r'data-tralbum="([^"]*)"', page)
    if not m:
        sys.exit("Couldn't read the track from that page. Is it a public Bandcamp track?")
    tralbum = json.loads(html.unescape(m.group(1)))
    track_url = tralbum.get("url") or args.url.split("?")[0]
    base = re.match(r"https://[^/]+", track_url).group(0)
    album = tralbum.get("album_url") or ""
    album = base + album if album.startswith("/") else album or track_url
    released = re.search(r"released ([A-Z][a-z]+ \d{1,2}, \d{4})", page)
    if not released:
        sys.exit("Couldn't find the release date ('released …') on the page.")
    when = datetime.strptime(released.group(1), "%B %d, %Y").date()
    title = args.title or tralbum["current"]["title"]

    config = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    host = base.removeprefix("https://")
    sites = [s for s in config["directory"] if s.split("/")[0] == host]
    if not sites:
        sys.exit(f"{host} isn't in the Directory. Add the artist to config.json first "
                 f"(address \"{host}/music\"), then run this again.")
    site = sites[0]
    author = config["people"][site]

    slug = slugify(title)
    art_name = f"{slugify(author) or slugify(host.split('.')[0])}-{slug}.jpg"
    piece = ROOT / "content" / "archive" / f"{when.isoformat()}-{slug}.txt"
    existing = [p for p in (ROOT / "content" / "archive").glob(f"*-{slug}.txt")]
    if existing:
        sys.exit(f"There's already a piece with the slug '{slug}': {existing[0].name}. Choose another --title.")

    (ROOT / "static" / "images" / art_name).write_bytes(fetch(f"https://f4.bcbits.com/img/a{tralbum['art_id']}_16.jpg"))
    piece.write_text(
        f"<music>\n{title}\nauthor: {author}\nlink: https://{site}\nurl: {track_url}\nalbum: {album}\n"
        f"bandcamp: {tralbum['id']}\nart: {art_name}\n\n", encoding="utf-8")
    print(f"Wrote content/archive/{piece.name} and static/images/{art_name} (700px cover)")
    print(f"'{title}' by {author}, released {released.group(1)}; preview at http://localhost:8001/?read={slug}")


if __name__ == "__main__":
    main()
