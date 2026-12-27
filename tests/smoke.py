"""Portable integrity checks. Run from any directory with Python 3."""
import json,math,subprocess,sys,tempfile,shutil
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
from cinema.sequence import setup,shots,fades
def config(p,name):return json.loads((p/(name+'.json')).read_text())
def check(d,n):
 for name in ['records','chapters','presets','macro']:
  assert len(config(d,name))==n
 for i,r in enumerate(config(d,'records')):
  for key in ('documented','model','unknown','parts','detail'):
   assert r[key]
  assert len(r['detail'])==9 and 1<=len(r['parts'])<=10
  assert (d/f'{i}.glsl').exists() and (d/f'icons/{i}.jpg').exists()
 html=(d/'Sections.html').read_text()
 assert '@@DATA@@' not in html and '@@JS@@' not in html
 assert '<script src=' not in html
with tempfile.TemporaryDirectory() as temp:
 d=Path(temp)/'src'
 shutil.copytree(root/'src',d)
 subprocess.run([sys.executable,str(d/'build.py')],check=True)
 assert (d/'Sections.html').read_text()==(root/'Sections.html').read_text(), 'Rebuild and copy src/Sections.html to root'
 check(d,10)
 (d.parent/'docs').mkdir()
 shutil.copyfile(root/'docs'/'title.jpg',d.parent/'docs'/'title.jpg')
 subprocess.run([sys.executable,str(d/'player.py')],check=True)
 assert (d.parent/'Film.html').read_text()==(root/'Film.html').read_text(), 'Rebuild with src/player.py'
 subprocess.run([sys.executable,str(d/'starter.py')],check=True)
 check(d,11)
ids=set()
beat=0
for idx,(i,kind,a,b) in enumerate(shots):
 assert a==beat and b>a
 for k in range((b-a)*15):
  t=(k+.5)/((b-a)*15)
  m=setup(idx,t)
  assert len(m)==14 and all(math.isfinite(q) for q in m)
  assert m[3]>0 and m[12]>0 and all(0<=v<=1 for v in fades(idx,t).values())
 if kind=='wide':
  assert i not in ids
  ids.add(i)
  assert shots[idx+1][0:2]==(i,'close')
 beat=b
req=config(root/'src','score-request')
assert len(shots)==22 and len(ids)==10 and beat*15==1920
assert req['input']['music_length_ms']==beat*625
print('Offline bundle, extension, 22 shots and 1,920 frame poses passed.')
