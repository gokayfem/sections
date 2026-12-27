from render import *
class Studio(Scene):
 def __init__(self,i):
  self.i=i
  self.p=ctx.program(vertex_shader='#version 330\n'+shader('vertex'),fragment_shader='#version 330\n#define TACTILE\n'+shader('common')+shader(i)+shader('light').split('void main()')[0]+shader('photo'))
  self.va=ctx.vertex_array(self.p,[])
  self.p['scale'].value=P[i][0]
def plates():
 n,N=map(int,sys.argv[1:3])
 f=ctx.simple_framebuffer((n,n*2//3),components=4,dtype='f4')
 dest=Path('../frames' if n<1600 else '../outputs/Plates');dest.mkdir(parents=True,exist_ok=True)
 ctx.enable(gl.BLEND);ctx.blend_func=(gl.ONE,gl.ONE)
 for i in map(int,sys.argv[3:] or range(len(P))):
  s=Studio(i);st=time.time();m=json.load(open('macro.json'))[i]
  f.clear()
  for k in range(N):
   s.draw(f,m[:7],pan=m[7:9],focal=m[9],iris=m[10],lightTurn=math.radians(m[11]),passNo=k,keep=m[13])
   if k%4==0:ctx.finish()
  a=np.frombuffer(f.read(components=3,dtype='f4'),np.float32).reshape(f.height,f.width,3)[::-1]/N
  u=np.linspace(-1,1,f.width,dtype=np.float32)**2
  v=np.linspace(-1,1,f.height,dtype=np.float32)**2
  x=a*(1.-.161*(u[None,:]+v[:,None]))[:,:,None]*m[12]*.89
  y=np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)**(1/2.2)
  y+=np.random.default_rng(i).uniform(-.0055,.0055,y.shape[:2])[:,:,None]
  Image.fromarray((np.clip(y,0,1)*255).astype('uint8')).save(dest/('Plate-%02d.jpg'%(i+1)),quality=97,subsampling=0)
  print(i,round(time.time()-st,1),flush=True)
if __name__=='__main__':plates()
