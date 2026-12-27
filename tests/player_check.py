"""Open the offline player in Chrome, seek into every shot and follow a frame link."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='chrome',args=['--use-angle=metal','--enable-unsafe-swiftshader'])
 ctx=b.new_context()
 p=ctx.new_page();errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto(Path(sys.argv[1]).resolve().as_uri())
 p.wait_for_function('movie.readyState>=1')
 assert p.evaluate('Math.abs(movie.duration-80)<.1')
 for j in range(22):
  p.select_option('#cue',str(j))
  p.wait_for_function('!movie.seeking && movie.readyState>=2')
  p.wait_for_timeout(80)
  assert p.evaluate('Number(menu.value)')==j,(j,p.evaluate('movie.currentTime'))
  assert bool(p.locator('#go').get_attribute('href'))==(j<21)
 p.select_option('#cue','12')
 p.wait_for_function('!movie.seeking')
 with ctx.expect_page() as tab:p.locator('#go').click()
 v=tab.value;v.wait_for_load_state()
 assert v.evaluate('idx===7&&m[5]===9&&m[6]===1&&m[3]>2')
 # Drive the actual hash parser through every address in order.
 poses=p.evaluate('frames.filter(f=>f[2]!==null)')
 count=v.evaluate("""poses=>{
  const loadReal=load;
  load=i=>{idx=i;S=A.presets[i][0];m=[]};sync=changed=tab=()=>{};
  const test=new Function('location','('+fromHash.toString()+')()');
  for(const [j,n,pose] of poses){
   test({hash:'#'+n+'/frame/'+pose.join(',')});
   if(m.join()!==pose.join())throw Error('Pose rejected in shot '+j);
  }
  return poses.length
 }""",poses)
 assert count==1800 and not errors
 print('22 seeks, live viewer link and 1,800 pose addresses passed.')
 b.close()
