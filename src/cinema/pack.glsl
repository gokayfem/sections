// Pack video-range BT.709 luma first, then interleaved half-resolution UV.
// Rows flipped for FFmpeg. Ten useful bits aligned high in each 16-bit word.
uniform sampler2D rgb;
uniform vec2 res;
uniform float tick;
out uint word;
void main(){
 vec2 xy=gl_FragCoord.xy;
 bool luma=xy.y<res.y;
 bool chromaU=int(xy.x)%2==0;
 vec2 p=luma?xy:vec2(2.*floor(xy.x*.5)+1.,(xy.y-res.y)*2.);
 vec3 c=clamp(texture(rgb,vec2(p.x,res.y-p.y)/res).rgb,0.,1.);
 float Y=dot(c,vec3(.2126,.7152,.0722));
 float a=luma?64.+876.*Y:512.+896.*(chromaU?(c.b-Y)/1.8556:(c.r-Y)/1.5748);
 float d=fract(52.982*fract(dot(xy+tick,vec2(.06711056,.00583715))))-.5;
 word=uint(floor(a+.5+d*(luma?1.37:1.)))*64u;
}
