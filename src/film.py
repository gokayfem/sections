from render import *
from PIL import ImageDraw,ImageFont
import subprocess
chap=json.load(open('chapters.json'))
out=Path('../outputs/Reveals');out.mkdir(parents=True,exist_ok=True)
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
moves=[
# starting delta yaw and tilt, ending delta yaw tilt and roll, zoom factor, pan xy
(23,9,-18,-8,12,2.42,0,.61),
(42,18,-29,13,-17,1.59,.25,-.12),
(34,2,-21,-4,12,1.84,-.05,-.04),
(33,8,-19,-7,-6,2.78,-.37,-.59),
(33,9,-7,4,4,1.97,.22,.17),
(41,5,-25,-7,14,1.54,0,0),
(44,17,-31,-19,-16,1.91,0,.06),
(34,6,-25,8,-9,1.75,0,.22),
(30,26,-23,-15,9,2.54,0,-.19),
(46,20,-24,20,12,2.02,-.13,.04)]
def setting(i,t):
 S,a,b,r,z,c,d,x,start=P[i]
 l=1.-ease(t/7.33);u=ease((t-6.1)/5.3)
 A,B,C,D,E,Z,X,Y=moves[i]
 cut=ease((t-.89)/5.28)
 return [a+A*l+C*u,b+B*l+D*u,r+E*u-6*l,z*(1-.14*l+(Z-1)*u),c,d,start+(x-start)*cut],(X*u,Y*u),cut
def font(sz,name='Arial'):return ImageFont.truetype('/System/Library/Fonts/Supplemental/'+name+'.ttf',sz)
def lines(d,words,y,sz,name,color,gap,width=590):
 f=font(sz,name);line=''
 for w in words.split()+['']:
  if not w or d.textlength(line+w,font=f)>width:
   d.text((86,y),line,font=f,fill=color,anchor='ls')
   y+=gap;line=''
  line+=w+' '
 return y
paper='#f4f1e8';muted='#afbbc3';orange='#ffab6b'
def plate(i):
 im=Image.new('RGB',(1920,1080),'#10161a');d=ImageDraw.Draw(im)
 def label(x,y,s,clr=muted,size=23):d.text((x,y),s,font=font(size),fill=clr,anchor='ls')
 d.ellipse((86,76,120,110),outline=orange,width=2);d.line((80,105,126,81),fill=orange,width=3)
 label(145,103,'S E C T I O N S',paper,25);label(549,103,'%02d   /   10'%(i+1),orange)
 for y in [145,856]:d.line((86,y,641,y),fill='#3e4951',width=2)
 name,tag,line,tip=chap[i]
 label(86,225,tag,orange,25)
 y=lines(d,name,318,77,'Georgia',paper,84)
 lines(d,line,y+6,34,'Arial',muted,45,556)
 label(86,706,'CUT OFFSET     /     mm')
 for j in range(51):
  x=86+j*11
  d.line((x,770,x,770+(21 if j%5==0 else 9)),fill='#75909e',width=2)
 label(86,910,'IN THE VIEWER     /     RECONSTRUCTION',orange,20)
 lines(d,tip,960,29,'Arial',paper,36,560)
 return im
def frame(i,t,base):
 settings,pan,k=setting(i,t)
 im=base.copy();im.paste(s.image(f,settings,pan=pan).resize((1200,1080),Image.Resampling.LANCZOS),(720,0))
 d=ImageDraw.Draw(im);x=86+550*k
 d.text((640,707),'%+.2f'%settings[-1],font=number,fill=paper,anchor='rs')
 d.line((86,759,x,759),fill=orange,width=4)
 d.polygon([(x,753),(x-6,742),(x+6,742)],fill=orange)
 d.line((0,1078,t*1920/11,1078),fill=orange,width=3)
 return im
number=font(39,'Georgia')
test=sys.argv[1]=='test'
f=ctx.simple_framebuffer((1800,1620))
for i in map(int,sys.argv[2:] or range(10)):
 s=Scene(i);base=plate(i);a=time.time()
 if test:
  for j,t in enumerate([0,3.94,6.3,10.69]):
   frame(i,t,base).save('../frames/f%d-%d.jpg'%(i,j),quality=95)
 else:
  proc=subprocess.Popen(['ffmpeg','-v','error','-f','rawvideo','-pixel_format','rgb24','-video_size','1920x1080','-framerate','30','-i','-','-c:v','libx264','-preset','fast','-threads','5','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart','-y',str(out/('%02d.mp4'%(i+1)))],stdin=subprocess.PIPE)
  for j in range(330):proc.stdin.write(frame(i,j/30,base).tobytes())
  proc.stdin.close();assert proc.wait()==0
 print(i,round(time.time()-a,1),flush=True)
