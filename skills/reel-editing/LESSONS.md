# Lessons learned

Every problem met while editing reels in Edits, why it happened and the rule that fixes it. Newest first. Read this before every edit; the `reel-learn` skill adds to it after every edit.

Format: `### YYYY-MM-DD · area · short title`, then **Problem**, **Cause**, **Rule**.

<!-- lessons:start -->

### 2026-12-26 · music · Licensed library song missing from the export
**Problem:** A famous film song played in the project, but the exported file had no audio track at all.
**Cause:** Not known. It happened with one licensed song; ten other licensed songs exported normally the same day, so it is not a rule for all licensed songs.
**Rule:** Before cutting to a song, make a short test export and check it with ffprobe. If the song is missing, pick another one, or add it in Instagram when posting.

### 2026-12-26 · beat · Frame-exact beat montage
**Problem:** `audioLevels` and `audioOnsets` can't read library songs, and their beat markers don't show where the drop is.
**Cause:** Library songs have no readable source file.
**Rule:** Test-export the song under any clip, measure beat length and drop from that file, then `slipClip` the song so the drop falls on a chosen beat. Add clips with `atEnd`, `sourceIn` and `sourceOut = in + length x speed`, then `setSpeed`: the cuts land on exact frames. Transitions don't move the cuts.

### 2026-12-26 · text · Title sizes for Baloo Bhaijaan
**Problem:** A 22 character Hindi line at size 46 with a pill ran off both edges, and two title lines overlapped.
**Cause:** Sizes were guessed.
**Rule:** Up to 36 for 22 characters, 68 for 10 characters, 118 for four digits. Keep about 0.115 of the height between a size 46 line and a size 68 line. Check one frame per text before the export.

### 2026-12-20 · music · YouTube version had no music
**Problem:** Muting the library song for YouTube leaves B-roll sections empty.
**Cause:** Library songs are licensed for Meta apps only.
**Rule:** Add an original or properly licensed music bed as a local audio clip, keep it at volume 0 in the Instagram version, and swap volumes for the YouTube export.

### 2026-12-20 · audio · In-car voice buried in road rumble
**Problem:** In-car clips measured -7 dB mean and looked clipped, but speech was recognisable.
**Cause:** Almost all the energy was cabin rumble under 100 Hz.
**Rule:** For in-car talking use processAudio highpass 150 Hz, normalize to -16 LUFS, then Voice Enhance reduceNoise 0.7. Do not reject the clip on loudness alone.


### 2026-12-20 · text · Scale In text animation leaves titles half transparent
**Problem:** Titles with scaleIn were faded for most of their 2 to 3 seconds and grew past the frame edges.
**Cause:** The animation runs across the whole text duration, not just the entrance.
**Rule:** Use animation none for short titles, or check captureFrame at 25, 50 and 75 percent of the title before export.



### 2026-12-20 · text · B-roll overlay covered captions and tags
**Problem:** A cutaway added with asOverlay over a talking clip hid the caption and location tag.
**Cause:** A new overlay track is placed above all existing text tracks.
**Rule:** After adding an overlay clip, run tracks, then moveToLayer the clip to an overlay track below the text, and move any caption still under it to a higher overlay track. Check with captureFrame.




### 2026-12-17 · audio · Volume ducking did nothing in exports
**Problem:** With `setDucking` (video, 0.22) on, music-only B-roll sections measured about -27 LUFS while speech was about -15. The music sounded missing, not ducked. A test export with ducking off measured exactly the same.
**Cause:** `setDucking` had no effect on the export, and Edits library songs are mixed quietly (about -25 LUFS at volume 1). B-roll clips' own sound was also playing.
**Rule:** Duck by hand: split the song at talking edges, 0.35 under speech, 1.1 to 1.5 on music-only parts, mute B-roll sound in the Instagram version. Verify with `loudness_report.sh --curve`.





### 2026-12-17 · audio · Exports peaked above 0 dBFS
**Problem:** Several exports peaked at 0.0 to +1.0 dBFS (audible distortion on phones).
**Cause:** Loud B-roll sound and voice normalised to -16 LUFS stacking with music.
**Rule:** Always measure true peak after export. Over -1 dBFS: lower B-roll to 0.65, voice to -18 LUFS, or music-only pieces, then export again.





### 2026-12-17 · text · Old-preset text rendered garbled
**Problem:** "Follow PahadYatri" showed in a distorted font after restyling.
**Cause:** The text kept an old caption-style identity that restyling didn't clear.
**Rule:** If a text looks wrong after restyling, delete it and recreate it with `addText`, then set font, style, pill and position.





### 2026-12-17 · text · Title overflowed the frame
**Problem:** "बिहार में / दक्षिण भारत जैसा मंदिर?" ran past both edges at size 44.
**Cause:** One line was much longer than the other.
**Rule:** Two balanced lines of at most about 16 characters each. Check every title with `captureFrame` before export.





### 2026-12-17 · text · Hook title disappeared after cutting
**Problem:** Cutting the leading silence removed the hook title.
**Cause:** Text overlays are anchored to a clip; deleting that clip deletes them.
**Rule:** After the rough cut, list all text elements and re-add any missing ones with `addText {text, atSeconds, duration}`.





### 2026-12-17 · cut · transcribeClip failed with "Invalid duration"
**Problem:** Captions step stopped on one reel.
**Cause:** A 0.01 s sliver left by overlapping cuts.
**Rule:** After cutting, delete pieces under 0.06 s, and skip pieces under 0.5 s when transcribing.





### 2026-12-17 · colour · Skin looked warm and orange
**Problem:** The background looked great but the face was too warm.
**Cause:** Temperature was raised on the whole frame.
**Rule:** Temperature 0. Fix skin only with `setHSL` orange sat -0.3 lum +0.3, red sat -0.1 lum +0.1.





### 2026-12-16 · colour · Face too dark in bright scenes
**Problem:** Negative highlights, contrast and clarity made the face darker.
**Cause:** Faces sit in the highlights/midtones on bright days.
**Rule:** Lift `shadows` (0.5 to 0.9) and `blacks` instead; keep highlights at 0. Bright and natural, never cinematic.





### 2026-12-16 · cut · Reels had dead air, fillers and repeats
**Problem:** Edits looked amateur: pauses, "अं", repeated words left in.
**Cause:** The rough cut only trimmed clip ends.
**Rule:** Word-level rough cut on every talking clip (`transcribeClip` + `findPauses`), cut last to first, 1.08x punch-in on jump cuts.





### 2026-12-16 · captions · Captions too small and too long
**Problem:** Captions were hard to read and showed whole sentences.
**Rule:** 3 to 4 words per caption, size 108, Word Highlight 2, one font (Baloo Bhaijaan for Hindi).





### 2026-12-16 · tools · Edits MCP tools not loaded in the session
**Problem:** The `edits` server wasn't listed even after reconnecting.
**Rule:** Use `scripts/edits_bridge.py` to call the same tools over HTTP. Never print the auth header.





### 2026-12-16 · tools · Small API facts
- `seek` takes `seconds`, not `time`.
- `addText` may clamp `duration` to the timeline end.
- `splitAt` gives the pieces new ids; grade and volume carry over.
- `exportStatus` can report an older export as complete: match `outputPath` to your file.
- Edits can't read or write `~/Documents` (sandbox): import from and export to `~/Movies/Edits Import/`.

### 2026-12-26 · music · Trending song montage
- **Trending (licensed) song on an outside-made montage.** Read `beatMarkers` of the song, take the cut times from markers and half-markers, put the drop on the `highlights` marker, build the picture, then in Edits: `newProject`, import, `addSongToComposition`, `trimMusicClip` a hair shorter, `slipClip` to the start second, `beatMarkers` again. The markers must land on the cuts within 0.02 s. Export and measure the song part of the file. If the beat under the cuts is weak, compare onset strength at small shifts and slip the song (Edits markers can sit off the loud hits).
- **Check number plates at full size.** Contact sheets hide them; crop each shot with a vehicle from the finished file and swap the shot if any digits can be read.

<!-- lessons:end -->
