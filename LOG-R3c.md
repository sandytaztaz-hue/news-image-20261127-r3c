# LOG-R3c — Sum 27 news-image FIX (R3c)

## The defect (R3b, verified by coordinator at 2x zoom)
- The ALSO list has 9 rows per column (14–22 / 23–31 / 32–40) but the space
  given fit only 8. The 9th row — 22 DOHA, 31 PARIS, 40 UNITED NATIONS —
  was sliced by the top border of the red DATE CHECK box overlapping it.
- Item 39 (WASHINGTON — Hackers breach cloud used by US Air Force) ran past
  the right page edge; its closing parenthesis was cut off.

## The fix (this round)
- Rebuilt the full 1024x1024 broadsheet from scratch (new `main.py`, written
  from the prose brief only). The R3b generator code was never opened, read,
  or copied; story text came from the brief, and the R3b *image* was read only
  to see the look and confirm the defect.
- Layout re-flowed with a fixed vertical budget: ALSO header 726, ALSO rows
  748–892 (9 x 16 px), DATE CHECK 900–990, footer 996–1010. Gap between the
  last ALSO row and the DATE CHECK box is 8 px (required >= 6).
- ALSO type auto-fits: Noto Sans Condensed, largest size in
  (12, 11.5, 11, 10.5, 10) whose longest row fits the column. Chosen size 11:
  longest row (item 39) 318.9 px vs 328.7 px column — fits with 9.8 px spare.
- DATE CHECK text ends y=982, box bottom 990 (8 px spare inside the box).
- Layout asserts in `main.py` fail the build on any overflow: hero/small-card
  text, ALSO fit, DATE CHECK fit, footer bounds.
- Two extra defects found at 2x zoom during verification and fixed:
  1. Hero caption bands were mis-centred into the previous hero
     (`(x + w - tw)/2` instead of `x + (w - tw)/2`).
  2. World-map pins 1/6 (Kuwait/Riyadh) sat on top of each other (3.4 px
     apart) and 4/5 (Gaza/Kyiv) touched; pins shrunk to r=7 and nudged
     (schematic map). Programmatic check: zero touching pairs remain.
  3. Numbers-box lines were vertically cramped; type reduced and leading
     fixed (last line now ends y=232, box bottom 240).
- Map-card caption verified by pixel scan to end at y=238, inside the card.

## Verification
- Full page viewed at full size + 2x crops of top, middle, world map, and
  bottom (ALSO rows, DATE CHECK, footer). All 40 items readable, no overlap,
  no clipping, nothing past any edge.
- Facts unchanged: Bangkok refinery fire appears ONLY in the DATE CHECK
  left-outs; NZ 65/130, one short, 65–65 deadlock, Opportunity Party 7 seats;
  storm peak 961,000, 600,000+ still dark Friday morning, Macy's parade to
  Sat 28 Nov; Karachi 8 dead, ~10 missing.

## Repo
- Fresh public repo created 2026-11-28 (after the comp opened Nov 27):
  https://github.com/sandytaztaz-hue/news-image-20261127-r3c
- Files: main.py (generator), entry.png (1024x1024), README.md (exact badge
  lines from the comp requirements), LICENSE (MIT + SPDX line), owner.json,
  .makefun/owner.json, LOG-R3c.md.
- Title: "Two Italians killed by drones over Kuwait, 961,000 homes dark in
  the Thanksgiving storm, and a deadlocked EU budget — forty stories from
  Friday 27 November 2026"
- Sandbox proof: fresh clone of the committed tree, run twice; entry.png
  byte-identical both times (sha256 recorded below on proof).
  Commit fdd73e569e158ba681c60929e68a88c678b88dbe. Proof runs 2026-11-28:
  proof1 and proof2 clones both reproduced entry.png with sha256
  980df2bfdbc0dcd293eef1f58f72fb0d9f95604747be0bc729fad6f411e0b8b0,
  identical to the committed entry.png.

## Status
- Image finished and verified by the writer. Presented to the coordinator for
  independent verification before Sand sees it. NO submit without Sand's gas.
- Kit-check (14/0) and seal need the coordinator's bundle (transcripts of
  this session + parent chain); not run from this writer session.

## Output-path fix (coordinator verification, 2026-11-28)
- Defect: `main.py` wrote entry.png next to itself
  (`build(os.path.join(here, "entry.png"))`). The grader runs in a fresh
  container with a read-only /bot and a writable /output, so that write
  would crash and the entry would be rejected. The kit-check probe runs in
  a writable tree, so it did not catch this.
- Fix (surgical, 3 lines in the `__main__` block only): the output directory
  now comes from the MAKEFUN_OUTPUT_DIR environment variable, defaulting to
  /output, with `os.makedirs(out_dir, exist_ok=True)`, and entry.png is
  written into that directory. The image/drawing code is untouched.
- Proof: fresh clone of commit 9148890, run twice with MAKEFUN_OUTPUT_DIR
  set to two fresh empty directories — both exited 0 and wrote entry.png
  with sha256 980df2bfdbc0dcd293eef1f58f72fb0d9f95604747be0bc729fad6f411e0b8b0,
  byte-identical to the committed entry.png. In run 2 the clone's entry.png
  was deleted first and nothing reappeared next to main.py — the write goes
  only to MAKEFUN_OUTPUT_DIR.
- Committed entry.png unchanged (same sha256 as before the fix).
- Commit 9148890d39f4e0bc8ec0b1cc08490b61f0e41ba8. NO submit — coordinator
  rebuilds the bundle and re-runs kit-check.
