---
name: add-writing
description: Add a piece of writing to Non Plus (nonplusmagazine.com) - a poem, several poems as one piece, an essay, story or review, typed in, pasted, attached or copied from another site. Verifies the author against the Directory (adding them if new), writes the piece in the archive's format, opens it on the local preview for the person to check, and pushes to GitHub only once they approve. For Bandcamp tracks use add-music; for videos, add-video.
---

# Add writing to Non Plus

The rules for every piece are in the `post-to-non-plus` skill (`.claude/skills/post-to-non-plus/SKILL.md`).
Read it first, every time, and follow it: that's where the file format, the Directory and the git rules
live. This skill is the order to do things in. Its "Talking to the person" and "First time on a computer" sections
apply throughout: the person may never have used a terminal, so do all the commands yourself and speak
plainly.

## 1. Take the task

Get, from the request or by asking (one short question at a time; the person may not be technical):
- **the text**: pasted, in an attached file, or a link to where it's published. From a link, fetch the page
  and copy *only that piece*, exactly, keeping every hyperlink as `[words](https://…)` and footnotes as
  footnotes. Reprints need the author's permission; if it isn't clear they gave it, ask.
- **the title**, as the author writes it (keep their capitals; remove any emoji),
- **the author**,
- **the date** it was written or first published (if nobody knows, use today's date and say so),
- **what kind it is**: a poem (the default), several poems as one piece (`<poems>`), or prose (`<prose>`).
  Line breaks that matter mean a poem; paragraphs mean prose. If unsure, ask.

## 2. Verify the author

`git pull`, then look the name up in `people` in `config.json`.
- **Listed:** use the name exactly as it's written there and `https://` + its address as `link:`. If
  they're in `unlinked` instead (no website), leave out `link:`.
- **Close but not exact** ("Nate Johnson", "brooke corso"): use the listed spelling, and tell them.
- **Not listed:** confirm they really are new (not a pen name of someone listed), then ask for their
  personal website and add them to `config.json` as the rules say (`directory` and `people`, at the end,
  the address without `https://`). If they have no website, that's fine: add them to `unlinked` and leave out `link:`.

## 3. Write the piece

Create `content/archive/YYYY-MM-DD-slug.txt` (slug: the title in lower case with hyphens, no punctuation; it
must not already exist). Header: the kind line if needed, the title, `author:`, `link:`, an optional
`<subtitle>` (for a reprint: `Originally published on …: [title](https://…)`), one blank line, then the text.

Keep the author's line breaks, indentation and spelling. Don't correct, rephrase, tidy or "improve" the
writing, and don't hard-wrap long lines. Don't repeat the title as the first line of the text.

Then run `python3 .claude/skills/post-to-non-plus/check.py` and fix anything it reports about *your* file.

## 4. Open it on the local preview

1. If nothing answers at http://localhost:8001 yet, start the preview in the background:
   `python3 build.py --serve` (it rebuilds whenever a file is saved). On Windows the command may be
   `python` instead of `python3`.
2. Open the piece in their browser: `python3 -m webbrowser -t "http://localhost:8001/?read=<slug>"`.
3. Tell them what to check: the title, the author's name and link, the date, the line breaks, indents and
   italics, and the piece's place in **Work** (under its author, in alphabetical order). Ask them to look at
   phone size too (in the browser's responsive view, or by narrowing the window).
4. **Wait for them to say it's right.** If they want changes, make them in the file, then ask them to
   refresh. Don't push while they're still looking.

## 5. Push, once they approve

1. `git status`: only the new piece (and `config.json` if you added an author). Anything else, leave out.
2. `git pull` again; on a conflict keep the other person's version and re-apply only yours. Never force-push.
3. Commit (`Add '<title>' by <author>`, plus `; <author> in the Directory` if new) and `git push`.
4. Tell them it's up in about a minute, with the link: `https://nonplusmagazine.com/?read=<slug>`. Stop the
   preview server if you started it.
