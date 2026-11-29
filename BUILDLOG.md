# BUILDLOG.md — how this entry was built

## 29 November 2026, Asia/Jakarta

- **07:50** — Kit downloaded and verified (11/11 sha256 OK). The
  edition was confirmed open, entry fee none, entries close
  1 December 00:00 UTC, results due 15 December 08:00 UTC.
- **08:00** — First build session started, ran kit init, collected
  research on 36 stories and market prices, then stopped on a
  system security notice before writing any repo file. The local
  repo was initialised (beacon root, drand round 34370304, LICENSE
  MIT) and the research stayed in that session's transcript.
- **08:14** — Rangga approved a fresh build session. The new
  session continued from the initialised repo and did not re-run
  kit init.
- **08:20-08:40** — The research was read back from the first
  session's transcript and re-verified story by story. Two
  corrections landed in this pass:
  - The Cloud One breach was first reported on 27 November, so it
    was removed from the grid and moved to DATE CHECK. The UK DWP
    cyberattack confirmation (Saturday) took its place.
  - The LA quake was confirmed at magnitude 5.0, 9:30 a.m. PT
    Saturday, with a 4.5 aftershock at 11:41 a.m. PT.
- **08:40-09:00** — `sources.json` written in four chunks: 36
  stories, 8 regions, 7 numbers, 7 UTC stamps, 8 market tickers,
  country colours, DATE CHECK exclusions. All headlines and
  summaries paraphrased in the build session's own words.
- **09:00-09:30** — `render.py` written from scratch (986 lines):
  layout engine, twelve scene drawers, the embedded landmass
  dataset, audit and `--report`.
- **09:30** — First test render in /tmp. Audit 26/26 passed.
  Visual check found seven issues (feature summaries overflowing,
  region strip colliding with the markets note, UTC labels cut
  mid-word, grid badges overlapping, Spain's election scene reusing
  Taiwan's bars, HOW SURE cut off, DATE CHECK clipped). All fixed
  with source edits and a real revision of `render.py`.
- **09:45** — Second test render. Full page, crops and the 300px
  thumbnail checked: masthead, numbers, features, grid, map,
  briefs and footer all readable.
- **10:00** — `verify.py` (independent checker) and `main.py`
  (stdlib-only grader entrypoint) written; `main.py` got a real
  second edit (missing-file guard, size in the output line).
- **10:15** — Documentation package written: README, SOURCES,
  DESIGN, OUTLETS, TIMELINE, GAZETTEER, BUILDLOG, EDITION,
  DOSSIER, PRESS, 36 story dossiers, 6 background briefings.
- **10:30** — Real render in the repo, twice, byte-identical
  sha256. Grader contract test in a temp read-only copy and in a
  clean venv without Pillow.
- **10:45** — Test bundle built from this session's transcript;
  kit check passed at the target score.
- **11:00** — Content commit created by hand (Python zlib, on top
  of the LICENSE commit), pushed through the GitHub Git Database
  API; head verified on GitHub. Repo created after the edition
  opened, `.makefun/owner.json` included from the first commit.

## Decisions

- **Cloud One out, DWP in.** A story first reported on 27 November
  does not belong in a 29 November edition, even if it is still
  being talked about. The DWP confirmation is a 29 November story
  because the department said on Saturday that the outage was a
  deliberate attack.
- **Taiwan count from the CEC.** One outlet reported KMT 12 / DPP
  9. The commission's own count says 11 / 10, and the page uses
  the commission.
- **Weekend markets.** Stocks, gold and oil use the Friday 27
  November close, labelled "27 Nov" — never labelled 29 Nov.
  Crypto uses the end of Sunday 29 November UTC.
- **Three features are the most visual stories**, not the most
  procedural: a wedding hit by an airstrike, an election map split
  11-10, a country voting in a snap election.
- **No story-count inflation.** 36 stories, inside the 33-38 band.
