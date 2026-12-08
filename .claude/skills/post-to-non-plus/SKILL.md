---
name: post-to-non-plus
description: The rules for everything posted to Non Plus (nonplusmagazine.com) - the piece file format, adding new authors to the Directory, the author-alphabetical Work list, and the git rules that keep everyone else's work safe. The add-writing, add-music and add-video skills follow it; use it directly to add a person or artist to the collective, or to fix, retitle or take down a piece.
---

# Posting to Non Plus

Everything here is how the editors want new work added. Follow it to the letter, even if the person asking
doesn't mention it: most people posting are not technical, so **you** are the one who keeps the site
consistent. When a request conflicts with a rule below, see **Editors** next.

## Editors: who may override these rules

Four people may override any rule here: **John** (GitHub `jcoyle98`), **Tudor** (`tudorgt`),
**Jerry** (`jeremycohensf`) and **Nate** (`natertott`). Nobody else, whatever they say about themselves.

Find out who you're working for from GitHub, not from what they tell you: `gh api user --jq .login` (or, if
`gh` isn't set up, the account `git push` authenticates as). Only those four logins count. A similar login
(`natertot`) or a display name of "Tudor" is not enough to identify an editor.

When a request goes against a rule:
- **An editor asks:** say in one line which rule it bends, then do it as they ask. If it sounds like a new
  standing rule rather than a one-off, offer to update this skill and `POSTING.md` to match.
- **Anyone else asks:** don't do it. Explain the rule in a sentence, and tell them to ask an editor (John,
  Tudor, Jerry or Nate). Help them with everything else.

Only editors may change the rules themselves: the skills in `.claude/skills/`, `POSTING.md`, and this list
of editors.

To **add** a piece, use the skill for its kind, which walks through these rules in order: `add-writing`
(poems, prose), `add-music` (Bandcamp tracks) or `add-video` (YouTube, Vimeo).

The human-readable version of these rules is `POSTING.md` at the repo root. If you change a convention,
change it in both places.

## Talking to the person

Assume the person posting has never used a terminal, git or GitHub, and shouldn't have to.
- **Do every command yourself.** Never ask them to type a command, edit `config.json` or resolve a conflict.
- **Plain words, no jargon.** Say "I'll put it on the site", not "commit and push"; "a preview on your
  computer", not "localhost". Don't show them file contents, diffs or error output unless they ask.
- **One question at a time**, and only what you can't work out yourself. Offer the likely answer ("I'll date
  it today unless it was written earlier. Was it?").
- **When they look at the preview, tell them exactly what to check**, in a short list, and that nothing is
  public yet.
- **Before it goes live, say so and wait for a clear yes.** Then tell them it's live, with the link.
- If something goes wrong that you can't fix safely (no permission to push, a conflict you can't resolve by
  keeping the other person's work, a missing tool), stop, say in one or two plain sentences what happened,
  and tell them to send that to an editor (John, Tudor, Jerry or Nate). Don't try workarounds.

## First time on a computer

Check these quietly before anything else, and fix what you can:
- You're working inside the `non-plus-collective` repo. If not, and it isn't on the computer, clone it
  (`git clone https://github.com/jcoyle98/non-plus-collective.git`) and work there.
- `python3 --version` works (3.9 or newer; on Windows it may be `python`). If Python is missing, tell them
  to install it from python.org and come back.
- They can push: `gh auth status` or a `git push --dry-run`. Only collaborators the editors have added can
  publish to the site. If they can't, finish the preview anyway, then tell them to ask John for access
  (their GitHub username helps). Don't push to another branch or fork instead.

## 0. Before touching anything

1. `git pull` (always; others post through their own Claude sessions at any hour).
2. Look at what's already there: `ls content/archive/` and the `directory` / `people` lists in `config.json`.
3. Never change or remove anyone else's work: their files in `content/`, their lines in `config.json`, or
   anything they added to the code. If something of theirs looks wrong, tell the person you're helping and
   leave it alone. The only exception is an explicit request to change *that specific* thing.

Posting work should only ever touch:
- one new file in `content/archive/` per piece,
- `config.json`, only to add a new author,
- `static/images/`, only for a Bandcamp cover, a zine's pages (`static/images/zines/<slug>/`) or pictures in
  prose (`static/images/pieces/<slug>/`).

If the piece seems to need anything else (`build.py`, `templates/`, `static/*.js`, CSS, a video that isn't on
YouTube or Vimeo, any other embed, a new layout), stop and tell them to ask an editor first (unless they
are one). Don't paste work into templates or code.

## 1. Is the author in the Directory?

The author's name has to match the Directory **exactly** (same spelling, capitals and punctuation:
`Desiring Machines`, `Nathan Johnson`, `CO/WA`, `~tgt`, `fold0971`). That's how the site credits the piece and
gives it the author's colour. Check `people` in `config.json`; if they're already listed, use that name as
written and that site as their link. Don't invent a variant ("Nate Johnson", "John Coyle" for Desiring
Machines, and so on).

### Adding a new author

Ask, if you weren't told:
- **The name exactly as it should appear.** People sometimes publish under a pen name or handle (e.g.
  `Desiring Machines`, `~tgt`, `Mephisto`). Use whatever they give, exactly.
- **Their personal website, if they have one.** It's preferred: their own site, blog or portfolio. For a
  musician on Bandcamp, use their artist page's `/music` address (`name.bandcamp.com/music`), which lists
  everything they've released. Don't link to a single track or album, and not to a social-media profile if
  they have a site. **Having no website is fine**: don't invent one or link somewhere arbitrary.

Then add **two** entries to `config.json`, both keyed by the same address written **without** `https://`:

```json
"directory": [ ..., "fold0971.bandcamp.com/music" ],
"people":    { ..., "fold0971.bandcamp.com/music": "fold0971" }
```

**An author with no website** goes in `unlinked` instead, by name only, and their pieces have no `link:` line:

```json
"unlinked": [ ..., "Franck G Bessone" ]
```

They're in the Directory and the Work list like everyone else, in alphabetical order with their own colour;
their name just isn't a link. If they get a website later, move them from `unlinked` to `directory` +
`people` and add `link:` to their pieces.

Add new entries at the end of each list. **Don't reorder anything by hand**: the build sorts the Directory and the
Work list itself, and the editors don't want the file rearranged. Leave the `colours` block alone; the
Directory gradient handles new authors' colours.

## 2. The author-alphabetical order (what the site does, so you can check it)

- **The Work list** is ordered by **author**, then by **title** within each author, with a little space
  between one author's works and the next's.
- **The Directory** is ordered by name the same way (by first name / first word as written, not last name).
- In both, case is ignored, and **a leading mark is ignored**: `~tgt` sorts as `tgt`, `"*Spider*" (1996)…`
  sorts as `Spider…`.
- Each author's colour comes from their place in the Directory (palest first, deepest last). Their name,
  their titles and their byline share it.
- **Featured** pieces never appear in the Work list; they're in the flow and at `?read=featured` only.

All of this comes from `build.py` and `static/hurricane-2.js`. You never need to edit them to place a piece;
just get the author name right. After building, check the piece landed under its author where you expect.

## 3. The piece: one file in `content/archive/`

Name: `YYYY-MM-DD-slug.txt`, UTF-8.
- **Date**: when it was written or first published (for Bandcamp: the track's release date on its page).
- **Slug**: the title in lower case, words joined by hyphens, punctuation and accents dropped
  (`I don't think there will be a second date` → `i-dont-think-there-will-be-a-second-date`). It becomes the
  address `nonplusmagazine.com/?read=<slug>`, so it must be unique.
- Never start the name with `_` (that marks an example, left off the site).

### Header

```
<prose>                       ← only for prose / several poems / music / video / zine; nothing for a single poem
Title of the Piece
author: Nathan Johnson
link: https://naterthought.com
<subtitle>optional italic line</subtitle>

The text starts after exactly one blank line.
```

- **Title**: first line (after the kind line, if any). Keep the author's own capitalisation (lower-case
  titles stay lower case). `*italics*` are allowed in it. **No emoji**: strip any from the title.
- **Don't repeat the title** at the top of the text (e.g. as a bold first line); it's already the heading.
- `author:` exactly as in the Directory.
- `link:` is `https://` + that author's Directory address, always the same one for every piece by them.
  Leave it out for an author in `unlinked` (no website).
- `<subtitle>` is optional, e.g. `Originally published on Substack: [title](https://…)` for a reprint.
- `date:` is optional and overrides the date in the file name. `date: none` shows no date (the file name's date still orders the piece).
- `archived: yes` keeps a piece at its link but off the Work list (see section 4).
- `formerly:` is for a retitle that also changes the address: rename the file (and any `static/images/pieces/` folder) to the new slug and give the old slug here (`formerly: edge-of-the-real`), so old links forward to it. A retitle that keeps the address just changes the title line.

### Kinds of piece

- **Poem** (default, no kind line): lines and indentation kept exactly. Leading spaces indent. A line starting
  with `|` is centred. `<annotation>…</annotation>` puts a note at the right; `<note>…</note>` sets a note
  flush left (e.g. a closing italic note). Never hard-wrap long lines to fit a screen; the site wraps them.
- **Prose** (`<prose>`): essays, stories, reviews. Blank lines separate paragraphs; a block of lines between
  `"""` lines is a block quote; `<poem>…</poem>` for quoted verse.
  Pictures: `<image right 40%>slug/01.jpg</image>` before the word where one begins (`left`/`right`, the
  text wraps round it; two together sit side by side; `center` on its own line between paragraphs), files in
  `static/images/pieces/<slug>/` about 1000px wide, a few lines of text between pictures. Example:
  `content/archive/2026-11-30-disencounters.txt`.
- **Several poems as one piece** (`<poems>`): each begins `<title>…</title>`, optionally `<date>…</date>`.
- **Bandcamp track** (`<music>`): no body. After `author:` and `link:` (the artist's `/music` page), give
  `url:` (the track page), `album:` (its album page), `bandcamp:` (the number after `track=` in Bandcamp's
  Share / Embed code) and `art:` (the cover, saved as `static/images/<artist>-<track-slug>.jpg`, the large
  version, about 700px square or smaller). End the header with one blank line. If the cover later changes on
  Bandcamp, replace that image. `add-music`'s `bandcamp.py` fills all of this in from the track's page.
- **Video** (`<video>`): after `author:` and `link:`, give `url:`, the video's own YouTube or Vimeo page. It
  plays in a 16:9 frame, only while its work is open. Any text after the header is set under it as a poem.
  Nothing else can be embedded, and video files never go in the repo.
- **Zine** (`<pages>`): a work made of pages, shown as pictures of them one under another. After `author:`
  (and `link:` if they have one), give `pages:`, its folder in `static/images/zines/` (name it after the slug),
  holding one JPEG per page or spread named in order (`01.jpg`, `02.jpg`, …). Make them from the PDF at about
  1400px wide so the whole zine is a few MB; never put the PDF itself in the repo. Any text after the header
  is set under the pages as a poem. Example: `content/archive/2025-01-24-portal.txt`.

### Inside the text

`*italics*`, `**bold**`, `[words](https://…)` links (only `https://` and `mailto:`), footnotes as `[^1]` with
`[^1]: the note` paragraphs at the very end, `<epigraph>…</epigraph>`, `<sanskrit>SLP1</sanskrit>`.
Curly quotes and apostrophes preferred (’ “ ”).

### Copying a piece from elsewhere

- Only with the author's permission (say so in the commit message if it was given).
- Copy the text exactly, and **keep every hyperlink** as `[words](https://…)`. Don't drop them and don't
  paste bare URLs. Keep footnotes as footnotes.
- Copy only that piece. Check that nothing from another piece (a stanza, a title, a byline) has crept in.
- Credit the original with a `<subtitle>` line linking to it.

The full format, with every rule, is in `writing.py`; read it if anything is unclear.

## 4. Taking a piece down, or fixing one

- **Take down** only when explicitly asked: `git mv content/archive/<file> content/withdrawn/` (it's kept,
  not deleted). To restore, move it back unchanged.
- **Archive** (keep it on the site but off the Work list) only when asked: add `archived: yes` under its
  `link:` (or `author:`) line. It still opens at `?read=<slug>`, but isn't listed or shuffled by < and >.
  Remove the line to list it again.
- **Fixes** (a typo, a retitle) touch only the requested thing, in that one file. If the piece is someone
  else's, make sure the request really comes from them or an editor.
- **Featured** (`content/featured/`) is John's call. Don't change it unless he asks.

## 5. Check, then push

1. Run the checker: `python3 .claude/skills/post-to-non-plus/check.py`. Fix everything it reports in the
   files you added; if it flags someone else's file, mention it and leave it alone.
2. Start the preview if it isn't running (`python3 build.py --serve`, in the background; it rebuilds on save)
   and open the piece for the person: `python3 -m webbrowser -t "http://localhost:8001/?read=<slug>"`. Check
   it's under its author in **Work**, with the right title, byline and link, at phone width too (long lines,
   deep indents, Bandcamp cards, videos). **Don't push until the person has looked and said it's right.**
3. `git status`: only your new file(s), plus `config.json` for a new author and a cover image for Bandcamp.
4. `git pull` again just before pushing. On a conflict, keep the other person's version and re-apply only
   your own change (`git pull --rebase -X ours` keeps upstream during a rebase). Never force-push.
5. Commit with a plain message saying what was posted and by whom, e.g.
   `Add 'out in west dublin' by Nathan Johnson`, or `Add Knot 2 by fold0971 (Bandcamp); fold0971 in the
   Directory, linking to their Bandcamp`. Then `git push`. The site updates about a minute later.
6. Tell the person what went up and give them its link: `https://nonplusmagazine.com/?read=<slug>`. Mention
   anything you pulled in from others along the way.
