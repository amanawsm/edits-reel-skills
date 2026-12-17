"""Export an Edits project twice with a hand-made music duck (Edits' setDucking did not lower the music in exports).
  IG/FB version: library song split at talking edges, UNDER volume under speech, OVER volume on B-roll, B-roll audio muted.
  YouTube version: song muted (library music is licensed for Instagram/Facebook only), B-roll audio at BROLL.

  python3 export_mix.py <project id> "<file name>" [--ig-only]
  env: UNDER (0.35), OVER (1.1), BROLL (0.9), EDITS_IMPORT (~/Movies/Edits Import), OUTPUT_DIR (./Outputs)
Prints integrated LUFS and true peak of each file: aim for -14 to -16 LUFS, peak below -1 dBFS.
"""
import json,subprocess,sys,os,time,shutil
D=os.path.dirname(os.path.abspath(__file__))
def ed(t,a=None,ok=False):
    r=subprocess.run([sys.executable,os.path.join(D,'edits_bridge.py'),t,json.dumps(a or {})],capture_output=True,text=True)
    if r.returncode and not ok: print('FAIL',t,a,r.stdout[-300:]); raise SystemExit(1)
    try: return json.loads(r.stdout)
    except: return {}
proj,name=sys.argv[1],sys.argv[2]; UNDER=float(os.environ.get('UNDER','0.35')); OVER=float(os.environ.get('OVER','1.1'))
IMPORT=os.path.expanduser(os.environ.get('EDITS_IMPORT','~/Movies/Edits Import')); OUT=os.path.expanduser(os.environ.get('OUTPUT_DIR','Outputs'))
ed('openProject',{'id':proj}); time.sleep(4)
els=ed('elements')['elements']
vids=sorted([e for e in els if e.get('content')=='video' and e.get('trackType')=='video'],key=lambda e:e['startTime'])
talk=[(e['startTime'],e['endTime']) for e in vids if (e.get('volume') or 0)>=0.99]
rng=[]
for a,b in talk:
    if rng and a-rng[-1][1]<0.05: rng[-1]=(rng[-1][0],b)
    else: rng.append((a,b))
mus=[e for e in els if e.get('content')=='music']
if len(mus)==1:   # first run: split the song at talking edges
    m=mus[0]; ts=sorted({round(t,3) for r in rng for t in r if m['startTime']+0.05<t<m['endTime']-0.05})
    ed('splitAt',{'id':m['id'],'times':ts})
    els=ed('elements')['elements']; mus=[e for e in els if e.get('content')=='music']
mus=sorted(mus,key=lambda e:e['startTime'])
def under(e):
    mid=(e['startTime']+e['endTime'])/2; return any(a<=mid<b for a,b in rng)
for e in mus: ed('setDucking',{'id':e['id'],'behavior':'none'},ok=True)
broll={e['id']:e.get('volume') for e in vids if (e.get('volume') or 0)<0.99}
ed('setExportSettings',{"resolutionType":"HD","aspectRatio":"nineBySixteen","quality":"High","dynamicRange":"SDR","frameRate":30})
def export(fn,ig):
    for e in mus: ed('setVolume',{'id':e['id'],'volume':(UNDER if under(e) else OVER) if ig else 0})
    ed('setFade',{'id':mus[0]['id'],'fadeIn':0,'fadeOut':0}); ed('setFade',{'id':mus[-1]['id'],'fadeIn':0,'fadeOut':1.5})
    for i in broll: ed('setVolume',{'id':i,'volume':0 if ig else float(os.environ.get('BROLL','0.9'))})
    p=os.path.join(IMPORT,fn+".mp4"); ed('export',{'path':p}); time.sleep(5)
    for _ in range(360):
        time.sleep(4); s=ed('exportStatus')
        if s.get('state') in('complete','failed','error','cancelled') and s.get('outputPath','').endswith(os.path.basename(p)): break
    assert s.get('state')=='complete',s
    dst=os.path.join(OUT,fn+".mp4"); shutil.copy2(p,dst)
    o=subprocess.run(['ffmpeg','-nostats','-i',dst,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    li=[' '.join(l.split()) for l in o.splitlines() if l.strip().startswith(('I:','Peak:'))]
    print(fn,'|',' '.join(li[-2:]),'| music pieces',len(mus),'talk ranges',len(rng))
if '--ig-only' not in sys.argv: export(name+' (YouTube)',False)
export(name,True)
ed('saveProject')
