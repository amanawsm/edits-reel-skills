---
name: reel-editing
description: Edit a reel, short or vlog in the Edits app so it looks professional and holds attention. Use whenever the user asks to edit, cut, polish or make a reel/short/video in Edits, add effects, music, SFX, captions, a colour grade or volume ducking. Covers the step order, the exact Edits tool calls and values that work, the full effects catalog and every lesson learned so far (LESSONS.md).
---

# Pro reel editing in Edits

Edit like a professional editor: every second earns its place, the voice is clean, the music sits under it, the skin looks natural and the text is tidy.

- Do the edit inside the Edits app through the `edits` MCP tools. Catalog of effects, filters, transitions, text animations and SFX categories: [catalog.md](catalog.md).
- **Before starting, read [LESSONS.md](LESSONS.md)**: it is the running log of what went wrong before and the fix. After finishing, run the `reel-learn` skill to record anything new.
- The user's own taste (brand, fonts, colours, output folder) is in [PROFILE.md](PROFILE.md) and the project's `CLAUDE.md`. Those override the defaults here.

## If the `edits` tools are not loaded

The Edits app serves MCP on `127.0.0.1:19501`. When its tools don't appear in the session, call them from the shell with the bridge (it reads the auth header at run time; never print it):

```bash
python3 scripts/edits_bridge.py list                      # tool names
python3 scripts/edits_bridge.py list setColorGrade        # one tool's schema
python3 scripts/edits_bridge.py openProject '{"id":"<project id>"}'
python3 scripts/edits_bridge.py captureFrame '{"atSeconds":3,"maxWidth":360}'   # prints IMAGE <path>
```

Wait about 4 s after `openProject` before the next call.

## Order of work (always in this order)

Lock the cut first, decorate last. Text and effects added before the cut is locked get deleted or drift.

1. **Look at the footage.** `clips`, `describeClip`, `detectShots`, `detectSubjects`, `transcribeClip`, `findPauses`. Pick the strongest 1 to 2 seconds for the hook.
2. **Format.** `setAspectRatio` 9:16. `autoReframe` (motion `follow`) on horizontal clips.
3. **Rough cut, word by word (never skip).** For every talking clip (volume 1):
   - `transcribeClip` (word timings in timeline seconds) and `findPauses` (`minDuration` 0.3).
   - Cut: pauses over 0.3 s (keep 0.08 s of air each side), fillers (अं, उम्म, हम्म, um, uh), stutters and repeated words (cut the first copy), false starts (a phrase said twice: keep the last, cleaner take).
   - Never cut inside a word. Merge ranges that touch; skip cuts under 0.15 s.
   - Apply from the **last cut to the first**: `splitAt` `{id, times:[a,b]}`, `selectById` the middle piece, `delete`. Deletes ripple, so captions, text and music stay in sync.
   - After all cuts, delete slivers shorter than 0.06 s (they break `transcribeClip`).
   - Hide jump cuts: a 1.08x punch-in (`setTransform` scale) on every second piece of the same shot.
   - Drop any sentence the viewer could skip. Aim for 15 to 45 s. B-roll shots 1 to 2 s.
   - Script: `scripts/pro_edit.py` does steps 3, 10, 11 (voice) and 12 in one go from a `reels.json` config.
4. **Hook (first 1.5 s).** Open on the most striking visual or line. The hook title must work with the sound off.
5. **Music.** `searchMusic`/`browseMusicCategories`, `previewMusicTrack`, `addSongToComposition`. Match the mood: devotional or soft for temples, upbeat for road trips.
6. **Cut to the beat.** `beatMarkers` + `splitClip`/`trim`. `trimMusicClip` so the song ends on a phrase.
7. **Speed.** `setSpeedCurve` (Montage, Hero, Bullet, Ramp) on drives, walks, drone. `setSpeed` slow-mo for emotional moments.
8. **Transitions, sparingly.** Hard cuts on the beat; transitions only at location changes (Quick pan, Zoom, Flare, Light wipe, Blur, Dissolve).
9. **Effects on 2 to 4 moments only.** Impact: Zoom shake, Pulse zoom, Flash, Push zoom. Openers/closers: Blur fade, Steady in/out. Subject pop: `applySubjectEffect`. Smooth moves: `setTransformKeyframes` + `setKeyframeEasing`.
10. **Colour: bright and natural, not cinematic.**
    - Log footage: `applyLUT` with the camera LUT first. Otherwise `applyFilter` `normal`. No Cinematic, Teal & tangerine, film matte, grain or moody looks.
    - `setColorGrade` per clip. Ranges: exposure -2..2, saturation 0..2, temperature -100..100, everything else -1..1.
      - Dark or backlit face: shadows 0.9, blacks 0.15, brightness 0.1, saturation 1.35, vibrance 0.45, contrast 0.15.
      - Bright daylight: shadows 0.5, blacks 0.05, brightness 0.04, saturation 1.25, vibrance 0.4, contrast 0.12.
      - Shadows and blacks lift the face without blowing out the sky. Lowering highlights, contrast or clarity darkens the face, so don't.
    - **Temperature 0.** Warming the whole frame turns skin orange.
    - **Skin only** with `setHSL` (values -1..1): orange saturation -0.3, luminance +0.3; red saturation -0.1, luminance +0.1. The face brightens and calms; the background keeps its colour.
    - Check with `captureFrame`: face clear and natural, sky not blown.
11. **Sound.**
    - **Voice** on every talking clip: `processAudio` `{id, chain:'[{"type":"highpass","frequency":80},{"type":"normalize","lufs":-16}]', mode:"replace"}`, then Voice Enhance: `openVolumePanel` id, `selectVolumeTab` `voiceEnhance`, `setVoiceEnhance` reduceNoise 0.6 enhanceVoice 0.5, `dismissVolumePanel`. Use -18 LUFS if the export peaks too high.
    - **SFX** (`searchSoundEffects`, `addSoundEffect`): whooshes on transitions, a hit or riser before the reveal, ambience under B-roll (bells, wind, water, crowd).
    - **Ducking, by hand.** `setDucking` does not lower the music in exports, and library songs are quiet (about -25 LUFS at volume 1). So:
      1. `splitAt` the song at the start and end of every talking section.
      2. Music under speech: volume 0.35. Music-only pieces: 1.1 (up to 1.5 for quiet songs).
      3. Mute the B-roll's own sound in the Instagram/Facebook version.
      4. No fade-in on the first piece; 1.5 s fade-out on the last.
      - Script: `scripts/export_mix.py` (env `UNDER`, `OVER`, `BROLL`).
    - **Targets:** -14 to -16 LUFS integrated, true peak below -1 dBFS. Check every export with `scripts/loudness_report.sh file.mp4 --curve`: voice seconds about -15, music clearly under them, music-only seconds not empty (above about -24). If it peaks, lower the B-roll (`BROLL` 0.65) or the voice (-18 LUFS) and export again.
12. **Captions and text (last, after the cut is locked).**
    - One font for everything (see PROFILE.md; Baloo Bhaijaan for Hindi). Never the "Hot take" style presets; they garble Hindi.
    - Captions: `generateCaptions` (`hi` or `en`), delete junk captions from music or crowd noise, fix words with `editCaption`, split anything longer than 4 words into 3 to 4 word chunks (`splitCaption`). Style "Word Highlight 2", size 108 (84 for long romanised lines), `setTextPosition` y 0.68, `setCaptionHighlightColor` #FFD21F.
    - Titles (hook, callout, CTA): dark #1A1A1A, bold, `setEmphasis` backgroundPill #FFD21FFF, `boxWidth` 1.2, size 42 to 50, two balanced lines of at most about 16 characters each, never one word alone on a line.
    - Location tag: one short line ("📍 Place, Town"), white, size 26, pill #000000A6, `boxWidth` 0.95, at x 0.5, y 0.1.
    - Safe area: not in the top 8% or the bottom 20%, never over a face, never two texts in the same spot.
    - After any cut, check every title is still there: overlays anchored to a deleted clip are deleted with it. Re-add with `addText` `{text, atSeconds, duration}`.
13. **Ending.** Strong last shot or a loop to the opening, plus a short CTA.
14. **Review.** `frameSheet`/`captureFrame` on the project, then a frame strip from the exported file (`ffmpeg -vf "fps=1/3,scale=180:320,tile=10x1"`). Check hook, pacing, text fit, faces uncovered, no black or frozen shots.
15. **Export.**
    - `setExportSettings` `{"resolutionType":"HD","aspectRatio":"nineBySixteen","quality":"High","dynamicRange":"SDR","frameRate":30}`.
    - `export` `{path}` into the folder Edits can write (see PROFILE.md), poll `exportStatus` until `state` is `complete` **and** `outputPath` is this file, copy it to the outputs folder, `saveProject`.
    - Two versions when the song is from the Edits library: Instagram/Facebook (with song) and YouTube (song muted, B-roll sound on), because library music is licensed for Meta apps.
    - Tell the user the file names, length, loudness and peak.

## Rules of taste

- Restraint looks professional: one visual style, few effects, each with a reason (a beat, a reveal, a joke, a location change).
- No dead air, no stumbles, clean voice, readable text, natural skin.
- Captions match the spoken words exactly.
- Before export, tell the user in one short list what was done: cuts, voice, music, look, text, length.
