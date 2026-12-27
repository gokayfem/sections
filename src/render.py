import numpy as np,moderngl as gl,json,math,sys,time,os
from pathlib import Path
from PIL import Image
os.chdir(Path(__file__).parent)
Path("../frames").mkdir(exist_ok=True)
P=json.load(open('presets.json'))
ctx=gl.create_standalone_context()
def noise():
 # Multiplicative hash shared with JS
 a=np.arange(64**3*4,dtype=np.uint32)+47
 for _ in range(2):a=(a^(a>>16))*0x45d9f3b
 return (a^(a>>16)).astype('u1').tobytes()
tex=ctx.texture3d((64,64,64),4,noise());tex.use()
def shader(n):return Path(str(n)+'.glsl').read_text()
def unit(a,b):
 a,b=map(math.radians,(a,b))
 return math.sin(a)*math.cos(b),math.sin(b),math.cos(a)*math.cos(b)
class Scene:
 def __init__(self,i):
  self.i=i
  self.p=ctx.program(vertex_shader='#version 330\n'+shader('vertex'),fragment_shader='#version 330\n'+shader('common')+shader(i)+shader('light'))
  self.va=ctx.vertex_array(self.p,[])
  self.p['scale'].value=P[i][0]
 def draw(self,f,settings=None,**args):
  S,a,b,r,z,c,d,x,start=P[self.i]
  if settings:a,b,r,z,c,d,x=settings
  kw=dict(cam=(*map(math.radians,(a,b,r)),z),plane=(*unit(c,d),x/S),res=f.size,pan=(0,0),mode=0,focus=0)
  kw.update(args)
  for k,v in kw.items():
   if k in self.p:self.p[k].value=v
  f.use();tex.use();self.va.render(vertices=3)
 def image(self,f,*a,**kw):
  self.draw(f,*a,**kw)
  return Image.frombytes("RGB",f.size,f.read(), "raw","RGB",0,-1)
if __name__=='__main__':
 n=int(sys.argv[1]); f=ctx.simple_framebuffer((n,n))
 for i in map(int,sys.argv[2:] or range(len(P))):
  s=Scene(i);t=time.time()
  s.image(f).save('../frames/%s.png'%i)
  s.image(f,plane=(0,0,1,2)).save('../frames/%se.png'%i)
  print(i,time.time()-t,flush=True)
