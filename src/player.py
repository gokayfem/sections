"""Export deterministic frame addresses for the companion player. Standard library only."""
import base64,json
from cinema.sequence import root,shots,setup,titles
cues=[];frames=[]
for idx,(i,kind,a,b) in enumerate(shots):
 name={'intro':'Title','end':'Credits','wide':titles[i],'close':titles[i]+' · macro'}[kind]
 cues.append([len(frames),name])
 length=(b-a)*15
 for k in range(length):
  m=setup(idx,(k+.5)/length)
  if kind in ('wide','intro'):m[7]=0
  # Studio uses a sampled lens instead of a depth buffer, requiring a different radius.
  m[10]=min(.15,m[10]*10/m[3])
  pose=[round(f,5) for f in m] if kind!='end' else None
  frames.append([idx,i+1,pose])
poster=base64.b64encode((root.parent/'docs'/'title.jpg').read_bytes()).decode()
s=(root/'cinema'/'player.html').read_text().replace('@@POSTER@@',poster).replace('@@CUES@@',json.dumps([cues,frames],separators=(',',':')))
(root.parent/'Film.html').write_text(s)
