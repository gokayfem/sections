"""Stream a sampled material ID volume. Usage: python volume.py 7 384 geode.nrrd"""
from render import *
import gzip
def write(i,n,path):
 s=Scene(i)
 h=P[i][0]*2.5/n
 b=-(n-1)*h/2
 f=ctx.simple_framebuffer((n,n),components=4,dtype='f4')
 names=['Empty']+[entry[0] for entry in json.load(open('records.json'))[i]['parts']]
 with open(path,'wb') as dst:
  hdr=['NRRD0005','type: uint8','dimension: 3','space dimension: 3','sizes: %d %d %d'%(n,n,n),'space directions: (%s,0,0) (0,%s,0) (0,0,%s)'%(h,h,h),'space origin: (%s,%s,%s)'%(b,b,b),'space units: "mm" "mm" "mm"','encoding: gzip','content: Synthetic material labels, nearest sampling']
  hdr+=['Label%d:=%s'%(k,v.replace('·','-')) for k,v in enumerate(names)]
  dst.write(('\n'.join(hdr)+'\n\n').encode('ascii','replace'))
  with gzip.GzipFile(fileobj=dst,mode='wb',compresslevel=4) as z:
   for k in range(n):
    s.draw(f,probe=(b,b,b+k*h),du=(h,0,0),dv=(0,h,0),mode=3)
    a=np.frombuffer(f.read(components=4,dtype='f4'),np.float32).reshape(n,n,4)
    z.write(np.where(a[:,:,0]<=0,a[:,:,1],0).astype('u1').tobytes())
 f.release()
 print('Spacing %.5f mm. Thin features can disappear. Use nearest-neighbour display.'%h)
if __name__=='__main__':write(int(sys.argv[1])-1,int(sys.argv[2]),sys.argv[3])
