import json,base64,os
from pathlib import Path
os.chdir(Path(__file__).parent)
A={x:json.load(open(x+'.json')) for x in ('chapters','records','presets','macro')}
N=len(A['chapters'])
assert all(len(x)==N for x in A.values())
A['glsl']={f.stem:f.read_text() for f in sorted(Path('.').glob('*.glsl'))}
A['icons']=[base64.b64encode(Path('icons/%d.jpg'%i).read_bytes()).decode() for i in range(N)]
Path('Sections.html').write_text(Path('page.html').read_text().replace('@@DATA@@',json.dumps(A,ensure_ascii=False).replace('</','<\\/')).replace('@@JS@@',Path('view.js').read_text()))
