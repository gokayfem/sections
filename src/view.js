'use strict';
const $=x=>document.getElementById(x), view=$('view'),g=view.getContext('webgl2',{antialias:false,preserveDrawingBuffer:true,alpha:false});
function failure(e){$('error').hidden=false;$('error').textContent=String(e)}
window.onerror=failure;
if(!g)throw Error("WebGL 2 is unavailable. Open this file in a browser with hardware acceleration.");
const floating=g.getExtension('EXT_color_buffer_float');
if(!floating){$('studio').disabled=true;$('studio').title='Floating point rendering unavailable'}
const rad=Math.PI/180, cap=(a,b,c)=>Math.max(b,Math.min(c,a)),two=i=>String(i+1).padStart(2,'0');
const unit=(a,b)=>[Math.sin(a*rad)*Math.cos(b*rad),Math.sin(b*rad),Math.cos(a*rad)*Math.cos(b*rad)];
const colors=['#12191e','#78bccc','#dc8a59','#e7c875','#be79a5','#4f88c8','#92c389','#b99eda','#ed665d','#ede9cf','#67cfb0','#99a4ba'];
const rgb=colors.flatMap(c=>[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255));
const src=A.glsl,progs={};
function shader(type,code){
 const s=g.createShader(type);g.shaderSource(s,'#version 300 es\nprecision highp float;precision highp int;precision highp sampler3D;precision highp sampler2D;\n'+code);
 g.compileShader(s);if(!g.getShaderParameter(s,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(s));return s
}
const vert=shader(g.VERTEX_SHADER,src.vertex);
function prog(type){
 const key=type+(type==='resolve'?'':idx);
 if(!progs[key]){
 let code=type==='resolve'?src.resolve:(type==='studio'?'#define TACTILE\n':'')+src.common+src[idx]+(type==='studio'?src.light.split('void main()')[0]+src.photo:src.light);
 const f=shader(g.FRAGMENT_SHADER,code),p=g.createProgram();g.attachShader(p,vert);g.attachShader(p,f);g.linkProgram(p);
 if(!g.getProgramParameter(p,g.LINK_STATUS))throw Error(g.getProgramInfoLog(p));
 g.deleteShader(f);progs[key]=p
 }
 let p=progs[key];g.useProgram(p);return name=>g.getUniformLocation(p,name)
}
const pixels=new Uint8Array(64**3*4);
for(let j=0;j<pixels.length;j++){
 let v=j+47;for(let k=0;k<2;k++)v=Math.imul(v^(v>>>16),0x45d9f3b);pixels[j]=v^(v>>>16)
}
function texture(t,f){let b=g.createTexture();g.bindTexture(t,b);for(let k of [g.TEXTURE_MAG_FILTER,g.TEXTURE_MIN_FILTER])g.texParameteri(t,k,f);return b}
texture(g.TEXTURE_3D,g.LINEAR);g.texImage3D(g.TEXTURE_3D,0,g.RGBA8,64,64,64,0,g.RGBA,g.UNSIGNED_BYTE,pixels);
const accum=texture(g.TEXTURE_2D,g.NEAREST),buf=g.createFramebuffer();
let size='',idx,S,m,look='live',selected=0,pass=0,dragTime=-1,playing=0,dirty=true,waiting=false,setLens=false,fence=null;
function screen(w,h){g.viewport(0,0,w,h)}
function draw(){g.drawArrays(g.TRIANGLES,0,3)}
function initView(quick){
 let w=view.clientWidth,h=view.clientHeight;
 let ratio=quick?Math.min(1,620/Math.sqrt(w*h)):Math.min(2.2,Math.max(devicePixelRatio,1.55), (look==='studio'?1370:1910)/Math.sqrt(w*h));
 w=Math.round(w*ratio);h=Math.round(h*ratio);
 if(w!==view.width||h!==view.height){view.width=w;view.height=h;pass=0}
 screen(w,h)
}
function render(kind,picking=false){
 let w=view.width,h=view.height,photo=kind==='studio'&&!picking,map=kind==='map';
 const loc=prog(photo?'studio':'live');
 let [a,b,r,z,c,d,x,X,Y,F,I,L,G,K]=m;
 if(map){a=c;b=d;K=0}
 g.uniform2f(loc('res'),w,h);g.uniform2f(loc('pan'),X,Y);
 g.uniform4f(loc('cam'),a*rad,b*rad,r*rad,z);
 g.uniform4f(loc('plane'),...unit(c,d),x/S);
 g.uniform1i(loc('mode'),map?(picking?5:4):(picking?2:0));
 g.uniform1i(loc('focus'),selected);g.uniform1i(loc('keep'),K);
 g.uniform1f(loc('scale'),S);g.uniform3fv(loc('keyColor[0]'),rgb);
 if(!photo){draw();return}
 g.uniform1f(loc('focal'),F);g.uniform1f(loc('iris'),I);
 g.uniform1f(loc('lightTurn'),L*rad);g.uniform1f(loc('passNo'),pass);
 g.bindFramebuffer(g.FRAMEBUFFER,buf);
 if(size!==w+'x'+h){
 g.bindTexture(g.TEXTURE_2D,accum);g.texImage2D(g.TEXTURE_2D,0,g.RGBA16F,w,h,0,g.RGBA,g.HALF_FLOAT,null);
 g.framebufferTexture2D(g.FRAMEBUFFER,g.COLOR_ATTACHMENT0,g.TEXTURE_2D,accum,0);
 if(g.checkFramebufferStatus(g.FRAMEBUFFER)!==g.FRAMEBUFFER_COMPLETE)throw Error('Studio framebuffer unavailable');
 size=w+'x'+h
 }
 g.bindTexture(g.TEXTURE_2D,null);
 if(!pass)g.clear(g.COLOR_BUFFER_BIT);
 g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE);draw();g.disable(g.BLEND);
 g.bindFramebuffer(g.FRAMEBUFFER,null);g.bindTexture(g.TEXTURE_2D,accum);
 const u=prog('resolve');g.uniform1f(u('exposure'),G/++pass);g.uniform2f(u('res'),w,h);draw()
}
function step(t){
 waiting=false;
 if(fence){if(g.clientWaitSync(fence,0,0)===g.TIMEOUT_EXPIRED){queue();return}
 g.deleteSync(fence);fence=null}
 if(playing){
 const u=cap((t-playing)/5700,0,1),v=u*u*(3-2*u),p=A.presets[idx];
 m[6]=p[8]+(p[7]-p[8])*v;m[0]=p[1]+27*(1-v);m[3]=p[4]*(.91+.09*v);
 if(u===1)stop();sync()
 }
 const quick=playing||t-dragTime<180;
 initView(quick);
 if(dirty||quick){pass=0;dirty=false}
 render(quick&&look==='studio'?'live':look);
 $('status').textContent=setLens?'Click a surface to focus':selected?A.records[idx].parts[selected-1][0]+'   ·   Esc to clear':look==='map'?'Plane only   ·   Drag to pan':look==='studio'&&!quick?'Studio   ·   '+pass+' / 96 samples':'Drag to orbit   ·   Scroll to zoom   ·   Click to identify';
 const map=look==='map';$('bar').hidden=!map;
 if(map){
 const density=m[3]*Math.min(view.clientWidth,view.clientHeight)/(2*S),len=85/density,b=10**Math.floor(Math.log10(len)),l=b*(len/b>5?5:len/b>2?2:1);
 $('bar').style.width=l*density+'px';$('bar').textContent=l+' mm'
 }
 fence=g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE,0);g.flush();
 if(quick||look==='studio'&&pass<96)queue()
}
function queue(){if(!waiting){waiting=true;requestAnimationFrame(step)}}
function changed(quick=false){dragTime=quick?performance.now():-9999;dirty=true;queue()}
function stop(){playing=0;$('reveal').textContent='▶ Reveal'}
function active(el,on){el.classList.toggle('active',!!on)}
function text(id,value){$(id).textContent=value}
function sync(){
 for(const i of [4,5,6]){
 $('s'+i).value=m[i];$('v'+i).value=+m[i].toFixed(3)
 }
 for(const k of ['live','studio','map'])active($(k),k===look)
 const retain=A.macro[idx][13],on=m[13]&&look!=='map';
 $('keepRow').hidden=!retain||look==='map';
 if(retain){text('keepBtn','Keep '+(idx===0?'balls':'coil')+' whole');active($('keepBtn'),on)}
 $('studioopts').hidden=look!=='studio';
 $('lights').value=m[11];$('gain').value=m[12]*100;$('blur').value=m[10]*1000;
 active($('lens'),setLens);
 text('mark',two(idx)+'   /   '+(on?(idx===0?'Balls uncut':'Coil uncut'):look==='map'?'Plane only':'Reconstruction'))
}
function tab(name){
 const notes=name==='notes';active($('notes'),notes);active($('key'),!notes);
 $('record').hidden=!notes;$('anatomy').hidden=notes
}
function choose(n){
 selected=n;
 const el=$('parts');el.replaceChildren();
 A.records[idx].parts.forEach(([name,line],j)=>{
 const b=document.createElement('button');b.innerHTML='<i class="dot" style="background:'+colors[j+1]+'"></i>'+name+(n===j+1?'<small>'+line+'</small>':'');
 b.onclick=()=>{stop();choose(selected===j+1?0:j+1)};active(b,n===j+1);el.append(b)
 });
 if(n){tab('key');const b=el.children[n-1];if(innerWidth>820)b.scrollIntoView({block:'nearest'})}
 changed()
}
function preset(name){
 stop();setLens=false;
 m=[...A.presets[idx].slice(1,8),0,0,0,0,0,1,0];
 if(name==='detail')m.splice(0,9,...A.records[idx].detail);
 if(name==='macro'){m=A.macro[idx].slice();look=floating?'studio':'live';tab('key')}
 else look='live';
 sync();choose(0);$('info').scrollTop=0
}
function load(i){
 idx=(i+A.records.length)%A.records.length;S=A.presets[idx][0];
 for(const pre of ['s','v']){$(pre+6).min=-1.48*S;$(pre+6).max=1.48*S}
 const r=A.records[idx],[title,tag,line]=A.chapters[idx];
 text('name',title);text('tag',tag);text('num','Object   '+two(idx)+'   /   '+A.records.length);text('story',line);
 $('record').innerHTML=[['Measured','No physical specimen measured or scanned.'],['Documented',r.documented],['Reconstructed',r.model],['Conjectural & omitted',r.unknown],['References','Original geometry and finishes. Linked publications remain with their owners.']].map(([a,b])=>'<span class="mini">'+a+'</span><p>'+b+'</p>').join('')+r.links.map(([a,b])=>'<a target="_blank" rel="noreferrer" href="'+b+'">'+a+' ↗</a>').join('');
 [...$('rail').children].forEach((b,n)=>active(b,n===idx));$('rail').children[idx].scrollIntoView({block:'nearest',inline:'nearest'});
 preset('mainCut')
}
A.chapters.forEach(([title],i)=>{
 const b=document.createElement('button');b.title=title;b.ariaLabel=title;b.innerHTML='<img alt="" src="data:image/jpeg;base64,'+A.icons[i]+'"><span>'+two(i)+'</span>';
 b.onclick=()=>load(i);$('rail').append(b)
});
for(let [i,mx,label] of [[6,1,'Offset · mm'],[4,180,'Yaw · °'],[5,90,'Tilt · °']]){
 const div=document.createElement('div');
 div.innerHTML='<label>'+label+' <input id="v'+i+'" type="number" step="any"></label><input aria-label="'+label+'" id="s'+i+'" type="range" step="any">';
 $('controls').append(div);
 for(let pre of ['v','s']){
 let el=$(pre+i);el.min=-mx;el.max=mx;
 el[pre==='s'?'oninput':'onchange']=()=>{stop();m[i]=cap(+el.value,+el.min,+el.max);sync();changed(pre==='s')}
 }
}
for(const n of ['key','notes'])$(n).onclick=()=>tab(n);
for(const n of ['mainCut','detail','macro'])$(n).onclick=()=>preset(n);
for(const n of ['live','studio','map'])$(n).onclick=()=>{stop();setLens=false;look=n;tab('key');if(n==='map'){m[7]=m[8]=0;if(m[6]>=1.47*S)m[6]=0}sync();changed()};
function alter(fn){stop();fn();sync();changed()}
$('reveal').onclick=()=>{if(playing){stop();changed();return}
 preset('mainCut');playing=performance.now();text('reveal','Ⅱ Pause');queue()};
$('whole').onclick=()=>alter(()=>{if(look==='map')look='live';m[6]=1.48*S;m[3]=A.presets[idx][4]*.91;m[7]=m[8]=0;choose(0)});
$('face').onclick=()=>alter(()=>{m[0]=m[4];m[1]=m[5];m[2]=m[7]=m[8]=0});
$('flip').onclick=()=>alter(()=>{m[4]+=m[4]<0?180:-180;m[5]*=-1;m[6]*=-1;m[0]+=180;m[1]*=-1;m[7]=m[8]=0});
for(let [j,n] of ['xx','yy','zz'].entries())$(n).onclick=()=>alter(()=>{m[4]=j===0?90:0;m[5]=j===1?90:0;m[6]=0;m[0]=m[4]+13;m[1]=m[5]+(j===1?-12:12);m[2]=m[7]=m[8]=0;m[3]=.79});
$('clear').onclick=()=>choose(0);
$('keepBtn').onclick=()=>alter(()=>{m[13]=m[13]?0:A.macro[idx][13]});
for(const [n,i,div] of [['lights',11,1],['gain',12,100],['blur',10,1000]])$(n).oninput=()=>{m[i]=+$(n).value/div;changed(true)};
$('lens').onclick=()=>alter(()=>{setLens=!setLens});
$('save').onclick=()=>view.toBlob(b=>{let a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='Section-'+two(idx)+'.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000)});
function zoom(v){stop();m[3]=cap(m[3]*v,.32,14);changed(true)}
$('plus').onclick=()=>zoom(1.23);$('minus').onclick=()=>zoom(1/1.23);
view.onwheel=e=>{e.preventDefault();zoom(Math.exp(-cap(e.deltaY*.0025,-.3,.3)))};
view.oncontextmenu=e=>e.preventDefault();
function pick(e){
 let rect=view.getBoundingClientRect();
 let x=Math.floor((e.clientX-rect.left)*view.width/rect.width),y=view.height-1-Math.floor((e.clientY-rect.top)*view.height/rect.height);
 g.enable(g.SCISSOR_TEST);g.scissor(x,y,1,1);render(look,true);
 const q=new Uint8Array(4);g.readPixels(x,y,1,1,g.RGBA,g.UNSIGNED_BYTE,q);g.disable(g.SCISSOR_TEST);
 if(setLens&&q[0]){m[9]=(q[1]/255-.5)/.31;if(!m[10])m[10]=.05;setLens=false;sync();changed()}
 else choose(q[0]===selected?0:q[0])
}
const pointers=new Map();let moved=0;
view.onpointerdown=e=>{stop();moved=pointers.size?100:0;view.setPointerCapture(e.pointerId);pointers.set(e.pointerId,e)};
view.onpointermove=e=>{
 let a=pointers.get(e.pointerId);if(!a)return;
 let dx=e.clientX-a.clientX,dy=e.clientY-a.clientY;
 moved+=Math.abs(dx)+Math.abs(dy);
 if(pointers.size>1){
 let b=[...pointers.values()].find(t=>t!==a);
 const len=t=>Math.hypot(t.clientX-b.clientX,t.clientY-b.clientY)+1;
 zoom(len(e)/len(a));dx*=.5;dy*=.5
 }
 pointers.set(e.pointerId,e);
 if(e.altKey)m[2]+=dx*.4;
 else if(e.shiftKey||e.buttons===2||look==='map'||pointers.size>1){
 let k=2/(Math.min(view.clientWidth,view.clientHeight)*m[3]);m[7]-=dx*k;m[8]+=dy*k
 }else{
 let t=rad*m[2];m[0]-=.38*(dx*Math.cos(t)+dy*Math.sin(t));m[1]=cap(m[1]+.38*(dy*Math.cos(t)-dx*Math.sin(t)),-90,90)
 }
 changed(true)
};
view.onpointerup=e=>{pointers.delete(e.pointerId);if(moved<4&&e.button===0)pick(e)};
view.onpointercancel=e=>pointers.delete(e.pointerId);
document.onkeydown=e=>{
 if(e.target.tagName==='INPUT')return;
 if(e.key==='ArrowRight')load(idx+1);if(e.key==='ArrowLeft')load(idx-1);
 if(e.code==='Space'){e.preventDefault();$('reveal').click()}
 if(e.key==='Escape'){setLens=false;sync();choose(0)}
 if(e.key.toLowerCase()==='r')preset('mainCut')
};
window.onresize=()=>changed(true);
function fromHash(){
 const [object,cut,pose]=location.hash.slice(1).split('/');
 const i=Number(object);
 tab('key');load(Number.isInteger(i)&&i>0&&i<=A.records.length?i-1:Math.min(6,A.records.length-1));
 if(['detail','macro'].includes(cut))preset(cut)
 if(cut==='frame'&&pose&&pose.length<350){
  const f=pose.split(',').map(Number),bounds=[360,90,360,14,180,90,1.48*S,2,2,1.45,.15,180,1.8,10];
  if(f.length===14&&f.every((n,k)=>Number.isFinite(n)&&Math.abs(n)<=bounds[k])&&
      f[3]>=.32&&f[10]>=0&&f[12]>.29&&(!f[13]||f[13]===A.macro[idx][13])){
   m=f;sync();changed()
  }
 }
}
window.onhashchange=fromHash;fromHash();
