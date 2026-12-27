"""In a working COPY of src, append an editable demonstration volume."""
import json,shutil,os,subprocess,sys
from pathlib import Path
os.chdir(Path(__file__).parent)
config={p:json.loads(Path(p+'.json').read_text()) for p in ['chapters','records','presets','macro']}
i=len(config['chapters'])
assert not Path('%d.glsl'%i).exists()
Path('%d.glsl'%i).write_text('''// Coordinates in mm, sleeve axis z. Adjacent solids touch at r = 16.
void model(V p){
 W q=W(length(p.xy),p.z);
 part(ring(q,11.,16.,-14.,14.,.34),1);
 part(ring(q,16.,20.,-12.,12.,.62),2);
}
void surface(V p,int i,bool cut){
 alloy(i==1?copper:steel,.25);
}
''')
shutil.copyfile('icons/0.jpg','icons/%d.jpg'%i)
pose=[23,15,19,.84,-12,8,2]
config['chapters'].append(['Sleeve','Example   /   40 mm','A hollow cylinder with two materials.','Change the wall thickness.'])
config['records'].append(dict(documented='No product source.',model='Two adjacent rings.',unknown='All dimensions are illustrative.',parts=[['Liner','Inner wall.'],['Shell','Outer wall.']],links=[],detail=[74,13,13,1.03,90,0,0,0,0]))
config['presets'].append([25]+pose+[22])
config['macro'].append([23,15,19,1.76,-12,8,2,0,.4,.12,.023,12,1,0])
for p,v in config.items():Path(p+'.json').write_text(json.dumps(v,ensure_ascii=False,indent=2))
subprocess.run([sys.executable,'build.py'],check=True)
print('Open Sections.html and click object',i+1)
