"""Pro editor pass on an Edits project: skin-safe colour, pause/filler/repeat cuts with punch-ins,
voice levelling + Voice Enhance, clean text overlays, 3-4 word captions.

  python3 pro_edit.py <key> [--no-cuts] [--finish]
  REEL_CFG=path/to/reels.json (default: reels.json next to this file), e.g.
  {"7": {"project": "<Edits project id>", "lang": "hi", "texts": [
      {"id": "<text id>", "kind": "hook", "text": "line one\nline two", "size": 46},
      {"id": "<text id>", "kind": "tag",  "text": "📍 Place, Town"}]}}
--finish skips colour/cuts/voice and only cleans slivers, restores missing titles and does captions.
"""
import json, subprocess, sys, os, time, re
D = os.path.dirname(os.path.abspath(__file__))

def ed(tool, args=None, ok_fail=False):
    r = subprocess.run([sys.executable, os.path.join(D, 'edits_bridge.py'), tool, json.dumps(args or {})], capture_output=True, text=True)
    if r.returncode and not ok_fail:
        print('FAIL', tool, json.dumps(args, ensure_ascii=False)[:200], r.stdout[-300:]); raise SystemExit(1)
    out = r.stdout.strip()
    try: return json.loads(out)
    except Exception: return {'raw': out}

CFG = json.load(open(os.environ.get('REEL_CFG', os.path.join(D, '..', 'reels.json'))))[sys.argv[1]]
NO_CUTS = '--no-cuts' in sys.argv
FILLERS = {'अं', 'उम', 'उम्म', 'हम्म', 'अम्म', 'um', 'uh', 'umm', 'hmm', 'ah', 'अह', 'एं', 'ऊं', 'hm'}
PAD = 0.08
MIN_CUT = 0.15
log = []

def vclips():
    els = ed('elements')['elements']
    return sorted([e for e in els if e.get('content') == 'video' and e.get('trackType') == 'video'], key=lambda e: e['startTime'])

def norm(w): return re.sub(r'[^\wऀ-ॿ]', '', (w or '')).lower()

ed('openProject', {'id': CFG['project']}); time.sleep(4)
FINISH = '--finish' in sys.argv

# 1. skin-safe colour on every clip
for c in ([] if FINISH else vclips()):
    ed('setColorGrade', {'id': c['id'], 'temperature': 0})
    ed('setHSL', {'id': c['id'], 'band': 'orange', 'saturation': -0.3, 'luminance': 0.3})
    ed('setHSL', {'id': c['id'], 'band': 'red', 'saturation': -0.1, 'luminance': 0.1})
print('colour: skin fix on', len(vclips()), 'clips')

# 2. talking clips: level the voice, then cut pauses / fillers / repeats (last clip first)
talking = [] if FINISH else [c for c in vclips() if (c.get('volume') or 0) >= 0.99]
removed_total = 0.0
for c in sorted(talking, key=lambda c: -c['startTime']):
    ed('processAudio', {'id': c['id'], 'chain': json.dumps([{"type": "highpass", "hz": 80}, {"type": "normalize", "lufs": -16}]), 'mode': 'replace'})
    if NO_CUTS: continue
    cur = [x for x in vclips() if abs(x['startTime'] - c['startTime']) < 0.05][0]
    s0, e0 = cur['startTime'], cur['endTime']
    ranges = []
    pz = ed('findPauses', {'id': cur['id'], 'minDuration': 0.3}).get('pauses', [])
    for p in pz:
        a, b = max(p['start'], s0) + PAD, min(p['end'], e0) - PAD
        if p['start'] <= s0 + 0.05: a = s0 + 0.02       # leading silence: keep a hair
        if p['end'] >= e0 - 0.05: b = e0 - 0.02          # trailing silence
        if b - a >= MIN_CUT: ranges.append((a, b, 'pause'))
    tr = ed('transcribeClip', {'id': cur['id'], 'language': CFG.get('lang', 'hi')})
    ws = [w for w in tr.get('words', []) if w.get('end', 0) > w.get('start', 0)]
    for i, w in enumerate(ws):
        t = norm(w.get('text') or w.get('word'))
        if t in FILLERS: ranges.append((w['start'] - 0.02, w['end'] + 0.02, 'filler:' + t))
        if i + 1 < len(ws) and t and t == norm(ws[i + 1].get('text') or ws[i + 1].get('word')) and ws[i + 1]['start'] - w['end'] < 0.6:
            ranges.append((w['start'] - 0.03, ws[i + 1]['start'] - 0.03, 'repeat:' + t))
        if i + 3 < len(ws):
            b1 = [norm(ws[i + k].get('text') or ws[i + k].get('word')) for k in range(4)]
            if b1[0] and b1[0] == b1[2] and b1[1] == b1[3]:
                ranges.append((w['start'] - 0.03, ws[i + 2]['start'] - 0.03, 'restart:' + b1[0] + ' ' + b1[1]))
    ranges = sorted([(max(a, s0 + 0.01), min(b, e0 - 0.01), k) for a, b, k in ranges if b > a])
    merged = []
    for a, b, k in ranges:
        if merged and a <= merged[-1][1] + 0.05: merged[-1] = (merged[-1][0], max(b, merged[-1][1]), merged[-1][2] + '+' + k)
        else: merged.append((a, b, k))
    for a, b, k in sorted(merged, key=lambda r: -r[0]):
        if b - a < MIN_CUT: continue
        host = [x for x in vclips() if x['startTime'] <= (a + b) / 2 < x['endTime']][0]
        r = ed('splitAt', {'id': host['id'], 'times': [round(a, 3), round(b, 3)]})
        mid = [p for p in r.get('pieces', []) if abs(p['start'] - a) < 0.04 and p['end'] - p['start'] < (b - a) + 0.05]
        if not mid: print('  skip (no middle piece)', a, b, k); continue
        ed('selectById', {'id': mid[0]['id']}); ed('delete')
        removed_total += b - a
        log.append(f'cut {a:.2f}-{b:.2f}s ({b-a:.2f}s) {k}')
print('\n'.join(log)); print(f'removed {removed_total:.2f}s')

# 2b. remove slivers left by cuts
for x in vclips():
    if x['endTime'] - x['startTime'] < 0.06:
        ed('selectById', {'id': x['id']}); ed('delete', ok_fail=True); print('removed sliver', x['id'][:8])
# 3. voice enhance + punch-in on talking pieces
clips = vclips(); tk = [x for x in clips if (x.get('volume') or 0) >= 0.99]
prev_end, flip = None, False
for x in ([] if FINISH else tk):
    ed('openVolumePanel', {'id': x['id']}); ed('selectVolumeTab', {'tab': 'voiceEnhance'})
    ed('setVoiceEnhance', {'reduceNoise': 0.6, 'enhanceVoice': 0.5}); ed('dismissVolumePanel', ok_fail=True)
    same_shot = prev_end is not None and abs(x['startTime'] - prev_end) < 0.02 and x.get('aliasId') == prev_alias
    flip = (not flip) if same_shot else False
    base = ed('getTransform', {'id': x['id']}).get('scale', 1) or 1
    if flip: ed('setTransform', {'id': x['id'], 'scale': round(base * 1.08, 4)})
    prev_end, prev_alias = x['endTime'], x.get('aliasId')
print('voice enhance on', len(tk), 'talking pieces')

# 4. music end fade again (ripple shortens the song)
for e in ed('elements')['elements']:
    if e.get('content') == 'music': ed('setFade', {'id': e['id'], 'fadeIn': 0.3, 'fadeOut': 2})

# 5. text overlays
YEL, DARK = '#FFD21FFF', '#1A1A1A'
for t in CFG['texts']:
    r = ed('editText', {'id': t['id'], 'text': t['text']}, ok_fail=True)
    if not r.get('ok'):
        ed('seek', {'seconds': t.get('at', 0)}, ok_fail=True)
        r = ed('addText', {'text': t['text'], 'atSeconds': t.get('at', 0), 'duration': t.get('dur', 3)})
        t['id'] = r.get('id') or r.get('elementId') or [e['id'] for e in ed('elements')['elements'] if e.get('content') == 'text' and e.get('text') == t['text']][0]
        print('re-added text', repr(t['text']), t['id'][:8])
    ed('setTextFont', {'id': t['id'], 'family': 'Baloo Bhaijaan'})
    ed('setTextAnimation', {'id': t['id'], 'animation': 'none'}, ok_fail=True)
    if t['kind'] == 'tag':
        ed('setTextStyle', {'id': t['id'], 'color': '#FFFFFF', 'size': 26, 'bold': True, 'boxWidth': 0.95})
        ed('setEmphasis', {'id': t['id'], 'style': 'backgroundPill', 'color': '#000000A6'})
        ed('setTextPosition', {'id': t['id'], 'x': 0.5, 'y': 0.1})
    else:
        ed('setTextStyle', {'id': t['id'], 'color': DARK, 'size': t.get('size', 46), 'bold': True, 'boxWidth': 1.2})
        ed('setEmphasis', {'id': t['id'], 'style': 'backgroundPill', 'color': YEL})
    if 'pos' in t: ed('setTextPosition', {'id': t['id'], 'x': t['pos'][0], 'y': t['pos'][1]})
print('restyled', len(CFG['texts']), 'text overlays')

# 6. captions: short chunks, clean style
def caps(): return ed('captions').get('captions', [])
words = []
for x in tk:
    if x['endTime'] - x['startTime'] < 0.5: continue
    words += [w for w in ed('transcribeClip', {'id': x['id'], 'language': CFG.get('lang', 'hi')}, ok_fail=True).get('words', [])]
words.sort(key=lambda w: w['start'])
for cpt in list(caps()):
    toks = len(cpt.get('tokens', [])) or len(cpt['text'].split())
    if toks <= 4: continue
    inside = [w for w in words if cpt['startTime'] - 0.05 <= w['start'] < cpt['endTime']]
    cuts, cid = [], cpt['id']
    for k in range(3, len(inside) - 1, 3 if toks <= 7 else 4):
        cuts.append((inside[k - 1]['end'] + inside[k]['start']) / 2)
    for tm in cuts:
        r = ed('splitCaption', {'id': cid, 'time': round(tm, 3)}, ok_fail=True)
        ids = r.get('ids') or r.get('newIds') or []
        if len(ids) == 2: cid = ids[1]
for f in CFG.get('caption_fixes', []):
    for cpt in caps():
        if f[0] in cpt['text']: ed('editCaption', {'id': cpt['id'], 'text': cpt['text'].replace(f[0], f[1])})
ed('setCaptionStyle', {'style': 'Word Highlight 2'})
for cpt in caps():
    ed('setTextFont', {'id': cpt['id'], 'family': 'Baloo Bhaijaan'})
    ed('setTextPosition', {'id': cpt['id'], 'x': 0.5, 'y': CFG.get('cap_y', 0.68)})
    ed('setTextStyle', {'id': cpt['id'], 'size': 108})
ed('setCaptionHighlightColor', {'color': '#FFD21F'})
print('captions:', len(caps()), 'chunks')
ed('saveProject')
print('saved')
