# Posting to Non Plus

How to put new work on nonplusmagazine.com. Read this before you post. Most problems come from skipping one of
these steps.

**Posting with Claude?** Ask it to post your piece. It will use the `post-to-non-plus` skill in this repo
(`.claude/skills/post-to-non-plus/`), which follows every rule here and checks your file before pushing.
There's one skill per kind of piece: `add-writing`, `add-music` (Bandcamp) and `add-video`. Each checks the
author, writes the piece, opens it on your computer for you to look at, and pushes only once you say it's right.

## The easiest way: ask Claude

1. Open Claude Code in the `non-plus-collective` folder (or ask Claude to download it for you:
   `https://github.com/jcoyle98/non-plus-collective`).
2. Say what you want, in your own words: *"Post this poem by Brooke Corso"* and paste it in;
   *"Add this Bandcamp track"* with the link; *"Put this YouTube video on Non Plus"*.
3. Claude asks for anything it needs, then opens the piece in your browser. Nothing is public yet.
4. Look it over. Tell Claude what to change, or say it looks right. Only then does it go on the site.

If you've never posted before, you need access first: ask John to add your GitHub account.

## Editors

**John** (GitHub `jcoyle98`), **Tudor** (`tudorgt`), **Jerry** (`jeremycohensf`) and **Nate** (`natertott`)
are the editors. They can make exceptions to anything in this guide, and only they can change it. If you
need an exception, ask one of them.

## The short version

1. **Pull first:** `git pull`.
2. **Add one text file** to `content/archive/`, named `YYYY-MM-DD-slug.txt` (see below).
3. **New author?** Add them to `config.json` (see [New authors](#new-authors)).
4. **Look at it locally:** `python3 build.py --serve`, then open http://localhost:8001 and check your piece in
   **Work**, on a computer *and* at phone size.
5. **Pull again, then push:** `git pull`, then `git push`. The site updates about a minute later.

That's all. You should almost never need to touch `build.py`, `static/`, or `templates/` to post work.

## Rules

- **Never change or remove anyone else's work.** That includes their text files, their entries in
  `config.json`, and anything they added to the code. If you think something of theirs is wrong, tell them or
  an editor; don't fix it yourself.
- **Pull before you start and again before you push.** If git reports a conflict, keep the other person's
  version and re-apply only your own change. Never force-push.
- **One piece, one file.** Don't paste work into templates or into `build.py`. If your piece needs something
  the format below can't do (a video, a live embed, a new layout), ask an editor first.
- **No emoji in titles.** Titles are set in the site's own type.
- **Don't repeat the title in the text.** The title line already becomes the heading; starting the poem with
  the title again (in bold, say) shows it twice.
- **The author name must match the Directory exactly,** e.g. `Desiring Machines`, `Nathan Johnson`,
  `~tgt`, the same spelling and capitals every time. That's how the site gives each author their colour.
- **Check your piece on a phone-sized screen** before pushing. Long lines, deep indents and wide images
  behave differently there.

## The file

Every piece is one plain-text file (UTF-8) in `content/archive/`:

```
content/archive/2026-11-04-out-in-west-dublin.txt
```

- **The date** at the front is the piece's date, shown under it. Use the date it was written or published.
- **The slug** after the date becomes its address (`nonplusmagazine.com/?read=out-in-west-dublin`). Use
  lower case, with words separated by hyphens and no punctuation.
- **A name starting with `_`** makes the file an example: it's left out of the site. Don't use this for real
  work.

### The top of the file

```
Title of the Piece
author: Nathan Johnson
link: https://naterthought.com
<subtitle>optional: shown in italics under the title</subtitle>

The text starts after one blank line…
```

| Line | Required? | What it does |
|---|---|---|
| Title | yes, first line | The heading, and the name in the Work list. `*italics*` work here. |
| `author:` | yes | Exactly as in the Directory. |
| `link:` | if they have a site | The author's own site; their name links to it. Leave it out if they're in `unlinked`. |
| `<subtitle>…</subtitle>` | no | Italic line under the title, e.g. `Originally published on Substack: [title](https://…)`. |
| `date:` | no | Overrides the date in the file name: `date: 2026-11-04`. `date: none` shows no date (the file name's date still orders it). |
| `formerly:` | no | A retitled piece's old address(es), e.g. `formerly: edge-of-the-real`: links to the old name lead to it. |
| `archived:` | no | `archived: yes` keeps the piece on the site, at its own link (`?read=<slug>`), but off the Work list and out of the < > shuffle. Remove the line to list it again. |

Then **one blank line**, then the text.

## What kind of piece

The first line can name the kind of piece. With no such line, the piece is a **poem**.

### Poems (the default)

Line breaks and indentation are kept exactly as typed.

```
First line of the poem
    an indented line (leading spaces indent, half a character each)

A blank line starts a new stanza.
| a line starting with "|" is centred
A line with a note at the right <annotation>[strophe 1]</annotation>
```

- **Long lines** wrap with the overflow indented underneath, so they still read as one line. Don't break
  them by hand to fit a screen.
- **A very deep indent** is shortened on narrow screens, so don't rely on exact positions far to the right.
- **`<note>…</note>`** sets a note flush left, e.g. an aside at the end of a poem.

### Prose: essays, stories, reviews

Start the file with a line reading `<prose>`:

```
<prose>
Title
author: …
link: …

A paragraph. Line breaks inside a paragraph don't matter; it is set
justified, like a book, with its first line indented.

A blank line starts the next paragraph.

"""
A block quote, set in from both sides. It can run to several paragraphs.
"""

<poem>
Verse quoted inside prose
    keeps its lines, as in a poem file.
</poem>
```

**Pictures in prose.** Put the pictures in `static/images/pieces/<slug>/` (`01.jpg`, `02.jpg`, …, about 1000px
wide), then write `<image right 40%>slug/01.jpg</image>` just before the word where the picture should begin.
It sits to the right (or `left`) of the text, which wraps around it, at that share of the column's width, in a
frame of the colour scheme's light colour. Two written together sit side by side. A picture on its own line,
between paragraphs, as `<image center 66%>slug/13.jpg</image>`, is set alone and centred. On phones every
picture takes the whole width. Leave a few lines of text between one picture and the next. Example:
`content/archive/2026-11-30-disencounters.txt`.

### Several poems as one piece

Start with `<poems>`. Each poem begins with its own `<title>`, and can have its own `<date>`:

```
<poems>
Three Poems
author: …
link: …

<title>The First</title>
<date>2026-03-24</date>

Its lines…

<title>The Second</title>

Its lines…
```

### A track on Bandcamp

Start with `<music>`. The piece shows as a Bandcamp card: the cover, Bandcamp's own player, and Buy /
wishlist / Go to album. There's no text body.

```
<music>
Knot 2
author: fold0971
link: https://fold0971.bandcamp.com/music
url: https://fold0971.bandcamp.com/track/knot-2
album: https://fold0971.bandcamp.com/album/knot-set-2
bandcamp: 72531829
art: fold0971-knot-2.jpg

```

- **`url:`** is the track's own page; **`album:`** is its album's page.
- **`bandcamp:`** is the track's number. On the track's Bandcamp page, choose **Share / Embed**, copy the
  embed code, and take the number after `track=`.
- **`art:`** is the cover image, saved in `static/images/` and named `artist-track.jpg`. Download the large
  version (open the cover on Bandcamp and save the image), and keep it about 700 pixels square or smaller. If
  the artist later changes the cover on Bandcamp, replace this file.
- **The date** is the track's release date on Bandcamp ("released March 6, 2025").

### A video (YouTube or Vimeo)

Start with `<video>`, and give the video's own page as `url:`. It plays in the site's own frame. Any text
after the header is set under the video, like a poem.

```
<video>
Title of the Video
author: …
link: …
url: https://www.youtube.com/watch?v=XXXXXXXXXXX

```

Only YouTube and Vimeo work, and the video must allow embedding. Never put video files in the repo; for
anything else, ask an editor.

### A zine (pictures of its pages)

Start with `<pages>`, and give `pages:`, the name of the zine's folder in `static/images/zines/`. That folder
holds one picture per page (or per spread), named in order: `01.jpg`, `02.jpg`, … The pages are shown one
under another, each the width of the text. Any text after the header is set under them, like a poem.

```
<pages>
Portal
author: Andrew Cohen
pages: portal

```

Make the pictures from the zine's PDF at about 1400 pixels wide, as JPEGs, so the whole zine stays a few
megabytes. Never put the PDF itself in the repo. Name the folder after the piece's slug.

## Inside any text

| Write | Get |
|---|---|
| `*words*` | *italics* |
| `**words**` | **bold** |
| `[words](https://address)` | a link. It opens in a new tab and is coloured (the site has no underlines). Only `https://` and `mailto:` addresses work. |
| `[^1]` and, at the very end, a paragraph `[^1]: the note` | a footnote: a small raised number, with the note set small at the end. |
| `<epigraph>lines…</epigraph>` | an epigraph, italic and right-aligned above the text |
| `<sanskrit>SLP1</sanskrit>` | Devanagari, from SLP1 transliteration |

Use real apostrophes and quotation marks where you can (’ “ ”); straight ones (' ") also work.

**Copying from another site:** keep the links. Turn each one into `[words](https://address)`; don't paste
bare URLs into the text, and don't drop them.

## New authors

Each author needs two lines in `config.json`:

1. Their site in `directory`, the address without `https://`, e.g. `"fold0971.bandcamp.com/music"`.
2. Their name in `people`, against that same address: `"fold0971.bandcamp.com/music": "fold0971"`.

Use their personal website if they have one (their own site, blog or portfolio). **No website is fine:**
put their name in `unlinked` instead (`"unlinked": ["Franck G Bessone"]`), and leave the `link:` line out
of their pieces. Their name shows in the Directory, just not as a link. For a musician on Bandcamp, use their `/music` page: it lists everything they've released (the bare
`name.bandcamp.com` address can redirect to a single album).

The Directory and the Work list sort themselves alphabetically (a leading `~` or quotation mark is ignored),
and each author's colour comes from their place in the Directory. Don't reorder anything by hand.

## Featured

The featured piece is several works shown together under one title. It opens the site, and its link is
always `nonplusmagazine.com/?read=featured`. To change it, add a file to `content/featured/`, named
`YYYY-MM-DD-slug.txt` (the newest is the one shown):

```
Three Poems

savitr-of-the-triple-fold
the-chameleon
apres-diner-chez-hegel
```

That's the title, a blank line, then the works in order, one slug per line. The works themselves are ordinary
files in `content/archive/`. Featured is John's call; ask before changing it.

## Before you push: checklist

- [ ] `git pull` done, just now
- [ ] File name is `YYYY-MM-DD-slug.txt`, slug in lower case with hyphens
- [ ] First line is the title (no emoji, not repeated in the text)
- [ ] `author:` matches the Directory exactly; `link:` is there (unless they have no website)
- [ ] One blank line between the header and the text
- [ ] Links kept, as `[words](https://…)`
- [ ] Looked at it locally: on a computer and at phone size
- [ ] Nothing of anyone else's changed: `git status` lists only your own files (and `config.json` if
      you added yourself)
