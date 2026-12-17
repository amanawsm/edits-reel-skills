#!/usr/bin/env python3
"""Add a lesson to reel-editing/LESSONS.md (newest first). Same area+title replaces the old entry."""
import argparse, datetime, os, re
p = argparse.ArgumentParser()
for f in ("area", "title", "problem", "cause", "rule"):
    p.add_argument("--" + f, required=f in ("area", "title", "rule"), default="")
p.add_argument("--date", default=datetime.date.today().isoformat())
a = p.parse_args()
here = os.path.dirname(os.path.realpath(__file__))
path = os.path.join(here, "..", "..", "reel-editing", "LESSONS.md")
s = open(path, encoding="utf-8").read()
start, end = "<!-- lessons:start -->", "<!-- lessons:end -->"
head, body = s.split(start); body, tail = body.split(end)
entries = [e for e in re.split(r"\n(?=### )", body.strip()) if e.strip()]
key = f"· {a.area} · {a.title}".lower()
kept = [e for e in entries if key not in e.splitlines()[0].lower()]
replaced = len(kept) != len(entries)
new = f"### {a.date} · {a.area} · {a.title}\n"
if a.problem: new += f"**Problem:** {a.problem}\n"
if a.cause: new += f"**Cause:** {a.cause}\n"
new += f"**Rule:** {a.rule}"
body = "\n\n".join([new] + kept)
open(path, "w", encoding="utf-8").write(f"{head}{start}\n\n{body}\n\n{end}{tail}")
print(("updated" if replaced else "added"), "lesson:", a.title)
