from playwright.sync_api import sync_playwright
from pathlib import Path
import json
root=Path(__file__).resolve().parent
with sync_playwright() as pw:
 b=pw.chromium.launch(channel="chrome",args=['--use-angle=metal','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport={'width':1350,'height':850})
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((root/'Sections.html').as_uri())
 p.wait_for_timeout(900)
 print(p.evaluate('g.getParameter(g.getExtension("WEBGL_debug_renderer_info").UNMASKED_RENDERER_WEBGL)'),errors,flush=True)
 p.screenshot(path=str(root.parent/'browser.jpg'))
 p.evaluate('queue=()=>{}')
 result=[]
 for i in range(10):
  r=p.evaluate("""i=>{
    load(i);view.width=360;view.height=300;screen(360,300);
    const snap=()=>{
      let a=new Uint8Array(view.width*view.height*4);
      g.readPixels(0,0,360,300,g.RGBA,g.UNSIGNED_BYTE,a);return a;
    };
    const out=[];
    for(let cmd of ['mainCut','detail','map','macro']){
      $(cmd).click();pass=0;render(look);if(look==='studio')render(look);
      const a=snap();let bright=0;
      for(let j=0;j<a.length;j+=4)if(Math.max(a[j],a[j+1],a[j+2])>100)bright++;
      render(look,true);let mat=new Set(),px=0;
      let ids=snap();for(let j=0;j<ids.length;j+=4)if(ids[j]){mat.add(ids[j]);px++}
      out.push({cmd,bright,px,ids:[...mat].sort(),err:g.getError()})
    }
    return out}""",i)
  print(i,r,errors,flush=True);result.append(r)
  assert all(a['bright']>150 and a['px']>300 and a['err']==0 for a in r) and not errors
 (root/'browser.json').write_text(json.dumps(result,indent=2))
 p.reload()
 p.locator('nav button').nth(1).click()
 p.locator('#zz').click()
 p.locator('#face').click()
 p.wait_for_timeout(600)
 p.locator('canvas').click()
 assert p.evaluate('selected')==1
 p.locator('#flip').click();p.locator('#map').click()
 p.locator('#v6').fill('19');p.locator('#v6').press('Enter');p.wait_for_timeout(600)
 p.locator('canvas').click();assert p.evaluate('selected')==4
 p.locator('#macro').click();p.wait_for_function('pass>3',timeout=30000)
 with p.expect_download() as ev:p.locator('#save').click()
 assert ev.value.suggested_filename.endswith('png')
 p.locator('#reveal').click();p.wait_for_timeout(6200);assert p.evaluate('playing===0 && m[6]===1')
 p.set_viewport_size({'width':390,'height':844})
 p.screenshot(path=str(root.parent/'small.jpg'))
 p.evaluate("location.hash='1/macro'")
 p.wait_for_function('idx===0 && look==="studio" && pass>=2')
 assert p.evaluate('m[13]===3')
 import tempfile,shutil,sys,subprocess
 with tempfile.TemporaryDirectory() as d:
  dst=Path(d)/'src';shutil.copytree(root,dst)
  subprocess.run([sys.executable,str(dst/'starter.py')],check=True)
  p.goto((dst/'Sections.html').as_uri()+'#11/macro')
  p.wait_for_function('pass>=3')
  assert p.evaluate('idx===10 && g.getError()===0')
 assert not errors
 print('Interaction and starter checks passed',errors)
 b.close()
