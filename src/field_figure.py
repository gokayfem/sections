"""Rebuild the three-panel filter figure from the actual viewer shader."""
from render import *
from PIL import ImageDraw,ImageFont
colors=['12191e','78bccc','dc8a59','e7c875','be79a5','4f88c8','92c389','b99eda','ed665d','ede9cf','67cfb0','99a4ba']
s=Scene(7)
s.p['keyColor'].write(np.array([[c/255 for c in bytes.fromhex(x)] for x in colors],dtype='f4').tobytes())
f=ctx.simple_framebuffer((1200,1200))
out=Image.new('RGB',(1800,712),'#111618')
d=ImageDraw.Draw(out)
def font(n):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
slices=[
 ('Exterior','The bowl encloses the folded paper.',[34,38,7,.72,0,90,50],0),
 ('Cut at Y = +7 mm','The view includes parts behind the cut.',[34,61,7,.92,0,90,7],0),
 ('Material at Y = +7 mm','Paper in green, tube in violet, air in black.',[0,90,0,1.04,0,90,7],4)]
for j,(title,sub,m,mode) in enumerate(slices):
 im=s.image(f,m,mode=mode)
 out.paste(im.resize((598,598),Image.Resampling.LANCZOS),(600*j+1,0))
 x=600*j+19
 d.text((x,614),title,font=font(30),fill='#f4ac75')
 d.text((x,659),sub,font=font(25),fill='#d8e3e7')
out.save('../docs/sections.jpg',quality=96,subsampling=0)
