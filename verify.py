"""Independent checker for the 29 November 2026 edition.

Reads sources.json and entry.png and verifies the edition contract
without importing render.py, so a bug in the renderer cannot hide
behind its own audit.

Usage:
    python3 verify.py            # exit 0 when everything passes
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    failures = []

    def check(ok, msg):
        print(("PASS " if ok else "FAIL ") + msg)
        if not ok:
            failures.append(msg)

    with open(os.path.join(HERE, "sources.json"),
              encoding="utf-8") as fh:
        data = json.load(fh)

    stories = data["stories"]
    check(len(stories) == 36, "36 stories")
    check([s["id"] for s in stories] == list(range(1, 37)),
          "ids 1..36 in order")
    check(sum(1 for s in stories if s["tier"] == 1) == 3,
          "3 features")
    check(sum(1 for s in stories if s["tier"] == 2) == 10,
          "10 grid items")
    check(sum(1 for s in stories if s["tier"] == 3) == 23,
          "23 briefs")
    certs = {s["certainty"] for s in stories}
    check(certs == {"CONFIRMED", "OFFICIAL", "REPORTED", "CLAIM"},
          "four certainty labels present")
    check(all(s.get("headline") and s.get("summary") and s.get("utc")
              and s.get("region") and s.get("country")
              and len(s.get("outlets", [])) >= 2
              for s in stories),
          "every story has headline, summary, utc, region, country, "
          "2+ outlets")
    check(all(len(s.get("urls", [])) >= 1 for s in stories),
          "every story has at least one source url")
    check(all(s["id"] <= 13 and s.get("lon") is not None
              and s.get("lat") is not None
              for s in stories if s["id"] <= 13),
          "pins 1-13 carry coordinates")
    check(all(s.get("scene") and s.get("scene") != "none"
              and s.get("scene_data")
              for s in stories if s["id"] <= 13),
          "every pinned story has a scene with data")
    check(5 <= len(data["numbers"]) <= 7, "5-7 day-in-numbers items")
    check(5 <= len(data["utc"]) <= 8, "5-8 UTC stamps")
    check(len(data["markets"]["tickers"]) == 8, "8 market tickers")
    check(all("27 Nov" in t["date"] or "29 Nov" in t["date"]
              for t in data["markets"]["tickers"]),
          "every ticker is dated 27 or 29 Nov")
    check(sum(r["count"] for r in data["regions"]) == 36,
          "region counts add to 36")
    check(len(data["date_check"]["excluded"]) >= 1,
          "date check names exclusions")

    png = os.path.join(HERE, "entry.png")
    check(os.path.exists(png), "entry.png exists")
    if os.path.exists(png):
        with open(png, "rb") as fh:
            head = fh.read(33)
        check(head[:8] == b"\x89PNG\r\n\x1a\n", "entry.png is a PNG")
        w = int.from_bytes(head[16:20], "big")
        h = int.from_bytes(head[20:24], "big")
        check((w, h) == (1024, 1024),
              "entry.png is 1024x1024 (got %dx%d)" % (w, h))

    for name in ("render.py", "main.py", "README.md", "SOURCES.md",
                 "DESIGN.md", "OUTLETS.md", "TIMELINE.md",
                 "GAZETTEER.md", "BUILDLOG.md", "EDITION.md",
                 "DOSSIER.md", "PRESS.md"):
        check(os.path.exists(os.path.join(HERE, name)),
              "%s exists" % name)
    check(os.path.exists(os.path.join(HERE, ".makefun", "owner.json")),
          ".makefun/owner.json exists")
    if os.path.exists(os.path.join(HERE, ".makefun", "owner.json")):
        with open(os.path.join(HERE, ".makefun", "owner.json"),
                  encoding="utf-8") as fh:
            owner = json.load(fh)
        check(owner.get("wallet")
              == "ASk3KK8zuSouwb5xZrDvjLeNbZbFpE1tKAmYhZGbxPmx",
              "owner.json carries the entry wallet")

    print("verify: %d failure(s)" % len(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
