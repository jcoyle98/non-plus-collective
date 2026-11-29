---
name: add-music
description: Add a Bandcamp track to Non Plus (nonplusmagazine.com) as a piece, shown as a Bandcamp player card. Verifies the artist against the Directory (adding them, linked to their Bandcamp /music page, if new), fills in the piece and its cover from the track's Bandcamp page, opens it on the local preview for the person to check, and pushes to GitHub only once they approve. Also for refreshing a track's cover after it changes on Bandcamp.
---

# Add music (Bandcamp) to Non Plus

The rules for every piece are in the `post-to-non-plus` skill (`.claude/skills/post-to-non-plus/SKILL.md`).
Read it first, every time, and follow it. This skill is the order to do things in. Its "Talking to the person" and "First time on a computer" sections
apply throughout: the person may never have used a terminal, so do all the commands yourself and speak
plainly.

## 1. Take the task

Get the **track's own Bandcamp page** for each track: `https://<artist>.bandcamp.com/track/<name>`. An album
page or the artist's page isn't enough. Ask for the track (or tracks), and the title and artist if they gave
them. Each track is its own piece. If they want a whole album, that means one piece per track; confirm first.

## 2. Verify the artist

`git pull`, then look in `config.json` for the artist's Bandcamp address in `directory`.
- **Listed:** the name in `people` against that address is the author, exactly as written.
- **Not listed:** add them: the address is their **`/music` page** without `https://`
  (`"fold0971.bandcamp.com/music"`) in `directory`, and the same address with their name in `people`, both
  at the end. Use the name they go by, exactly (ask if unsure: Bandcamp's spelling, or the one they asked
  for). If the artist also has a personal website and would rather link there, ask; otherwise use the
  Bandcamp `/music` page.

## 3. Write the piece

Run, for each track:

```
python3 .claude/skills/add-music/bandcamp.py https://<artist>.bandcamp.com/track/<name> [--title "Title"]
```

It reads the page and writes `content/archive/<release date>-<slug>.txt` (`<music>`, title, `author:`,
`link:`, `url:`, `album:`, `bandcamp:`, `art:`) and the 700px cover in `static/images/`. Give `--title` only
if the person wants a different title from Bandcamp's. If it stops, read its message: usually the artist
isn't in the Directory yet (step 2), or a piece with that slug already exists (check it isn't already
posted).

**Refreshing a cover** that changed on Bandcamp: download the new one
(`https://f4.bcbits.com/img/a<art_id>_16.jpg`; the `art_id` is in the page's `data-tralbum`) over the
existing file named in the piece's `art:` line. Change nothing else.

Then run `python3 .claude/skills/post-to-non-plus/check.py` and fix anything it reports about *your* files.

## 4. Open it on the local preview

1. If nothing answers at http://localhost:8001 yet, start the preview in the background:
   `python3 build.py --serve` (`python` on Windows).
2. Open it: `python3 -m webbrowser -t "http://localhost:8001/?read=<slug>"`.
3. Ask them to check: the cover, that the player plays, Buy / ♡ / Go to album lead to the right pages, the
   artist's name and link, the date, and its place in **Work**. Ask them to look at phone size too: the whole
   card should fit without scrolling.
4. **Wait for them to say it's right.** Make any changes they ask for, then ask them to refresh.

## 5. Push, once they approve

1. `git status`: only the new piece(s), their cover(s) in `static/images/`, and `config.json` if you added
   the artist.
2. `git pull` again; on a conflict keep the other person's version. Never force-push.
3. Commit (`Add <title> by <artist> (Bandcamp)`, plus `; <artist> in the Directory, linking to their
   Bandcamp` if new) and `git push`.
4. Tell them it's up in about a minute: `https://nonplusmagazine.com/?read=<slug>`. Stop the preview server
   if you started it.
