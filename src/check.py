from render import *
report=[]
for i,S in enumerate(a[0] for a in P):
 s=Scene(i)
 def grid(w,n,p,x=(0.,0.,0.),y=(0.,0.,0.),polar=False):
  f=ctx.simple_framebuffer((w,n),components=4,dtype='f4')
  s.draw(f,probe=p,du=x,dv=y,mode=7 if polar else 3)
  a=np.frombuffer(f.read(components=4,dtype='f4'),np.float32).reshape(n,w,4)
  f.release()
  assert np.isfinite(a).all()
  return a
 def ids(a):return np.where(a[...,0]<=.00001,a[...,1],0).astype(int)
 n=131;b=2.5*S/n
 count=np.zeros(11,int);err=0;worst=0;edge=0
 for k in range(n):
  q=b*(np.array([.34,.58,k+.22])-n/2)
  a=grid(n,n,q,(b,0,0),(0,b,0))
  inside=ids(a)
  count+=np.bincount(inside.flatten(),minlength=11)
  edge+=int(np.count_nonzero(inside[[0,-1]])+np.count_nonzero(inside[:,[0,-1]]))
  if k==0 or k==n-1:edge+=int(np.count_nonzero(inside))
  err+=int((a[:,:,2]<-.001).sum())
  if a[:,:,2].min()<worst:
   iy,ix=np.unravel_index(a[:,:,2].argmin(),(n,n));worst=float(a[iy,ix,2]);where=q+[ix*b,iy*b,0]
 r=dict(index=i,counts=count.tolist(),overlaps=err,boundary_hits=edge)
 print(r, (worst,where) if worst else '',flush=True)
 assert edge==0 and err==0
 assert all(count[1:len(json.load(open('records.json'))[i]['parts'])+1]>0)
 report.append(r);r['profiles']=[]
 def line(axis,o,lo,hi,expect=None):
  h=(hi-lo)/8192;u=np.eye(3)[axis];v=ids(grid(8192,1,o+(lo+.5*h)*u,h*u))[0]
  j=np.where(np.diff(v,prepend=-1)!=0)[0]
  seq=v[j].tolist();starts=np.round(lo+j*h,4).tolist()
  print(seq,starts[:28],flush=True)
  if expect:assert expect==seq,(i,expect,seq)
  r['profiles'].append(dict(axis='xyz'[axis],origin=o,span=[lo,hi],ids=seq,start_mm=starts))
  return np.array(starts)
 r['polar_tests']=[]
 def loops(yaxis,radius,zs,label,num):
  for z in zs:
   a=[0,z,0] if yaxis else [0,0,z]
   c=[0,0,radius] if yaxis else [0,radius,0]
   v=ids(grid(8192,1,a,[radius,0,0],c,True))[0]==label
   k=int(np.count_nonzero(v & ~np.roll(v,1)))
   assert k==num,(i,k,num,z)
  r['polar_tests'].append(dict(axis='y' if yaxis else 'z',radius_mm=radius,offsets_mm=zs,label=label,intervals=num))
 if i==0:loops(False,19.25,[-3,0,3],3,9)
 if i==2:
  loops(False,3.7,[-27,0,25],1,6)
  loops(False,7.395,[-27,0,25],2,10)
  loops(False,11.835,[-27,0,25],3,16)
 if i==4:loops(False,24,[-23,0,23],4,11)
 if i==7:
  loops(True,23,[-25,0,25],6,96)
  loops(True,14.2,[-20,5,15],7,16)
  loops(True,21,[-40,-39],2,8)
 if i==8:loops(True,96,[41,42,43],5,8)
 origin=[0,0,0]
 if i==0:
  t=line(0,origin,0,28,[0,1,0,3,0,2,0])
  assert np.allclose([2*t[1],2*t[-1],t[4]-t[3]],[25,52,7.938],atol=.01)
  t=line(2,[14,0,0],-10,10,[0,1,0]);assert abs(t[-1]-t[1]-15)<.01
  for a in np.arange(9)*2*np.pi/9:assert ids(grid(1,1,[19.25*np.cos(a),19.25*np.sin(a),0]))==3
 if i==1:
  t=line(1,origin,0,39,[1,2,3,4,5,6,7,8,0]);assert 9<=2*np.pi*t[-1]/25.4<=9.25
 if i==2:
  t=line(0,origin,0,16,[1,2,3,0]);assert abs(t[-1]*2-28.14)<.04
  for n,R,pitch,D,label in [(6,3.45,136,3.45,1),(10,7.395,-223,4.44,2),(16,11.835,311,4.44,3)]:
   assert 2*R*np.sin(np.pi/n)>=D-1e-6
   for z in [-31.,-14.,0.,21.,31.]:
    for a in 2*np.pi*(np.arange(n)/n+z/pitch):
     assert ids(grid(1,1,[R*np.cos(a),R*np.sin(a),z]))==label
 if i==3:
  t=line(1,origin,-35,36,[0,9,0,7,6,4,5,4,3,0]);assert abs(t[3]-t[2]-.8)<.011
 if i==4:line(0,origin,0,60,[0,2,4,2,1,0])
 if i==5:line(0,origin,0,76,[1,2,3,4,5,0])
 if i==6:line(0,origin,0,76)
 if i==7:line(1,origin,-50,50)
 if i==8:line(0,[0,-23,0],0,70,[0,1,0,3,4,0,1,0])
 if i==9:
  t=line(0,origin,0,12,[0,1,0,1,0]);assert abs(t[2]-t[1]-.1016)<.002 and abs(t[3]-t[1]-6.35)<.002
  line(2,origin,-8,8,[0,3,2,0,2,3,0])
json.dump(report,open('checks.json','w'),indent=2)

from volume import write
import tempfile,gzip
with tempfile.TemporaryDirectory() as folder:
 dst=Path(folder)/'test.nrrd'
 write(6,96,dst)
 a=np.frombuffer(gzip.decompress(dst.read_bytes().split(b'\n\n',1)[1]),'u1')
 assert a.size==96**3 and np.array_equal(np.unique(a),np.arange(5))
