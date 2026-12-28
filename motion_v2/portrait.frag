#version 330
in vec3 N,P,C,Q;
out vec4 frag;
uniform vec3 cam,root,footL,footR;
uniform sampler2D faceA,faceB;
uniform mat4 sunMatrix;
uniform sampler2DShadow shadows;
uniform vec3 sun;
uniform float storm;

float gauss(vec2 p){return exp(-dot(p,p));}
float hash21(vec2 q){
 vec3 p=fract(vec3(q.xyx)*vec3(.1031,.1030,.0973));
 p+=dot(p,p.yzx+33.33);
 return fract((p.x+p.y)*p.z);
}
float valueNoise(vec2 p){
 vec2 a=floor(p), b=fract(p);
 b=b*b*(3.-2.*b);
 return mix(mix(hash21(a),hash21(a+vec2(1,0)),b.x),
            mix(hash21(a+vec2(0,1)),hash21(a+vec2(1)),b.x),b.y);
}
vec3 portrait(vec3 bind, float blue){
 // Coordinates are in the rest mesh, not projected screen space.
 // Eyelid occlusion masks out the reference pupils. The eye rotates independently.
 vec3 q=vec3(abs(bind.x),bind.y,bind.z);
 float x=q.x,y=q.y,z=q.z;
 float end=mix(.069,.063,blue);
 vec3 base=mix(vec3(.66,.387,.253),vec3(.76,.559,.46),blue);
 float depth=mix(.094,.053,smoothstep(.01,.077,x));
 float weight=smoothstep(depth,depth+.022,z)*(1.-smoothstep(end,end+.012,x))*smoothstep(1.388,1.412,y);
 float below=max(1.519-y,0.);
 vec2 uv=vec2(1288.+387.+bind.x*2010.,375.+(1.519-y)*2000.-bind.x*64.);
 vec2 uvB=vec2(257.+bind.x*1490.-max(z-.14,0.)*698.,747.+(1.519-y)*1540.-bind.x*84.);
 vec3 albedo=mix(texture(faceA,uv/vec2(2048,1152)).rgb,texture(faceB,uvB/vec2(2048,1152)).rgb,blue);
 float lid=gauss((q.xy-vec2(.031,1.519))/vec2(.019,.006));
 albedo=mix(albedo,base*.7,smoothstep(.15,.64,lid));
 base=mix(base,albedo,weight*.91);
 float brow=1.536+.005*sin((x-.011)*77.)-.008*smoothstep(.044,.061,x);
 float edge=abs(y-brow)+max(.009-x,0.)+max(x-.051,0.);
 base=mix(base,vec3(.065,.045,.037),blue*.7*(1.-smoothstep(.0009,.004,edge)));
 if(y>1.574-.025*smoothstep(.042,.08,x) || (z<.024 && y>1.394))
  base=vec3(.042,.034,.029);
 return base;
}
void main(){
 vec3 n=normalize(N),v=normalize(cam-P);
 vec3 c=C;
 float alpha=1.;float gloss=.08,rough=24.,skin=0.,metal=0.;
 vec2 uv=Q.xy+Q.z*vec2(.31,.63);
 float grain=hash21(floor(uv*1630.))-.5;
 if(C.r< -1.5){
   // A radial height field for the funnel. Advection accelerates near the throat.
   float r=Q.x, theta=Q.y, t=Q.z;
   vec2 flow=vec2(4.*r+t*.9,theta-1.75*log(.3+r)-2.4*t/(.67+r));
   vec2 arc=vec2(sin(flow.y),cos(flow.y))*(1.+r)*3.5;
   float foam=valueNoise(arc+flow.x*2.)+.42*valueNoise(5.*arc+flow.x*5.);
   float fleck=valueNoise(arc*22.+flow.x*17.);
   float streak=sin(flow.x*12.+foam*3.2)+.52*fleck;
   c=mix(vec3(.172,.104,.059),vec3(.644,.583,.51),.38*foam+.086*streak);
   c=mix(c,vec3(.95,.917,.87),smoothstep(1.44,2.23,foam+.53*streak+fleck*.32));
   c*=smoothstep(.05,.75,r);
   alpha=.81*(1.-smoothstep(.67,2.16,r));
   c*=.96;
   gloss=.096;
 }else if(C.r<-.5){
  float blue=C.g;
  float x=abs(Q.x),y=Q.y,z=Q.z;
  vec3 leather=vec3(.22,.121,.069);
  vec3 tunic=mix(vec3(.102,.195,.134),vec3(.052,.176,.234),blue);
  if(y>1.371 || (x>.423 && z>.166)){
   skin=1.;
   c=portrait(Q,blue);
   if(y<1.38)c=mix(vec3(.58,.317,.208),vec3(.76,.567,.49),blue);
   c+=.035*grain;
   gloss=.125;
  }else{
   c=mix(tunic*.72,tunic,valueNoise(uv*55.));
   if(y<.85 && x<.32)c*=.64;
   if(y<.37)c=leather*.7;
   if(x>.345 && z>.04){
    c=leather;
    if(mod(z,.035)<.004)c=vec3(.53,.334,.168);
   }
   c+=.033*grain;
  }
 }else if(C.b<-.5){
  // Displaced water, animated short ripples and broken crests.
  float clock=Q.y;
  vec2 w=P.xz*vec2(2.,4.)-vec2(.21,.92)*clock;
  float wave=valueNoise(w*2.)+.5*valueNoise(w*6.1)+.23*valueNoise(w*12.);
  float fine=valueNoise(w*27.+wave);
  n=normalize(n+vec3(.26*(fine-.5),0.,.34*(wave-.86)));
  float fres=pow(1.-clamp(dot(v,n),0.,1.),3.);
  c=mix(vec3(.042,.138,.157),vec3(.62,.688,.701),.05+.78*fres+.08*fine);
  float crest=smoothstep(.028,.089,C.r+.028*(wave-.89)+.023*(fine-.5));
  c=mix(c,vec3(.72,.815,.838),crest*(.4+.51*fine));
  gloss=.72;rough=90.;
 }else if(C.g<-.5){
  vec2 u=P.xz;
  c=vec3(.255,.223,.185)*(.57+.4*valueNoise(u*14.)+.23*valueNoise(u*67.));
  c*=1.-.54*gauss((u-root.xz-vec2(.26,-.17))/vec2(.62,.35));
  c*=1.-.8*gauss((u-footL.xz-vec2(0,.05))/vec2(.095,.16));
  c*=1.-.8*gauss((u-footR.xz-vec2(0,.05))/vec2(.095,.16));
 }else if(C.r>1.5){
  // Costume meshes encode their own UV parameterization in Q.
  vec3 bronze=vec3(.573,.331,.153);
  if(C.r<2.5){
   float fold=sin(Q.x*157.+Q.y*4.);
   c=vec3(.102,C.g,C.b)*(.86+.14*fold+.085*cos(561.*Q.y)+.13*grain);
   if(Q.y<.035||Q.y>.983)c=mix(c,bronze,.67);
   gloss=.065;
  }else if(C.r<3.5){
   c=mix(bronze,vec3(.46,.61,.62),C.g)*(.63+.34*valueNoise(uv*64.)+.18*grain);
   float a=abs(fract(Q.x*36.)-.5)+abs(Q.y-.5);
   if(abs(a-.32)<.053||abs(Q.y-.5)>.419)c*=1.56;
   gloss=.54;rough=38.;metal=.58;
  }else{
   c=vec3(.042,.032,.026)*(.75+.61*valueNoise(vec2(uv.x*250.,uv.y*6.)));
   gloss=.11;rough=56.;
  }
 }else if(C.r>.7 && C.g>.68 && C.b>.62 && C.r<.9){
  c*=.74;
 }else if(C.r>.7 && C.b<.26){metal=.64;gloss=.54;c*=.71+.16*grain;}
 vec3 sp=(sunMatrix*vec4(P+n*.0021,1.)).xyz*.5+.5;
 float visible=0.;
 for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)
  visible+=texture(shadows,sp+vec3(vec2(i,j)/1536.,-.00056))/9.;
 if(any(greaterThan(abs(sp.xy-.5),vec2(.497))))visible=1.;
 vec3 fill=mix(vec3(.38,.409,.46),vec3(.31,.403,.483),storm);
 vec3 key=mix(vec3(.97,.76,.52),vec3(.75,.864,.987),storm);
 float lambert=dot(n,sun);
 float diffuse=clamp((lambert+.16)/1.16,0.,1.);
 float rim=pow(1.-abs(dot(n,v)),2.6)*max(0.,dot(n,normalize(vec3(.68,.39,-.72))));
 float spec=gloss*pow(max(0.,dot(n,normalize(v+sun))),rough);
 vec3 lit=c*(fill+.11*n.y+key*visible*diffuse);
 lit+=mix(vec3(.98,.685,.397),vec3(.54,.84,1.),storm)*rim*.76;
 lit+=spec*visible*mix(key,c,metal);
 lit+=skin*vec3(.065,.018,.009)*max(0.,1.-abs(lambert));
 float mist=smoothstep(3.,17.,length(P-cam));
 lit=mix(lit,vec3(.353,.407,.43),mist*.65);
 frag=vec4(lit,alpha);
}
