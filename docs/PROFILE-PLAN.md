# Profile plan

Locked 2026-09-11, from the approved preview (v7 of the card rewrite). Since
2026-11-24 the card is black and white, one dark card in both of GitHub's
modes: see the Look row. Since 2026-12-26 a banner above the card leads to the
portfolio, https://thepaddock.page.

**Positioning.** AI Solutions Engineer is the title. UI/UX and frontend carry
the evidence. Copy is a senior engineer's register: precise nouns, stated once,
no em dashes, no folksy phrasing, nothing bilingual presented as a feat.

**Rhythm.** Working branch `profile/rewrite`. Each phase: build, run
`python3 tools/verify.py` (the fixed audit for this repo: both themes, the link
buttons, the animation ceiling, overflow and containment, a mid-motion
screenshot), check for regressions, push. One sweep across every phase at the
end. One PR to `main`, opened only when Ali says so, merged with a merge
commit, never squashed. Fast-forward the branch after the merge.

---

## The card, as decided

| Block | What ships |
|-------|------------|
| Banner | Above the card, the first thing on the page: a real picture of the room, its own sign as the title, `My portfolio, built as a room` and one call, `WALK IN thepaddock.page`, in black on the white marble floor. The sign comes on first, then the lamps, once; after that one light laps the edge of the call, and nothing moves for a visitor who asked for less motion. Wide (1000 × 470) from 544px up, tall (500 × 438) below it, where the wide one can't be read, each with a still twin for that visitor. One picture inside one link |
| Strip | `what do you actually own on a project?` typed letter by letter through a soft-edged mask; `ROUTE → RETRIEVE → STREAM → RENDER`; the answer streams the same way and ends on the interface. Every line on one shared clock. The exchange holds, every line fades together at 11.8s, and it reloads. 14s cycle |
| Identity | `ALI TAMIMI`, a full-width rule fading right, `AI Solutions Engineer`, `Full-stack engineer specialising in UI/UX and frontend architecture.`, `9XAI Fellow · Al Hussein Technical University`. No location pill, no mark |
| WHAT I DO | AI → UI/UX → FRONTEND → FULL STACK, four rings, every label in ink, copy rewritten from the repos |
| STACK | `INTERFACE`: TypeScript, React, Next.js, Tailwind, shadcn/ui, Radix, Framer Motion, Vite. `SYSTEMS`: Python, FastAPI, Ollama, PostgreSQL, Redis, Docker, Prometheus, Node.js. Both labels in the brand. Figma is out until a repo evidences it |
| SELECTED WORK | Ali's own projects, the ones his portfolio shows (his call, 2026-12-26). Khayarak and The Verdict, then The Armory and Guess the Prompt, as a two column grid, each cycling three screens above the text with its landing page first where it has one (the game its title screen, the Armory its door), two cards changing at a time, and the type flush with the image's left edge. The screens are the portfolio's own; the people and shops on them are made up. The Paddock, the portfolio itself, spans both columns beneath: its words in the first, its address in the second |
| ARCHITECTURE | The request path `UI → GATEWAY → RETRIEVAL → MODEL` with the beam and the return lane; a `PLATFORM` row (PostgreSQL, Redis, Docker, Prometheus); an `INTERFACE LAYER` row (stream client, application state, components, render), still |
| THIS YEAR | contributions, longest daily streak, active days; the language bar from every repository Ali owns, drawn in once on load; the day it was counted is in `tools/langs.json`, not on the card. No sparkline |
| Footer | None. Contact lives in the links row under the card |
| Look | Since 2026-11-24, Eclipse, picked from five looks built side by side: the helmet avatar's neutrals (near-black, off-white, no hue), three halos like the avatar's ring, each with an arc of light, a spark at its head and a faint counter-arc travelling round it, the halos breathing together, ring bullets, a ring of light lapping the stack, and the name's shine once per strip cycle, after the answer lands. One dark card in both of GitHub's modes, Ali's call: the light version needed more darkness. The snake and the link buttons in greys |
| Links row | Portfolio, LinkedIn, Email, X, How it's built |

Cut along the way, and why: the credentials strip (duplicated the UI/UX row),
the sparkline (duplicated the graph beside it), role lines (unverifiable), the
footer (Ali's call), the Arabic wordmark and the AT monogram (Ali's call), the
travelling dot on the interface layer (looked wrong), scroll-off and the three
alternative terminal endings (Ali's call: v5's fade stays).

---

## Two constraints

**Animation ceiling.** `verify.py` fails above 35 indefinitely repeating
animations; the card ships at 35, the ceiling itself (one for the stack's spotlight, four for the two shared clocks that cycle every project's screens, three for the halos' arcs and one that makes all three halos breathe). Anything new needs a cut first; the Arabic stream needs roughly three.

**Height.** 1000 × 2404, 19 more than before the portfolio's address took the wide place. Every addition from here is paid for by a cut.

**The banner's picture** is one file, `assets/room.jpg` (1738 × 895), and
`python3 tools/room.py <picture>` replaces it: give it the portfolio's first
view, straight on, 2400 × 1260, without the page's bar. It cuts the picture,
draws the banners and raises their `?v=`. A banner stays under 400 KB.

**Whose work.** `verify.py` fails when the card, its description or
`assets/shots` shows a project that isn't in its list, or when a name that was
taken off the profile stands anywhere in the repository.

---

## Phase 0 — Port

The approved card moves from the preview into the repository.

| Item | Note |
|------|------|
| `tools/build.py` | The preview build, with the preview-only switches removed |
| `tools/logos.py` | Four new marks; Ollama's real hex; the two groups |
| Thumbnails | Optional: `assets/shots/<project>.jpg`, and `-2`, `-3` after it, are embedded when present, and the row renders as text when they are not. Nothing placeholder goes live |
| `tools/stats.py` | Adds the longest streak, from the same public calendar, no secret |
| `tools/langs.py` | Run locally with `gh`; writes `tools/langs.json`, committed. The Actions token cannot read the private repositories where the work lives, and the figures move slowly enough that a hand refresh is the right trade |
| README | Alt text for the new card; the X button; three lines of indexable text |
| Docs | This file |

## Phase 1 — Free wins

| Item | Owner |
|------|-------|
| Bio that names frontend and UI/UX, three drafts in `docs/ACCOUNT-SETTINGS.md` | Ali pastes |
| Sidebar, in `docs/ACCOUNT-SETTINGS.md`: the website, LinkedIn, the location, Available for hire | Ali |
| Pin this repository | Ali |
| `verify.py` finds Chrome on Linux; `card.yml` runs the gate before it commits. Until this lands the nightly job pushes an unverified card | Claude |

## Phase 2 — Evidence

| Item | Note |
|------|------|
| Screenshots of every project in `assets/shots/` | Done: 800 × 500 each, none over 63 KB |
| Mobile card selected by `<picture media="(max-width: 543px)">` | GitHub's Markdown keeps the width query, as the banner uses it; the card itself still has one drawing |

## Phase 3 — Arabic stream

Streams the answer in Arabic after the English. It changes the strip Ali just
approved, so it gets a preview and a yes before it lands. ~3 loops.

## Phase 4 — Tooling

| Item |
|------|
| Stale stats visible on the card when `stats.py` fails silently |
| Guard `card.yml` and `snake.yml` against racing |
| Snapshot test on `build.py`, so a refactor cannot move the layout unseen |

## Phase 5 — Sweep and PR

The gate over everything together; then the PR, when Ali says.

## Phase 6 — Portfolio site

Built, in a repository of its own: The Paddock, a 3D room made with Three.js,
TypeScript, Vite and Blender, at https://thepaddock.page. The banner and the
first link button lead to it, and the profile's website field once Ali sets it
(`docs/ACCOUNT-SETTINGS.md`). Still open here:
sanitised public case-study repositories for the pins.
