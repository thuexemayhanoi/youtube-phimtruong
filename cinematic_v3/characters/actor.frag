#version 330
in vec3 N,P,C,Q;
out vec4 frag;
uniform vec3 cam,root,footL,footR;
uniform sampler2D faceA,faceB;
uniform mat4 sunMatrix;
uniform sampler2DShadow shadows;
uniform vec3 sun;
uniform float storm,flash,warmth,clock;
uniform vec3 ankleA,ankleB;
uniform sampler2D river,earth;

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
 float end=mix(.071,.064,blue);
 vec3 base=mix(vec3(.58,.303,.196),vec3(.71,.494,.407),blue);
 float depth=mix(.099,.035,smoothstep(.015,.071,x));
 float weight=smoothstep(depth,depth+.013,z)*(1.-smoothstep(end,end+.007,x))*smoothstep(1.388,1.406,y);

 float eye=gauss((q.xy-vec2(.031,1.519))/vec2(.018,.008));
 vec2 uv=vec2(1674.+bind.x*(2010.+smoothstep(.046,.075,x)*90.),375.+(1.519-y)*2012.-bind.x*64.);
 vec2 uvB=vec2(257.+bind.x*1460.-max(z-.14,0.)*698.,747.+(1.519-y)*1538.-bind.x*84.);
 vec3 albedo=mix(texture(faceA,uv/vec2(2048,1152)).rgb,texture(faceB,uvB/vec2(2048,1152)).rgb,blue);
 // Do not bake pupil motion into the face. Leave kohl at the lash line.
 albedo=mix(albedo,base*.46,smoothstep(.15,.69,eye));
 base=mix(base,albedo,weight*.97);
 float beard=1.-smoothstep(1.406,1.427,y-.047*smoothstep(.021,.07,x));
 float stubble=valueNoise(vec2(x*1160.,y*520.));
 base=mix(base,vec3(.052,.036,.029),(.71+.25*stubble)*beard*(1.-blue)*smoothstep(.059,.104,z)*smoothstep(1.39,1.408,y));
 // Soft hairline with scattered roots along the temples.
 float hairline=1.588-.043*smoothstep(.043,.087,x)+.004*valueNoise(vec2(x*800.,y*40.));
 if(y>hairline-.012 || (z<.015 && y>1.446)){
  float strand=valueNoise(vec2(atan(q.x,q.z-.03)*73.,y*50.));
  base=mix(base,vec3(.047,.036,.032)*(.67+.9*strand),z<.015?1.:smoothstep(hairline-.012,hairline,y));
 }
 return base;
}
float contact(vec3 ankle){
 return gauss((P.xz-ankle.xz-vec2(0,.044))/vec2(.09,.15))*exp(-9.*max(0.,ankle.y-P.y-.064));
}
// Water proxy reflection. Intersect the reflected view ray with the two
// upright volumes and attenuate behind broken crests and roughness.
float reflectedActor(vec3 anchor,vec3 ray){
 float d=dot(anchor.xz-P.xz,ray.xz)/max(.08,dot(ray.xz,ray.xz));
 vec3 q=P+max(0.,d)*ray-anchor;
 return smoothstep(0.,.13,d)*(1.-smoothstep(.07,.34,length(q.xz)))*
  smoothstep(-.1,.15,q.y)*(1.-smoothstep(1.28,1.67,q.y));
}
vec3 tile(vec2 p){
 vec2 u=abs(fract(p)*2.-1.);
 return textureGrad(earth,vec2(.003,.817)+u*vec2(.236,.181),dFdx(p)*.38,dFdy(p)*.38).rgb;
}
vec3 wardrobe(vec2 a,vec2 b,float blue){
 return mix(texture(faceA,(vec2(129.,100.)+a)/vec2(2048.,1152.)).rgb,
       texture(river,(vec2(48.,95.)+b)/vec2(2048.,1152.)).rgb,blue);
}
void main(){
 vec3 n=normalize(N),v=normalize(cam-P);
 vec3 c=C;
 float alpha=1.;float gloss=.08,rough=24.,skin=0.,metal=0.;
 vec2 uv=Q.xy+Q.z*vec2(.31,.63);
 float grain=hash21(floor(uv*1630.))-.5;
 if(C.r< -2.5){
   // Emergent mountain. Q carries local stone colour sampled on the ridges.
   vec2 slope=P.xy+P.z*vec2(.47,.79);
   float bedding=valueNoise(slope*vec2(7.,26.));
   float lichen=valueNoise(slope*15.+bedding);
   float roughness=valueNoise(slope*73.);
   float quartz=valueNoise(slope*188.);
   vec3 fissure=vec3(.47*(roughness-.5),.44*(bedding-.5),.38*(quartz-.5));
   n=normalize(n+fissure);
   c=Q*(.71+.34*bedding+.22*quartz+.21*roughness);
   c*=mix(.58,1.,smoothstep(.14,.57,lichen+.12*quartz));
   c=mix(c,vec3(.158,.179,.094),.48*smoothstep(.57,.89,lichen));
   gloss=.038+.061*roughness;
   rough=58.;
 }else if(C.r< -1.5){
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
  vec3 flesh=mix(vec3(.616,.332,.217),vec3(.75,.551,.452),blue);
  float chestU=clamp(Q.x,-.127,.13);
  if(y>1.374 || (x>.431 && z>.168)){
   skin=1.;
   c=y>1.374?portrait(Q,blue):flesh;
  }else if(y<.151){
   // Sandals follow the animated foot, with a narrow heel and crossed ties.
   float strap=abs(abs(z-.093)-abs(x-.18)*.67);
   c=(strap<.009 || abs(y-.088)<.009 || y<.014)?vec3(.135,.082,.041):flesh;
   gloss=.13;
  }else if(y<.963 && x<.299){
   c=mix(vec3(.17,.111,.062),vec3(.029,.107,.139),blue);
  }else if(x>.211 || (x>.153&&y>1.07)){
   if(blue<.5 && Q.x<0.){
    c=flesh;
    if(abs(y-1.207-.49*(x-.25))<.009)c*=.32;
    skin=1.;
   }else c=mix(vec3(.37,.243,.157),vec3(.049,.146,.185),blue);
  }else{
   vec2 a=vec2(234.+chestU*696.,40.+(1.519-y)*681.);
   vec2 b=vec2(272.+chestU*558.,10.+(1.519-y)*673.);
   c=wardrobe(a,b,blue);
   float facing=smoothstep(-.018,.059,z);
   vec3 back=mix(vec3(.295,.197,.113),vec3(.042,.164,.197),blue);
   c=mix(back,c,facing);
   if(blue<.5 && Q.x<-.07 && y>1.216-.49*(x-.07))c=mix(c,flesh,smoothstep(.085,.149,x));
   if(y>1.298)c=mix(c,flesh,(1.-smoothstep(.051,.086,x))*smoothstep(1.319,1.374,y));
   if(blue<.5 && y>1.078 && y<1.246 && Q.x>-.068 && Q.x<.109){gloss=.41;rough=47.;metal=.55;}
  }
  if(skin>.5){
   if(y<1.41 && y>1.31){
    skin=smoothstep(1.374,1.41,y);
    c=mix(flesh,c,skin);
   }
   float fine=1.-smoothstep(.001,.0035,length(fwidth(uv)));
   float pigment=valueNoise(uv*185.);
   vec2 pores=vec2(valueNoise(uv*1720.),valueNoise(uv*1613.+.37))-.5;
   float bead=smoothstep(.76,.96,valueNoise(uv*331.))*fine;
   n=normalize(n+fine*.062*vec3(pores,0.));
   c*=1.+.052*(pigment-.5)+fine*(.049*pores.y+.036*grain);
   gloss=.064+.042*pigment+.18*bead+.044*storm;
   rough=28.+58.*pigment;
  }
 }else if(C.b<-.5){
  // Displaced water, animated short ripples and broken crests.
  float clock=Q.y;
  vec2 w=P.xz*vec2(2.,4.)+vec2(.19,1.48)*P.y-vec2(.21,.92)*clock;
  float wave=valueNoise(w*2.)+.5*valueNoise(w*6.1)+.23*valueNoise(w*12.);
  float fine=valueNoise(w*27.+wave);
  n=normalize(n+vec3(.26*(fine-.5),0.,.34*(wave-.86)));
  float fres=pow(1.-clamp(dot(v,n),0.,1.),3.);
  c=mix(vec3(.042,.138,.157),vec3(.62,.688,.701),.05+.78*fres+.08*fine);
  float crest=smoothstep(.028,.089,C.r+.028*(wave-.89)+.023*(fine-.5));
  float depth=clamp(C.g,0.,1.);
  c*=.76+.45*depth;
  vec3 ray=reflect(-v,n);
  float light=pow(max(0.,dot(ray,sun)),24.);
  c+=light*vec3(.31,.422,.504);
  vec3 start=.5*(ankleA+ankleB);
  float rA=reflectedActor(start,ray);
  float rB=reflectedActor(.5*(footL+footR),ray);
  c=mix(c,vec3(.037,.068,.085),max(rA,rB)*(.21+.57*fres));
  crest=clamp(crest+.33*smoothstep(.74,.99,depth),0.,1.);
  c=mix(c,vec3(.72,.815,.838),crest*(.4+.51*fine));
  gloss=.72;rough=90.;
 }else if(C.g<-.5){
  vec2 u=P.xz;
  float coarse=valueNoise(u*1.46);
  float scatter=valueNoise(u*25.);
  vec3 dirt=tile(u*vec2(.527,.39)+coarse*.12);
  vec3 gravel=tile(mat2(.42,.51,-.51,.42)*u+coarse*.13+.286);
  float dapple=valueNoise(u*1.1+clock*.012)+.45*valueNoise(u*5.);
  c=mix(dirt,gravel,coarse);
  c=mix(c,vec3(.219,.163,.121),.39)*(.78+.35*dapple+.29*scatter);
  c*=1.-.37*gauss((u-root.xz-vec2(.19,-.17))/vec2(.72,.44));
  c*=1.-.78*max(max(contact(footL),contact(footR)),max(contact(ankleA),contact(ankleB)));
  float dust=valueNoise(u*109.);
  n=normalize(n+vec3(.39*(scatter-.5),0.,.31*(dust-.5)));
  gloss=.047+.18*storm*scatter;
 }else if(C.r>4.5 && C.r<5.5){
  // Limbal darkening, radial iris fibres, pupil and a corneal catch light.
  vec2 q=Q.xy;
  float r=length(q);
  float ridges=valueNoise(vec2(atan(q.y,q.x)*21.,r*13.));
  float iris=1.-smoothstep(.345,.397,r);
  vec3 brown=vec3(.241,.133,.062)*(.67+.71*ridges);
  brown*=1.-.73*smoothstep(.276,.346,r);
  brown=mix(vec3(.012,.008,.006),brown,smoothstep(.152,.195,r));
  c=mix(vec3(.54,.45,.40)*(1.-.72*smoothstep(.27,.83,r)),brown,iris);
  c*=1.-.46*smoothstep(.02,.39,q.y);
  c+=vec3(.82,.898,.988)*gauss((q-vec2(-.126,.111))/vec2(.047,.055));
  gloss=.52;rough=218.;
 }else if(C.r>5.5){
  float u=Q.x,r=Q.y,blue=C.g;

  if(C.r<6.5){
   c=wardrobe(vec2(C.b>0.?258.:151.,907.-272.*r)+vec2(76.*(u-.5),0.),
               vec2(C.b>0.?339.:188.,910.-416.*r)+vec2(95.*(u-.5),0.),blue);
   if(r<.022)c*=.64;
  }else if(C.r<7.5){
   c=wardrobe(vec2(56.+41.*u,491.-74.*r),vec2(121.+26.*u,469.-54.*r),blue);
   if(r<.06||r>.95)c*=1.53;
   gloss=.26;rough=47.;
  }else if(C.r<8.5){
   c=wardrobe(vec2(389.+24.*u,373.-103.*r),vec2(142.+24.*u,403.-165.*r),blue);
  }else{
   c=wardrobe(vec2(149.+173.*u,429.-63.*r),vec2(201.+124.*u,389.-58.*r),blue);
  }
  c*=(.941+.097*valueNoise(uv*171.))*(1.-.14*storm);
 }else if(C.r>1.5){
  // Costume meshes encode their own UV parameterization in Q.
  vec3 bronze=vec3(.573,.331,.153);
  if(C.r<2.5){
   float fold=sin(Q.x*157.+Q.y*4.);
   c=wardrobe(vec2(324.+38.*Q.x,208.+238.*Q.y),vec2(340.+52.*Q.x,182.+319.*Q.y),C.g);
   c*=.927+.081*fold+.073*grain;
   if(Q.y<.035||Q.y>.983)c=mix(c,bronze,.67);
   gloss=.065;
  }else if(C.r<3.5){
   c=mix(bronze,vec3(.46,.61,.62),C.g)*(.63+.34*valueNoise(uv*64.)+.18*grain);
   float a=abs(fract(Q.x*36.)-.5)+abs(Q.y-.5);
   if(abs(a-.32)<.053||abs(Q.y-.5)>.419)c*=1.56;
   gloss=.54;rough=38.;metal=.58;
  }else{
   c=vec3(.042,.032,.026)*(.75+.61*valueNoise(vec2(uv.x*250.,uv.y*6.)));
   gloss=.11+.17*storm;rough=56.;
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
 vec3 halfway=normalize(v+sun);
 float spec=gloss*pow(max(0.,dot(n,halfway)),rough);
 if(skin>.0){
  // Single-scatter GGX lobe with Schlick Fresnel. RGB paints still contain
  // baked shadows, so use a conservative dielectric Fresnel term.
  float nv=max(.01,dot(n,v)),nl=max(0.,lambert),nh=max(0.,dot(n,halfway));
  float alpha2=clamp(2./(rough+2.)+.079-.039*storm,.028,.17);
  float den=1.+nh*nh*(alpha2-1.);
  float D=alpha2/(3.141593*den*den);
  float F=.032+.968*pow(1.-max(0.,dot(halfway,v)),5.);
  float k=.25*sqrt(alpha2);
  float G=nv/(nv*(1.-k)+k)*nl/(nl*(1.-k)+k);
  spec=mix(spec,clamp(D*G*F*.25/nv,0.,.24)*(.73+3.*gloss),skin);
 }
 // Wrap diffuse at grazing angles for skin and attenuate baked-in key.
 float scatter=skin*clamp(.91-abs(lambert),0.,1.);
 fill+=skin*vec3(.103,.066,.051)+vec3(.058,.043,.032);
 key=mix(key,vec3(1.04,.79,.52),warmth*.64);
 vec3 lit=c*(fill+.072*n.y+key*visible*diffuse*(1.-.24*skin));
 lit+=c*scatter*vec3(.101,.036,.019);
 lit+=c*flash*vec3(.59,.81,1.13)*(.49+.74*max(n.y,0.));
 lit+=mix(vec3(.98,.685,.397),vec3(.54,.84,1.),storm)*rim*.45;
 lit+=spec*visible*mix(key,c,metal);
 lit+=skin*vec3(.028,.009,.005)*max(0.,1.-abs(lambert));
 float mist=smoothstep(3.,17.,length(P-cam));
 lit=mix(lit,vec3(.353,.407,.43),mist*.65);
 frag=vec4(lit,alpha);
}
