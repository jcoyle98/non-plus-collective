---
name: add-video
description: Add a video (YouTube or Vimeo) to Non Plus (nonplusmagazine.com) as a piece, played in the site's own frame. Verifies the author against the Directory (adding them if new), writes the piece, opens it on the local preview for the person to check, and pushes to GitHub only once they approve.
---

# Add a video to Non Plus

The rules for every piece are in the `post-to-non-plus` skill (`.claude/skills/post-to-non-plus/SKILL.md`).
Read it first, every time, and follow it. This skill is the order to do things in. Its "Talking to the person" and "First time on a computer" sections
apply throughout: the person may never have used a terminal, so do all the commands yourself and speak
plainly.

## 1. Take the task

Get:
- **the video's own page on YouTube or Vimeo** (`youtube.com/watch?v=…`, `youtu.be/…`, `youtube.com/shorts/…`,
  `vimeo.com/<number>`). Those are the only two the site can play. For a video anywhere else (Instagram,
  TikTok, a file on someone's computer), stop and tell them to ask an editor (John, Tudor, Jerry or Nate):
  the site can't show it yet, and video files are not to be put in the repo.
- **the title** (the author's, not necessarily the platform's; no emoji),
- **the author** (who made it, which may not be the channel's owner),
- **the date**: when it was made or first published (the upload date if nobody knows),
- optionally **a short text** to go under it (a note, credits, a poem): it's set as a poem below the video.

The video must be public or unlisted and allow embedding. If the preview shows "Video unavailable", that's
the usual cause: the owner has to turn embedding on.

## 2. Verify the author

`git pull`, then look the name up in `people` in `config.json`.
- **Listed:** use that name exactly and `https://` + its address as `link:` (no `link:` if they're in
  `unlinked`).
- **Not listed:** confirm they're new, ask for their personal website (if they have none, their YouTube or
  Vimeo channel page will do, or no link at all: `unlinked`, and no `link:` line), and add them to `config.json` as the rules say (`directory` and `people`, at
  the end, the address without `https://`).

## 3. Write the piece

Create `content/archive/YYYY-MM-DD-slug.txt`:

```
<video>
Title of the Video
author: Name as in the Directory
link: https://their.site
url: https://www.youtube.com/watch?v=XXXXXXXXXXX

Optional text under the video, laid out like a poem.
```

End the header with one blank line even if there's no text. Then run
`python3 .claude/skills/post-to-non-plus/check.py` and fix anything it reports about *your* file.

## 4. Open it on the local preview

1. If nothing answers at http://localhost:8001 yet, start the preview in the background:
   `python3 build.py --serve` (`python` on Windows).
2. Open it: `python3 -m webbrowser -t "http://localhost:8001/?read=<slug>"`.
3. Ask them to check: the video plays (and stops when they go to another work), the title, the author's name
   and link, the date, any text under it, and its place in **Work**. Ask them to look at phone size too.
4. **Wait for them to say it's right.** Make any changes they ask for, then ask them to refresh.

## 5. Push, once they approve

1. `git status`: only the new piece (and `config.json` if you added an author).
2. `git pull` again; on a conflict keep the other person's version. Never force-push.
3. Commit (`Add '<title>' by <author> (video)`, plus `; <author> in the Directory` if new) and `git push`.
4. Tell them it's up in about a minute: `https://nonplusmagazine.com/?read=<slug>`. Stop the preview server
   if you started it.
