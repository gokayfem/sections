from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess,numpy as np,wave,os,time
os.chdir(Path(__file__).parent)
out=Path('../outputs');clips=out/'Reveals'
chap=json.load(open('chapters.json'))
def run(*args):
 subprocess.run(['ffmpeg','-v','error','-y']+list(map(str,args)),check=True)
def font(size):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',size)
lst=[]
for i in range(10):
 s='%02d'%(i+1)
 src=out/'Plates'/('Plate-'+s+'.jpg')
 while not src.exists():time.sleep(2)
 pic=Image.open(src).resize((1620,1080),Image.Resampling.LANCZOS)
 im=Image.new('RGB',(1920,1080),'#10161a');im.paste(pic,(300,0));d=ImageDraw.Draw(im)
 d.text((45,65),s+'    /    MACRO',font=font(24),fill='#ffad75')
 d.text((45,125),'Studio view',font=font(31),fill='#f1ede4')
 msg=['Balls uncut','Hide & yarn','Strand ends','Firing gap','Juice sacs','Latewood','Crystal tips','Bypass spring','Coil uncut','Bond film'][i]
 d.text((45,920),msg,font=font(28),fill='#f1ede4');d.text((45,970),'RECONSTRUCTION',font=font(19),fill='#abb8c1')
 im.save('../still.png')
 dst='../frames/still'+s+'.mp4'
 run('-loop','1','-framerate',30,'-i','../still.png','-frames:v',90,'-threads',4,'-c:v','libx264','-crf',14,'-preset','fast','-pix_fmt','yuv420p',dst)
 lst.extend([clips/(s+'.mp4'),Path(dst)])
Path('../list.txt').write_text(''.join("file '"+str(p.resolve())+"'\n" for p in lst))
# Original slow electric-piano arpeggios with stereo delays and a sustained bass.
rate=48000
mix=np.zeros((rate*140,2),dtype='f4')
def note(when,key,volume,pan,pad=False):
 t=np.arange(int(rate*(10 if pad else 5)))/rate
 w=t*2*np.pi*440*2**((key-69)/12)
 if pad:
  y=(np.sin(w)+.38*np.sin(2.004*w)+.25*np.sin(.995*w))*(1-np.exp(-t*1.45))*np.exp(-.26*t)
 else:
  y=(np.sin(w+.54*np.exp(-t*4)*np.sin(3.99*w))+.21*np.sin(2.007*w)+.07*np.sin(6.99*w)*np.exp(-t*5))*(1-np.exp(-t*61))*np.exp(-1.12*t)
 y*=volume*np.minimum(1,(t[-1]-t)*2)
 for k,e in enumerate([1,.18,.126,.084,.041]):
  j=int((when+k*.397)*rate)
  if j>=len(mix):break
  n=min(len(y),len(mix)-j)
  mix[j:j+n]+=y[:n,None]*np.array([1-pan,pan])*e
  pan=1.-pan
chords=[[38,57,60,65,69,76],[34,53,62,65,69,72],[41,57,60,67,69,74],[36,55,62,64,67,74],[31,55,58,62,65,69]]
for i,c in enumerate([0,1,2,3,4,1,0,3,1,4,2,3,0,1,4,3,2,1,3,0]):
 a=chords[c];note(i*7,a[0],.42,.5,True)
 for j,key in enumerate(a[1:4]):note(i*7+.16*j,key,.117,.29+.19*j,True)
 for j,k in enumerate(([1,2,4,5,3] if i%2==0 else [2,4,5,3,4]) if i<19 else [1,3,4]):
  note(7*i+[0,1.3125,2.1875,3.94,5.69][j],a[k]+(12 if j==3 and i%4==1 else 0),[.29,.23,.24,.18,.12][j],.5+.19*np.sin(k*2+i))
mix[-rate*4:]*=np.linspace(1,0,rate*4)[:,None]
with wave.open('../score.wav','wb') as w:
 w.setparams((2,2,rate,0,'NONE','NONE'))
 w.writeframes((mix/np.max(np.abs(mix))*15800).astype('<i2').tobytes())
run('-f','concat','-safe',0,'-i','../list.txt','-i','../score.wav','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out/'Walkthrough.mp4')
run('-i',out/'Walkthrough.mp4','-threads',5,'-c:v','libx264','-b:v','4350k','-maxrate','5100k','-bufsize','8000k','-preset','fast','-c:a','copy','-movflags','+faststart','../Sections-final.mp4')
