---
name: reel-learn
description: Make the reel-editing skill smarter after every edit. Use at the end of every Edits reel edit, whenever the user corrects or complains about an edit ("why didn't you…", "this looks…", "next time…"), when an Edits tool behaves unexpectedly or a workaround was needed, or when the user says "remember this", "learn this" or "add this to the skill". Records the lesson in LESSONS.md, folds lasting rules into reel-editing/SKILL.md, scans for secrets and pushes to the GitHub repo.
---

# reel-learn: never make the same editing mistake twice

The `reel-editing` skill lives in a git repo (this folder's parent). Every lesson goes into it, so the next edit starts smarter, on this machine and for anyone using the public repo.

## When to run

- At the end of every reel edit, even when nothing went wrong (then just check: did anything surprise you?).
- Right after the user gives feedback on an edit: a correction, a complaint, a new taste rule.
- When an Edits tool failed, did nothing, needed a workaround, or you found its real parameter range.

## Steps

1. **Write the lesson.** One lesson per problem, in plain words:
   - **area**: cut, audio, colour, text, captions, music, export, tools or workflow.
   - **title**: short, what went wrong.
   - **Problem**: what the user saw or what failed (numbers if you measured them).
   - **Cause**: the root cause, not the symptom.
   - **Rule**: what to do from now on, specific enough to follow without thinking (tool names and values).
2. **Log it** (dedupes by title and puts it at the top):
   ```bash
   python3 scripts/log_lesson.py --area audio --title "Ducking did nothing" \
     --problem "..." --cause "..." --rule "..."
   ```
3. **Fold lasting rules into `reel-editing/SKILL.md`.** If the rule changes how a step is done, edit that step directly (replace the old instruction; don't leave two that contradict). Keep SKILL.md a clean playbook; LESSONS.md keeps the history.
   - Taste rules (how the user likes things to look or sound) also go in `reel-editing/PROFILE.md`.
   - If a script in `reel-editing/scripts/` caused or can prevent the problem, fix the script too.
4. **Publish.** Scan for secrets, commit and push:
   ```bash
   bash scripts/publish.sh "lesson: ducking did nothing"
   ```
   It refuses to commit if it finds tokens, keys, emails or personal paths, and only touches this repo.
5. **Tell the user in one line** what was learned and that the skill on GitHub is updated.

## Rules

- Never put secrets, auth headers, project ids, personal paths or email addresses in the repo. `reels.json` (per-reel ids) is git-ignored; keep it that way.
- Write lessons for any future editor (human or AI), not as a diary: no "I", no blame.
- One lesson per problem. If the same problem happens again, update the existing lesson's Rule instead of adding a duplicate.
- Don't record guesses as rules. If unsure, write "Unverified:" in the Rule and confirm it on the next edit.
