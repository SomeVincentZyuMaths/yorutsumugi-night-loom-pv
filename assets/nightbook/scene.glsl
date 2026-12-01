#version 330
uniform vec2 res,moon,heart;
uniform float reveal,spark,clock,kind;
out vec4 color;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+31.73);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void main(){
 vec2 p=gl_FragCoord.xy/res*vec2(1920.,1080.); vec3 col;float a;
 if(kind<.5){
   vec2 d=p-moon;float radius=65.;vec2 norm=vec2(d.x+.29*d.y,-.29*d.x+d.y)/1.041;
   float paper=(noise(p*.073)-.5)*1.04;float disc=1.-smoothstep(radius-1.,radius+1.,length(norm)+paper);
   float bite=smoothstep(radius-1.,radius+1.,length(norm-vec2(28.,-17.))+paper*.6);
   float body=disc*bite;float veil=smoothstep(-.15,.19,1.69*reveal-.30-(d.x/radius*.39+.44+noise(p*.017)*.15));
   float halo=exp(-dot(d,d)/15500.)*.12;float rim=exp(-pow((length(norm)-radius)/3.,2.))*.14*bite;
   a=veil*(body*.91+halo+rim)*smoothstep(.01,.38,reveal);
   col=mix(vec3(.90,.72,.56),vec3(1.,.919,.735),body*(.68+.22*noise(p*.16)));
 }else{
   vec2 d=p-heart;float r=length(d);float core=exp(-r*r/132.);float inner=exp(-r*r/1170.);float halo=exp(-r*r/8100.);
   col=mix(vec3(1.,.63,.33),vec3(1.,.92,.64),core+.45*inner);a=spark*(.31*halo+.36*inner+.75*core);
   for(int i=1;i<=13;i++){float f=float(i),k=fract(f*.614+clock*(.032+.0007*f));vec2 at=heart+vec2(sin(f*5.7+clock*.24)*44.+k*(15.+f*3.1),-k*(67.+6.5*f));float dotp=length(p-at);a+=spark*sin(k*3.14159)*(1.-smoothstep(.65,2.3,dotp))*(.28+.36*noise(vec2(f,2.)));}
 }
 color=vec4(col,clamp(a,0.,1.));
}
