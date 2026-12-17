"""Edits MCP bridge: call any Edits app tool from the shell when the `edits` MCP tools
are not loaded in the agent session (the Edits app must be open; it serves MCP on 127.0.0.1:19501).

  python3 edits_bridge.py list                 # tool names
  python3 edits_bridge.py list setColorGrade   # one tool's schema
  python3 edits_bridge.py <tool> '<json args>' # call a tool; images are saved next to this file

The auth header is read at run time from EDITS_MCP_TOKEN or from the `edits` entry in
~/.claude.json. It is never stored in this repo.
"""
import json,sys,urllib.request,os,tempfile
URL=os.environ.get('EDITS_MCP_URL','http://127.0.0.1:19501/mcp')
def _token():
    t=os.environ.get('EDITS_MCP_TOKEN')
    if t: return t if t.startswith('Bearer ') else 'Bearer '+t
    cfg=json.load(open(os.path.expanduser('~/.claude.json')))
    return cfg['mcpServers']['edits']['headers']['Authorization']
TOK=_token()
SF=os.path.join(tempfile.gettempdir(),'edits_bridge.sid')
IMG_DIR=os.environ.get('EDITS_IMG_DIR',os.path.join(tempfile.gettempdir(),'edits_frames'))
os.makedirs(IMG_DIR,exist_ok=True)
def post(body,sid=None):
    h={'Authorization':TOK,'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
    if sid: h['Mcp-Session-Id']=sid
    r=urllib.request.urlopen(urllib.request.Request(URL,json.dumps(body).encode(),h),timeout=600)
    t=r.read().decode(); s=r.headers.get('Mcp-Session-Id')
    if t.startswith('event') or 'data:' in t[:20]:
        t=[l[5:] for l in t.splitlines() if l.startswith('data:')][-1]
    return (json.loads(t) if t.strip() else None), s
def sid():
    if os.path.exists(SF): return open(SF).read().strip() or None
    res,s=post({"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"claude","version":"1"}}})
    if s: open(SF,'w').write(s)
    post({"jsonrpc":"2.0","method":"notifications/initialized"},s)
    return s
s=sid()
if sys.argv[1]=='list':
    res,_=post({"jsonrpc":"2.0","id":2,"method":"tools/list"},s)
    for t in res['result']['tools']:
        if len(sys.argv)>2: 
            if t['name'] in sys.argv[2:]: print(json.dumps(t,ensure_ascii=False))
        else: print(t['name'])
else:
    args=json.loads(sys.argv[2]) if len(sys.argv)>2 else {}
    res,_=post({"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":sys.argv[1],"arguments":args}},s)
    if 'error' in res: print('ERROR',res['error']); sys.exit(1)
    for c in res['result'].get('content',[]):
        if c.get('type')=='text': print(c['text'])
        elif c.get('type')=='image':
            import base64; n=len([f for f in os.listdir(IMG_DIR) if f.startswith('frame')]); p=os.path.join(IMG_DIR,'frame%03d.'%n+c.get('mimeType','image/jpeg').split('/')[-1]); open(p,'wb').write(base64.b64decode(c['data'])); print('IMAGE',p)
    if res['result'].get('isError'): sys.exit(1)
