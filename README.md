<div align="center">

<img src="assets/banner.svg" alt="Edits Reel Skills: pro reel editing for AI agents in the Edits app, that learns from every edit" width="100%"/>

# 🎬 Edits Reel Skills

**Turn an AI agent into a pro reel editor inside the Edits app, and make it a little better after every edit.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/Skills-2-FFD21F.svg)](#-skill-catalog)
[![Lessons](https://img.shields.io/badge/Lessons%20learned-12-22C55E.svg)](skills/reel-editing/LESSONS.md)
[![Works with](https://img.shields.io/badge/Works%20with-Claude%20Code%20%7C%20Antigravity%20%7C%20Codex%20%7C%20OpenCode-7C3AED.svg)](#-install)
[![Made for](https://img.shields.io/badge/Made%20for-Hindi%20travel%20reels-FF7A1A.svg)](#-who-made-this)

[Install](#-install) · [Skill catalog](#-skill-catalog) · [What a pro edit means](#-what-a-pro-edit-means) · [Self-improving loop](#-the-self-improving-loop) · [Lessons](skills/reel-editing/LESSONS.md)

</div>

---

## Why?

AI agents can drive Meta's **Edits** app through its MCP server, but left alone they edit like beginners: dead air left in, music either drowning the voice or missing, orange skin, titles falling off the screen. And they repeat the same mistakes next week.

**Edits Reel Skills** fixes both:

- ✂️ **Edits like a pro.** Word-level cuts, clean voice, music that ducks under speech, bright natural colour and tidy captions, with the exact tool calls and values that work.
- 🧠 **Never repeats a mistake.** Every problem becomes a dated lesson in [`LESSONS.md`](skills/reel-editing/LESSONS.md), and lasting rules are folded straight into the playbook.
- 🔒 **Safe to share.** A secret scan blocks tokens, keys, emails and personal paths before every commit.

---

## 📦 Install

```bash
git clone https://github.com/amanawsm/edits-reel-skills.git
cd edits-reel-skills

./install.sh claude                    # all projects   -> ~/.claude/skills
./install.sh project ~/path/to/project # one project    -> <project>/.claude/skills
./install.sh antigravity               # or codex / opencode
```

Skills are **linked**, not copied, so lessons your agent learns land back in this repo, ready to commit. Add `--copy` for a plain copy.

**Needs:** the Edits app (Mac) with its MCP server on, `python3`, and `ffmpeg` for loudness checks.

---

## 🧰 Skill catalog

| Skill | What it does | Use it when |
| :--- | :--- | :--- |
| 🎬 **[`reel-editing`](skills/reel-editing/SKILL.md)** | A 15-step pro edit in Edits: look, cut, hook, music, beat, speed, transitions, effects, colour, sound, captions, ending, review, export. Includes the full [effects catalog](skills/reel-editing/catalog.md) and helper scripts. | "Edit this reel", "cut the silences", "fix the colour", "add ducking" |
| 🧠 **[`reel-learn`](skills/reel-learn/SKILL.md)** | Turns every correction, failure and workaround into a lesson, updates the playbook, scans for secrets and pushes to GitHub. | After every edit, and whenever you say "why didn't you…" or "remember this" |

### Helper scripts

| Script | Job |
| :--- | :--- |
| [`edits_bridge.py`](skills/reel-editing/scripts/edits_bridge.py) | Call any Edits MCP tool from the shell when the agent session hasn't loaded them. |
| [`pro_edit.py`](skills/reel-editing/scripts/pro_edit.py) | One-shot pro pass: skin fix, pause/filler/repeat cuts, punch-ins, voice clean-up, titles, 3-4 word captions. |
| [`export_mix.py`](skills/reel-editing/scripts/export_mix.py) | Hand-made music ducking + Instagram and YouTube exports, with loudness printed. |
| [`loudness_report.sh`](skills/reel-editing/scripts/loudness_report.sh) | Integrated LUFS, true peak and a second-by-second loudness curve. |
| [`log_lesson.py`](skills/reel-learn/scripts/log_lesson.py) | Add or update a lesson (deduped, newest first). |
| [`publish.sh`](skills/reel-learn/scripts/publish.sh) | Secret scan, commit, push. |

---

## ✨ What a pro edit means

| | Beginner AI edit | With these skills |
| :--- | :--- | :--- |
| **Cut** | Trims clip ends only | Word-level: pauses > 0.3 s, fillers (अं, उम्म, um), repeats and false starts removed; 1.08x punch-in hides jump cuts |
| **Voice** | Raw | High-pass 80 Hz, normalised to -16 LUFS, Edits Voice Enhance (noise 0.6, voice 0.5) |
| **Music** | Same volume all the way, or `setDucking` that does nothing | Split at talking edges: 0.35 under speech, up on B-roll, checked second by second |
| **Loudness** | Clipping above 0 dBFS | -14 to -16 LUFS, true peak below -1 dBFS |
| **Colour** | Cinematic or warm filter, orange skin | Bright and natural: shadows lift the face, temperature 0, skin-only HSL fix |
| **Text** | Random presets, overflowing titles | One font, 3-4 word highlighted captions, two-line titles on a yellow pill, one-line location tag |
| **Check** | "Done!" | Frame strip of the exported file + loudness curve before it's called finished |

Real numbers from the first four reels edited this way (Dec 2026): up to **5 s of dead air** cut per 40 s reel, peaks brought from **+1.0 dBFS to below -1 dBFS**, music-only sections lifted from **-27 LUFS to about -16 LUFS**.

---

## 🔁 The self-improving loop

```mermaid
flowchart TD
    A[Read LESSONS.md] --> B[Edit in Edits<br/>reel-editing]
    B --> C[Check frames<br/>+ loudness]
    C --> D{Feedback, failure<br/>or workaround?}
    D -- yes --> E[reel-learn:<br/>log lesson]
    E --> F[Fold rule into<br/>SKILL.md]
    F --> G[Secret scan<br/>+ push]
    G --> A
    D -- no --> H[Export ✅]
```

Each lesson is short and specific:

```markdown
### 2026-12-17 · audio · Volume ducking did nothing in exports
**Problem:** Music-only sections at -27 LUFS, speech at -15.
**Cause:** setDucking had no effect on export; library songs are quiet.
**Rule:** Split the song at talking edges, 0.35 under speech, 1.1 on B-roll.
```

---

## 🎨 Make it yours

Your taste lives in one file: [`PROFILE.md`](skills/reel-editing/PROFILE.md) (font, title colours, caption style, colour look, loudness, folders). Fork, edit it, and the playbook follows. Per-reel settings for `pro_edit.py` go in a git-ignored `reels.json` (see [`reels.example.json`](skills/reel-editing/reels.example.json)).

---

## 🔒 Privacy and safety

- The Edits auth header is read at run time from `EDITS_MCP_TOKEN` or your agent's MCP config. It is never written to the repo.
- `.githooks/pre-commit` blocks commits containing tokens, API keys, private keys, email addresses, personal `/Users/...` paths or project ids. `install.sh` turns it on.
- The skills never post anything. Publishing reels stays your call.

---

## 🏔️ Who made this

Built while editing Hindi travel reels for **PahadYatri** (mountains, temples and road trips), with Claude Code driving the Edits app. Every rule here came from a real reel that didn't look right the first time.

Contributions welcome: open an issue with the problem you hit, or a PR that adds a lesson.

## License

[MIT](LICENSE)
