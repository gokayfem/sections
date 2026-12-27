uniform sampler2D source,caption;
uniform vec2 res;
uniform float gain,aperture,focal,inv,lights,ink,slide,shade;
out vec4 frag;
vec3 film(vec3 v){
 v=max(vec3(0),v);
 return pow(clamp((v*(2.51*v+.03))/(v*(2.43*v+.59)+.14),0.,1.),vec3(.446));
}
void main(){
 vec2 uv=gl_FragCoord.xy/res,u=uv*2.-1.;
 vec4 sample0=textureLod(source,uv,0.)*inv;
 // A disc gather on progressively filtered mip levels. CoC units are screen height.
 float dz=abs(sample0.a-focal);
 float radius=min(.018,aperture*dz)*res.y;
 if(sample0.a< -1.5)radius=min(2.1,radius);
 float lod=max(0.,log2(max(radius,1.)*.46));
 vec3 v=sample0.rgb;
 if(radius>.55){
 vec3 sum=vec3(0.);
 for(int k=0;k<16;++k){
 float j=float(k),t=j*2.399963;
 vec2 d=radius*sqrt((j+.5)/16.)*vec2(cos(t),sin(t))/res;
 sum+=textureLod(source,uv+d,lod).rgb;
 }
 v=mix(v,sum*inv/16.,smoothstep(.55,1.35,radius));
 }
 v=mix(v,textureLod(source,uv,1.).rgb*inv,.16*(1.-smoothstep(0.,2.,radius)));
 // Soft highlight halation, film shoulder and optical falloff.
 vec3 aura=textureLod(source,uv,log2(res.y*.014)).rgb*inv;
 v+=.036*max(aura-vec3(.19),0.);
 v*=gain*.83*exp(-.29*dot(u,u));
 vec3 c=film(v);
 c=(c-.018)*1.022;
 c*=1.-shade*(1.-smoothstep(.12,.48,uv.x));
 vec4 text=texture(caption,vec2(uv.x,1.-uv.y-slide));
 frag=vec4(lights*mix(c,text.rgb,ink*text.a),1.);
}
