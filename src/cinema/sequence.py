"""Sequence in musical beats. Spherical camera angles and plane offsets are independent."""
import json,math
from pathlib import Path

root=Path(__file__).resolve().parents[1]
P=json.loads((root/'presets.json').read_text())
M=json.loads((root/'macro.json').read_text())
titles=['Ball bearing','Baseball','Power conductor','Spark plug','Ruby grapefruit','Pine billet','Amethyst geode','Oil filter','Loudspeaker','Sandwich panel']
descriptions=[
 ('6205  /  Ø 52 mm  /  BALLS UNCUT','Two grooves carry nine rolling balls.'),
 ('Ø 73.6 mm','Wound yarn surrounds a cushioned core.'),
 ('DRAKE  /  Ø 28.11 mm','Aluminium wraps seven steel strands.'),
 ('M14  /  0.8 mm GAP','Copper conducts heat away from the tip.'),
 ('Ø ≈ 104 mm','Juice sacs fill each walled segment.'),
 ('76 mm LONG','An oblique cut traces the growth layers.'),
 ('≈ 130 mm','Quartz tips project into an open cavity.'),
 ('Ø 78 mm','Folded paper surrounds a perforated tube.'),
 ('Ø 200 mm  /  COIL UNCUT','A copper coil sits in the magnetic gap.'),
 ('52 × 36 mm','Hollow cells hold two stiff skins apart.')]

# index, first beat, macro beat, end beat. The final chord is at beat 120.
cues=[(0,8,16,20),(1,20,27,32),(2,32,38,42),(5,42,48,52),(9,52,57,60),
      (7,60,67,72),(3,72,77,80),(4,80,88,92),(8,92,99,104),(6,104,112,120)]
shots=[(0,'intro',0,8)]
for i,a,b,c in cues:shots.extend([(i,'wide',a,b),(i,'close',b,c)])
shots.append((6,'end',120,128))
def ease(v):
 v=min(max(0,v),1);return v*v*(3-2*v)
def setup(idx,t):
 i,kind,start,end=shots[idx]
 a,b,r,z,c,d,x=P[i][1:8]
 y=t-.5;u=ease(t)
 # pose order: yaw, tilt, roll, zoom, plane azimuth, plane tilt, offset,
 # pan x, pan y, lens focus, defocus scale, light roll, exposure, retained ID
 if kind=='intro':
  return [47-22*t,-8+7*t,-28+13*t,1.66+.63*t,-7,5,.82,-.75,.48+.09*t,.23,.016,-34+30*t,.79,3]
 if kind=='end':return [2,5,0,.65,0,0,0,0,0,0,0,0,1,0]
 if kind=='wide':
  # Start orbit, end orbit, and target section. Pan in screen-height units.
  rows=[
   (67,17,-17,28,7,9,.86,-7,5,.82,13),
   (64,16,-23,34,-5,-12,.86,0,0,1,38),
   (46,8,-25,79,-2,-12,1.09,84,5,1.75,18),
   (47,4,59,29,-10,50,1.15,0,0,.12,11),
   (64,12,22,32,8,9,.86,0,0,5,54),
   (50,24,5,111,10,-22,.76,65,0,4,76),
   (60,11,18,12,-4,4,.89,0,0,1,65),
   (17,-4,17,-4,45,3,.78,0,60,4,56),
   (46,54,6,16,17,-12,.87,0,0,0,101),
   (55,-18,29,18,-34,14,.95,-15,0,4,16)]
  A,B,R,a,b,r,z,c,d,x,top=rows[i]
  v=.54*t+.46*u
  k=ease((t-.075)/.71)
  z*=.91+.12*t
  if i==7:z*=.92+.08*t
  f=[.13,.18,.08,.04,.17,.27,-.12,.17,.07,.14][i]
  light=[-12,7,12,21,-23,22,-11,-5,-17,32][i]
  gain=[1,.75,1,.88,.78,.8,.93,.85,1,.95][i]
  return [A+(a-A)*v,B+(b-B)*v,R+(r-R)*t,z,c,d,top+(x-top)*k,
         -(.78-.11*t)/z,.008,f+.28*(1-k),.0028,light+17*y,gain,{0:3,8:4}.get(i,0)]
 m=M[i].copy()
 if i==0:m=[25-14*y,-17,-13+14*y,3.03+.51*t,-7,5,.82,-.24+.39*t,.65,.04-.07*y,.036,-23+31*y,.79,3]
 if i==1:m=[32-18*y,-12+7*t,25-16*t,2.38+.11*t,0,0,3,.16-.31*t,.14,.12,.018,13,.81,0]
 if i==2:m=[38-16*t,-8,17-10*t,2.06+.41*t,-20,6,18,-.13,.05,.52+.05*t,.026,24-21*t,.88,0]
 if i==3:m=[43-16*t,-9,67+9*t,3.57+.56*t,0,0,.35,-.50-.14*t,-.205,.03,.042,39-24*t,.81,0]
 if i==4:m=[33-7*y,10+4*y,4+13*t,3.22-.77*t,0,0,3,.22-.32*t,.10+.10*t,.16-.15*t,.018,-7+7*t,.74,0]
 if i==5:m=[52-14*t,6,-16-13*t,2.65-.40*t,0,0,7,.15-.26*t,.15,.19-.16*t,.022,-33,.78,0]
 if i==6:m=[13-21*t,-16+19*t,14-22*t,2.37+.56*t,0,0,1,.18-.17*t,.01+.16*t,-.12-.27*t,.014,9-18*t,.78,0]
 if i==7:m=[37-18*t,14,22+11*t,2.64+.20*t,0,9,1,.24-.13*t,.24,.04-.07*t,.018,-12-10*t,.74,0]
 if i==8:m=[39-20*t,15-7*t,10-10*t,3.85+.44*t,0,0,0,-.1+.18*t,-.16,.17+.036*t,.025,-33+30*t,.89,4]
 if i==9:m=[38-13*t,-26-4*t,19+5*t,2.91+.37*t,-18,3,5,-.17+.34*t,.01,.10+.09*t,.017,24+16*t,1.04,0]
 return m
def fades(idx,t):
 i,kind,_,_=shots[idx]
 opacity=ease(t/.13)*ease((1-t)/.13)
 lights=1.;shade=.26
 if kind=='intro':lights=.27+.73*ease(t/.21);shade=.82
 if kind=='close':shade=0.
 if kind=='end':lights=ease((1-t)/.25);shade=0.
 return dict(lights=lights,ink=opacity,slide=.009*(1-ease(t/.17)),shade=shade)
def caption(idx,w,h):
 from PIL import Image,ImageFont,ImageDraw
 i,kind,_,_=shots[idx]
 s=w/3840
 im=Image.new('RGBA',(w,h));draw=ImageDraw.Draw(im)
 pearl='#eeeae0';silver='#bdc9d0';bronze='#f3b77c'
 def font(n,serif=False):
  return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+('Baskerville.ttc' if serif else 'Arial.ttf'),max(8,round(n*s)))
 def place(x,y,line,n,clr,space=0,serif=False,center=False):
  f=font(n,serif);x*=s;y*=s
  if center:x-=(sum(f.getlength(a) for a in line)+(len(line)-1)*s*space)/2
  if space==0:draw.text((x,y),line,font=f,anchor='ls',fill=clr);return
  for a in line:
   draw.text((x,y),a,font=f,anchor='ls',fill=clr);x+=f.getlength(a)+s*space
 def emblem(x,y,r):
  x*=s;y*=s;r*=s
  draw.ellipse((x-r,y-r,x+r,y+r),outline=bronze,width=max(1,round(4*s)))
  draw.line((x-1.45*r,y+.73*r,x+1.45*r,y-.73*r),fill=bronze,width=max(1,round(5*s)))
 if kind=='intro':
  emblem(319,535,51)
  place(249,861,'Sections',246,pearl,serif=True)
  place(260,985,'TEN INTERIORS IN THREE DIMENSIONS',47,silver,5)
 if kind=='wide':
  x=240;lab,body=descriptions[i]
  place(x,653,'%02d    /    '%(1+(idx-1)//2)+lab,46,bronze,3)
  place(x-6,821,titles[i],134,pearl,serif=True)
  place(x,936,body,58,silver)
 if kind=='end':
  emblem(1920,474,74)
  place(1920,796,'S E C T I O N S',122,pearl,4,True,True)
  place(1920,953,'Ten procedural reconstructions',55,silver,0,True,True)
  place(1920,1140,'MUSIC    /    ELEVENLABS MUSIC 2.5 ON FAL',37,bronze,5,False,True)
 return im
