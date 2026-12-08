// Hurricane 2.0: "non plus" in white with the menu (Work, Directory) beneath it, level with the middle of
// the page, across from the hurricane's eye.
// The menu opens a panel on the left, over the hurricane: the Directory (About, the people, Contact), or
// the Work list, whose titles open the pieces in the same panel. The box stays where it is throughout.
(function () {
  const page = document.querySelector("main.eye");
  if (!page) return;
  // a phone (decided in the page's first line, by its browser rather than the window's size)
  const isPhone = document.documentElement.classList.contains("phone");
  const photo = page.querySelector(".eye-photo");
  const box = page.querySelector(".eye-boxes");
  const panel = page.querySelector(".eye-panel");
  const sections = [...panel.querySelectorAll("[data-panel]")];
  const EYE = { x: 0.652, y: 0.659 };   // the eye's centre, as a fraction of the photograph

  // a click anywhere, or moving or scrolling over the background, changes the photograph (the hurricane first, then
  // Humanize's photographs): at most one new photograph every SWAP_MS
  const SWAP_MS = 120;
  const deck = window.PhotoDeck && window.FLICKER_IMAGES ? window.PhotoDeck(photo.dataset.base) : null;
  let lastSwap = -Infinity;
  function swap() {
    const now = performance.now();
    if (now - lastSwap < SWAP_MS) return;
    const next = deck && deck.next();
    if (!next) return;
    photo.src = next.src;
    lastSwap = now;
  }
  // a click or tap anywhere; moving the mouse, scrolling or swiping over the background (not over the panel)
  addEventListener("pointerdown", swap, { passive: true });
  const overBackground = (e) => !(e.target instanceof Element && e.target.closest(".eye-panel"));
  addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" && overBackground(e)) swap(); }, { passive: true });
  addEventListener("wheel", (e) => { if (overBackground(e)) swap(); }, { passive: true });
  addEventListener("touchmove", (e) => { if (overBackground(e)) swap(); }, { passive: true });

  // keep the box over the eye (a little above its centre), wherever the photograph's cropping puts it
  // the panel fits what it shows, so its right edge moves: the > arrow follows it
  // a cover arriving after the box has been fitted fits it again
  panel.querySelectorAll(".bc-art, .zine-page").forEach((a) => a.addEventListener("load", () => edges()));
  function edges() {
    if (panel.hidden) return;
    if (isPhone && !page.classList.contains("eye-framed")) {
      // a phone: the box, as tall as what it shows, sits in the middle of the space the full-sized box takes
      // (on a work, together with the < > strip under it: the space for the box already leaves room for it)
      panel.style.removeProperty("top");
      const cs = getComputedStyle(panel);
      // a Bandcamp card (the card itself; the date and name under it may scroll) must show whole: its cover
      // shrinks by exactly as much as the card would run past the bottom of the box
      const art = [...panel.querySelectorAll(".bc-art")].find((a) => a.offsetParent);
      if (art) {
        art.style.removeProperty("max-height");
        const bottom = panel.getBoundingClientRect().top + parseFloat(cs.maxHeight) - parseFloat(cs.paddingBottom);
        const over = art.closest(".bc-card").getBoundingClientRect().bottom - bottom;
        if (over > 0) art.style.maxHeight = `${Math.max(80, art.getBoundingClientRect().height - over - 1)}px`;
      }
      const top = parseFloat(cs.top), most = parseFloat(cs.maxHeight), h = panel.getBoundingClientRect().height;
      if (most > h) panel.style.top = `${top + (most - h) / 2}px`;
    }
    const r = panel.getBoundingClientRect();
    page.style.setProperty("--panel-right", `${r.right}px`);
    page.style.setProperty("--panel-bottom", `${r.bottom}px`);   // on phones the < > strip hangs from here
  }
  addEventListener("resize", edges);

  function place() {
    const W = innerWidth, H = innerHeight;
    if (!hurricane.w) return;
    const nw = hurricane.w, nh = hurricane.h;
    const s = Math.max(W / nw, H / nh), dw = nw * s, dh = nh * s;   // object-fit: cover, centred
    const x = (W - dw) / 2 + EYE.x * dw + W * 0.08, y = H / 2;   // right of the eye, level with the middle of the page
    const r = box.getBoundingClientRect();
    const left = Math.min(Math.max(8, x - r.width / 2), W - r.width - 8);
    box.style.left = `${left}px`;
    box.style.top = `${Math.min(Math.max(8, y - r.height / 2), H - r.height - 8)}px`;
    box.style.visibility = "visible";
    fitPanel(left);
  }

  // the panel fills the space between the left edge of the screen and "non plus", with an even margin each
  // side; it is only as tall as what it shows, and sits in the middle of the screen up and down.
  // On phones it is the sheet along the bottom instead (the stylesheet's).
  const narrow = { matches: isPhone };
  function fitPanel(titleLeft) {
    if (narrow.matches) {
      ["left", "width"].forEach((p) => panel.style.removeProperty(p));
      ["--panel-left", "--panel-width"].forEach((p) => page.style.removeProperty(p));
    } else {
      // the width of that space, less an even margin each side (the height follows what it shows)
      const gap = Math.max(20, titleLeft * 0.05);
      const width = Math.max(240, titleLeft - 2 * gap);
      const left = Math.max(8, (titleLeft - width) / 2);
      panel.style.left = `${left}px`;
      panel.style.width = `${width}px`;
      page.style.setProperty("--panel-left", `${left}px`);
      page.style.setProperty("--panel-width", `${width}px`);
    }
    edges();
  }
  // measured once, against the hurricane: the box stays put when the photograph changes
  const hurricane = { w: 0, h: 0 };
  const measure = () => { hurricane.w = photo.naturalWidth; hurricane.h = photo.naturalHeight; place(); };
  if (photo.complete) measure(); else photo.addEventListener("load", measure, { once: true });
  addEventListener("resize", place);
  document.fonts && document.fonts.ready.then(place);

  // open one panel (or none); the address follows (#directory, #work, #w-<work>), so back and forward work
  // the works, newest first. The site opens on the newest, in the "flow": a work with < and > for another,
  // at random. "Work" in the menu opens the list of every work, by title.
  // (an archived work, "archived: yes" in its file, opens only by its link: never in the list or the shuffle)
  const works = sections.filter((s) => s.dataset.panel.startsWith("w-") && !s.hasAttribute("data-archived")).map((s) => s.dataset.panel);
  // the site opens on the newest featured piece (several works as one); < and > then go through the works at
  // random, and "non plus" brings the featured piece back. It is never in the Work list or the shuffle.
  const featured = sections.filter((s) => s.dataset.panel.startsWith("f-")).map((s) => s.dataset.panel);
  const flow = [...featured, ...works];
  let opened = false;
  function open(name, record = true) {
    if (name === "featured") name = flow[0] || "";   // "Featured" (phones' first screen): the newest featured piece
    const known = sections.some((s) => s.dataset.panel === name);
    name = known ? name : "";
    sections.forEach((s) => {
      s.hidden = s.dataset.panel !== name;
      // Live embeds run only in the open work: leaving it unloads both video and audio.
      s.querySelectorAll("iframe[data-src]").forEach((frame) => {
        if (s.hidden && frame.hasAttribute("src")) {
          // Drop the browsing context so stopping playback adds no blank-page history entry.
          const idle = frame.cloneNode(false);
          idle.removeAttribute("src");
          frame.replaceWith(idle);
        } else if (!s.hidden && !frame.hasAttribute("src")) frame.src = frame.dataset.src;
      });
    });
    panel.hidden = !name;
    panel.scrollTop = 0;
    page.dataset.open = name;
    if (typeof noteSeen === "function") noteSeen(name);   // every work opened counts as seen, however it was reached
    // a phone with nothing open shows "non plus" with Work and Directory in the middle of the screen, on the
    // first visit, after a reload and after closing a panel alike
    if (name) opened = true;
    page.toggleAttribute("data-intro", isPhone && !name);
    page.querySelectorAll(".eye-menu a").forEach((a) => {
      const on = name === a.dataset.open;   // "Work" is lit only for the list, not in the flow
      a.toggleAttribute("aria-current", on);
    });
    if (record) history.pushState(null, "", name ? `#${name}` : location.pathname);
    place();   // and the panel is fitted beside the title
  }
  // < and >: another work, chosen at random (never the one showing)
  // < and > draw the next work at random, weighted against what has been seen recently. Each work's weight is
  //   1 - e^(-k / h)
  // where k is how many works have been seen since it was last seen (never seen: weight 1) and h, the
  // recovery time (after h other works a work is back to about 63%), is a quarter of the number of works, so it scales as the archive grows. The work on screen
  // comes back with a 3% chance, so the same one can appear again, rarely. The history lives only in this page: a
  // refresh starts it afresh. Works only: the featured piece is reached through "non plus".
  const seenAt = new Map();   // work -> the count at which it was last seen
  let seenCount = 0;
  function noteSeen(name) {
    if (works.includes(name)) seenAt.set(name, ++seenCount);
  }
  function step() {
    if (!works.length) return;
    const h = Math.max(1, works.length / 4);
    const current = page.dataset.open;
    const weights = works.map((w) => {
      if (w === current) return 0;   // set below
      if (!seenAt.has(w)) return 1;
      const k = seenCount - seenAt.get(w);   // works seen since
      return 1 - Math.exp(-k / h);
    });
    // the work on screen comes back with a 3% chance exactly
    const others = weights.reduce((a, b) => a + b, 0);
    const at = works.indexOf(current);
    if (at >= 0) weights[at] = others > 0 ? others * 0.03 / 0.97 : 1;
    let r = Math.random() * weights.reduce((a, b) => a + b, 0);
    let i = 0;
    while (i < works.length - 1 && (r -= weights[i]) > 0) i++;
    open(works[i]);
  }
  page.addEventListener("click", (e) => {
    if (!e.target.closest(".eye-step")) return;
    e.preventDefault();
    step();
  });
  // on a phone, a tap anywhere in the lower half of the screen does the same (left half <, right half >),
  // except on anything that does something of its own: a link, a button, a player or an embed. (A tap only:
  // a swipe to scroll the text is not a click.)
  const phoneSized = { matches: isPhone };
  page.addEventListener("click", (e) => {
    if (!phoneSized.matches || !/^[wf]-/.test(page.dataset.open)) return;
    if (e.clientY < innerHeight / 2) return;
    if (e.target.closest("a, button, iframe, video, audio, input, select, textarea, label, [role=button], .bc-card, .eye-boxes")) return;
    if (String(getSelection()).length) return;   // not when choosing text to copy
    step();
  });
  page.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-open]");   // only links that open something (the page itself carries data-open too)
    if (!a) return;
    e.preventDefault();
    const name = a.dataset.open;
    // clicking what's already open closes it (Work, while a work is showing)
    const showing = page.dataset.open, isOpen = name === showing;
    open(isOpen && a.closest(".eye-menu") ? "" : name);
  });
  addEventListener("popstate", () => open(current(location.hash.slice(1)), false));
  addEventListener("keydown", (e) => { if (e.key === "Escape" && page.dataset.open) open(""); });
  if ("scrollRestoration" in history) history.scrollRestoration = "manual";


  // a visit starts in the flow, on the newest featured piece (or else the newest work), unless the address
  // names a piece (below)
  // ...or is a link made to share, which opens directly, phone or not: ?read=featured for the featured piece
  // (its only address: featured pieces are never reachable by name), or ?read=<work> for a work
  // (e.g. ?read=the-chameleon). The address is then tidied, so a reload starts fresh as usual.
  // A retitled work keeps its old addresses ("formerly:" in its file), which lead to it under its new one.
  const moved = new Map(sections.flatMap((s) => (s.dataset.formerly || "").split(" ").filter(Boolean).map((old) => [old, s.dataset.panel])));
  const current = (name) => moved.get(name) || name;
  const asked = new URLSearchParams(location.search).get("read");
  const wanted = asked && asked !== "featured" ? current("w-" + asked).slice(2) : asked;
  const shared = wanted === "featured" ? flow[0]
    : wanted && sections.some((s) => s.dataset.panel === "w-" + wanted) ? "w-" + wanted : "";   // archived works too
  // A piece's own address (#w-<work>, as the address bar shows while reading it, e.g. #w-tenderscope or
  // #w-the-chameleon) opens that piece, so a copied link leads to it, on a fresh visit or a reload.
  const linkHere = current(location.hash.slice(1));
  const liveLink = /^w-/.test(linkHere) && sections.some((s) => s.dataset.panel === linkHere) ? linkHere : "";
  // a reload stays wherever the reader was (the colour scheme still changes); a fresh visit starts as usual
  const nav = performance.getEntriesByType && performance.getEntriesByType("navigation")[0];
  const reloaded = nav && (nav.type === "reload" || nav.type === "back_forward");
  const here = current(location.hash.slice(1));
  const stay = reloaded && here && sections.some((s) => s.dataset.panel === here) ? here : "";
  // (a reload with nothing open stays with nothing open, rather than bringing back the featured piece)
  const start = shared || liveLink || stay || (reloaded ? "" : isPhone ? "" : flow[0] || "");   // a phone starts on its first screen
  if (shared || liveLink || stay || reloaded) opened = true;
  open(start, false);
  history.replaceState(null, "", location.pathname + (start ? `#${start}` : ""));

  // "non plus" is a link to the colours: each click steps to the next scheme (the photograph's two colours,
  // the ground behind them, and the authors' gradient)
  const SCHEMES = [   // the dark ones from the other drafts (white text stays readable on all of them)
    { dark: "#0c0513", light: "#6da7d0", bg: "#180826" },   // night and blue
    { dark: "#274a49", light: "#e0c9e3", accent: "#609c98" }, // teal and lilac
    { dark: "#3d4e78", light: "#d0ccbd", accent: "#7e94c5" }, // navy and bone
    { dark: "#722b35", light: "#cfa98d", accent: "#c86f7c" }, // oxblood and rose
    { dark: "#100d12", light: "#e8c273" },                  // umber and gold
    { dark: "#1e1d19", light: "#abac88" },                  // moss and sage
    { dark: "#000000", light: "#ffffff", accent: "#9b9b9b", hover: "#9a9a9a" }, // original
    { dark: "#a43434", light: "#e1b867", accent: "#d87979" }, // red and gold
    { dark: "#43396a", light: "#8ec6ab", accent: "#a397d0" }, // violet and mint
  ];
  const hex = (h) => [1, 3, 5].map((i) => (parseInt(h.slice(i, i + 2), 16) / 255).toFixed(3));
  const luminance = (h) => {
    const [r, g, b] = hex(h).map(Number).map((c) => (c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4));
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const contrast = (a, b) => { const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
  const readable = (ground) => (contrast("#ffffff", ground) >= contrast("#000000", ground) ? "#ffffff" : "#000000");
  const funcs = ["feFuncR", "feFuncG", "feFuncB"].map((f) => document.querySelector(`#eye-night-blue ${f}`));
  // the authors' colours: a gradient of the scheme's own colour (its light one, the tint of the photograph),
  // palest for the first name in the Directory, deepest for the last. Each author keeps their place in it, so
  // their name, their titles (in the Work list and over their work) and their name at its foot share a shade.
  const members = [...page.querySelectorAll(".eye-people [data-author]")].map((a) => a.dataset.author);
  const authored = [...page.querySelectorAll("[data-author]")];
  const toHex = (rgb) => "#" + rgb.map((v) => Math.round(v * 255).toString(16).padStart(2, "0")).join("");
  const mix = (a, b, t) => toHex(hex(a).map(Number).map((v, i) => v + (Number(hex(b)[i]) - v) * t));
  function shades(s) {
    const bottom = s.accent || s.light;
    // A visibly coloured light tint at the top, deepening to the background's dominant accent.
    const top = mix(bottom, "#ffffff", 0.45);
    const n = Math.max(members.length - 1, 1);
    return { at: new Map(members.map((m, i) => [m, mix(top, bottom, i / n)])), rest: bottom };
  }
  let scheme = 0;
  function nextScheme() { setScheme(scheme + 1); }
  function setScheme(k) {
    scheme = (k + SCHEMES.length) % SCHEMES.length;
    const s = SCHEMES[scheme], d = hex(s.dark), l = hex(s.light);
    funcs.forEach((f, i) => f && f.setAttribute("tableValues", `${d[i]} ${l[i]}`));
    const ground = s.bg || s.dark;
    document.body.style.background = ground;
    // the panel is the scheme's main colour, its text white or black: whichever reads better on it (a scheme
    // can name its own text colour as "text")
    page.style.setProperty("--panel-bg", ground);
    page.style.setProperty("--scheme-light", s.light);   // the arrows and "close"
    // links light up in the scheme's light colour (or its own "hover", where that would be the text colour)
    document.documentElement.style.setProperty("--hover", s.hover || s.light);
    page.style.setProperty("--panel-bg-80", `rgba(${hex(ground).map((v) => Math.round(v * 255)).join(", ")}, .925)`);   // 92.5%
    page.style.setProperty("--panel-fg", s.text || readable(ground));
    // links in a piece's text: the text colour, shaded a little towards the scheme's other colour (its light
    // one, the photograph's tint); where that is the text colour itself (black and white), towards grey
    const fg = s.text || readable(ground);
    const toward = s.light.toLowerCase() === fg.toLowerCase() ? "#808080" : s.light;
    page.style.setProperty("--link", mix(fg, toward, 0.75));   // well towards it: plainly coloured
    photo.style.filter = "none"; void photo.offsetWidth; photo.style.filter = "";   // repaint with the new colours
    // the authors' shades, from this scheme (anyone not in the Directory takes the deepest)
    const { at, rest } = shades(s);
    authored.forEach((el) => {
      const c = at.get(el.dataset.author) || rest;
      el.style.color = c;
      el.style.setProperty("--c", c);
      el.style.setProperty("--c-hover", mix(c, "#ffffff", .3));
    });
  }
  // every visit opens on a scheme of its own, at random
  setScheme(Math.floor(Math.random() * SCHEMES.length));

  const mark = page.querySelector(".eye-mark");
  // "non plus" also brings back the featured piece (the newest), wherever you are
  function home() {
    nextScheme();
    if (flow[0] && page.dataset.open !== flow[0]) open(flow[0]);
  }
  mark.addEventListener("click", home);
  mark.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); home(); } });

  // footnotes: the mark and the arrow back move within the piece, without changing the address
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-fn], a[data-fn-back]");
    if (!a) return;
    e.preventDefault();
    const piece = a.closest("article") || document;
    const target = a.dataset.fn
      ? piece.querySelector(`[data-fn-note="${a.dataset.fn}"]`)
      : piece.querySelector(`a[data-fn="${a.dataset.fnBack}"]`);
    if (target) target.scrollIntoView({ behavior: "smooth", block: "center" });
  }, true);

  // "fullscreen" (computers only): the box with the work fills the window; again, Escape, or leaving the work,
  // puts it back
  (function () {
    const full = page.querySelector(".eye-full");
    if (!full || isPhone) return;
    const set = (on) => {
      page.classList.toggle("full", on);
      full.setAttribute("aria-pressed", String(on));
      full.textContent = on ? "exit fullscreen" : "fullscreen";
      try { sessionStorage.setItem("hurricane-2-full", on ? "1" : "0"); } catch (_) {}
      if (!on) place();   // the box goes back beside "non plus"
    };
    full.addEventListener("click", (e) => { e.preventDefault(); set(!page.classList.contains("full")); });
    addEventListener("keydown", (e) => { if (e.key === "Escape" && page.classList.contains("full")) { e.stopImmediatePropagation(); set(false); } }, true);
    // only a work (or the featured piece) has it: opening the Directory or the Work list leaves fullscreen
    new MutationObserver(() => { if (!/^[wf]-/.test(page.dataset.open)) set(false); })
      .observe(page, { attributes: true, attributeFilter: ["data-open"] });
    // a reload keeps fullscreen, as it keeps the place (only within this tab; a fresh visit starts windowed)
    let was = null;
    try { was = sessionStorage.getItem("hurricane-2-full"); } catch (_) {}
    if (reloaded && was === "1" && /^[wf]-/.test(page.dataset.open)) set(true);
  })();
})();
