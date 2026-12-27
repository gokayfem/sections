"""Render the scope film directly to a 10-bit video encoder."""
import argparse,subprocess,os,sys,time
from pathlib import Path
home=Path.cwd()
from render import Scene,ctx,gl,shader,tex,math,Image
from cinema.sequence import shots,setup,caption,fades
def program(src):
 return ctx.program(vertex_shader='#version 330\n'+shader('vertex'),fragment_shader='#version 330\n'+src)
class Lens(Scene):
 def __init__(self,i):
  from render import P
  self.i=i
  self.p=program('#define TACTILE\n'+shader('common')+shader(i)+shader('light').split('void main()')[0]+shader('cinema/shade'))
  self.va=ctx.vertex_array(self.p,[])
  self.p['scale'].value=P[i][0]
class Film:
 def __init__(self,w):
  h=round(w*1608/3840/2)*2
  self.w,self.h=size=w,h
  self.hdr=ctx.texture(size,4,dtype='f2');self.rgb=ctx.texture(size,4,dtype='f2')
  self.hdr.repeat_x=self.hdr.repeat_y=False
  self.labels=ctx.texture(size,4)
  self.f=ctx.framebuffer([self.hdr]);self.g=ctx.framebuffer([self.rgb])
  self.j=ctx.framebuffer([ctx.texture((w,h*3//2),1,dtype='u2')])
  self.grade=program(shader('cinema/grade'));self.pack=program(shader('cinema/pack'))
  self.va=ctx.vertex_array(self.grade,[]);self.vb=ctx.vertex_array(self.pack,[])
  self.grade['res'].value=self.pack['res'].value=size
  self.grade['caption'].value=1
  self.idx=-1;self.scene=None
 def draw(self,idx,k,n=2,preview=False):
  i,kind,a,b=shots[idx];length=(b-a)*15
  if self.idx!=idx:
   self.labels.write(caption(idx,self.w,self.h).tobytes())
   if not self.scene or self.scene.i!=i:self.scene=Lens(i)
   self.idx=idx
  self.f.use();self.f.clear()
  t=(k+.5)/length
  ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE)
  for j in range(n):
   v=(j+.5)/n-.5
   m=setup(idx,t+.48*v/length)
   if kind!='end':
    self.scene.draw(self.f,m[:7],pan=m[7:9],lightTurn=math.radians(m[11]),keep=m[13],sub=(v,(v*3+.5)%1-.5))
  ctx.disable(gl.BLEND)
  self.hdr.build_mipmaps();self.hdr.use(0);self.labels.use(1)
  self.g.use()
  for key,x in dict(gain=m[12],inv=1/n,aperture=m[10],focal=m[9],**fades(idx,t)).items():
   self.grade[key].value=x
  self.va.render(vertices=3)
  if preview:return Image.frombytes('RGB',self.g.size,self.g.read(),'raw','RGB',0,-1)
  self.rgb.use(0);self.j.use()
  self.pack['tick'].value=k%255
  self.vb.render(vertices=3)
  return self.j.read(components=1,dtype='u2')
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--width',type=int,default=3840)
 ap.add_argument('--samples',type=int,default=2)
 ap.add_argument('--still',action='store_true')
 ap.add_argument('--only',type=int,nargs='+',help='Shot indexes for preview or silent tests')
 ap.add_argument('--music',type=Path)
 ap.add_argument('out',type=Path)
 args=ap.parse_args()
 assert args.width>=320 and not args.width%2 and args.samples>=1
 out=home/args.out
 f=Film(args.width);indices=args.only or range(len(shots))
 if args.still:out.mkdir(parents=True,exist_ok=True)
 else:
  assert not (args.music and args.only)
  cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','p010le','-video_size',f'{f.w}x{f.h}','-framerate','24','-i','pipe:0']
  if args.music:cmd+=['-i',str(home/args.music),'-c:a','alac']
  cmd+=['-c:v','hevc_videotoolbox','-profile:v','main10','-pix_fmt','p010le','-b:v','38M','-g','48','-tag:v','hvc1','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-movflags','+faststart',str(out)]
  proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
 for j in indices:
  i,kind,a,b=shots[j];t=time.time()
  if args.still:
   for q,x in enumerate((.15,.51,.83)):
    f.draw(j,int((b-a)*15*x),args.samples,True).save(out/f'{j:02d}-{q}.jpg',quality=95)
  else:
   for k in range(15*(b-a)):proc.stdin.write(f.draw(j,k,args.samples))
  print(j,i,kind,round(time.time()-t,2),flush=True)
 if not args.still:
  proc.stdin.close()
  if proc.wait()!=0:raise RuntimeError('FFmpeg failed')
if __name__=='__main__':main()
