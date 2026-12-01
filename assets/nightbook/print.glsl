#version 330
uniform sampler2D backing,inlay;
uniform vec4 guards[5]; // bounds of actual ink, in 1920x1080 film units (not GPU viewport units)
uniform vec2 res;
uniform float dawn;
layout(location=0) out vec4 color;
layout(location=1) out vec4 proof;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+31.73);return fract((q.x+q.y)*q.z);}
float distToBox(vec2 pt,vec4 b){vec2 d=max(b.xy-pt,pt-b.zw);return max(d.x,d.y);}
float lum(vec3 c){vec3 q=mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(vec3(.04045),c));return dot(q,vec3(.2126,.7152,.0722));}
void main(){
 vec2 uv=gl_FragCoord.xy/res,p=uv*vec2(1920,1080);vec3 bg=texture(backing,uv).rgb;vec4 art=texture(inlay,uv);
 // Color-read texture is premultiplied. The large feathers are an emergency guard, not the composition.
 float d=99999.;for(int i=0;i<5;i++)d=min(d,distToBox(p,guards[i]));float allow=smoothstep(26.,69.,d);
 vec3 original=bg*(1.-art.a)+art.rgb;vec3 c=mix(bg,original,allow);
 float side=(1.-smoothstep(.24,.71,uv.x))*(.52+.41*smoothstep(.06,.5,uv.y));
 // Continuous shadow of the facing hillside, not an opaque subtitle panel.
 float base=smoothstep(.66,.96,uv.y);float shade=1.-side*(.21+.12*dawn)-base*.20;
 float vig=1.-.13*smoothstep(.44,.79,length((uv-.5)*vec2(.94,1.)));
 c=c*shade*vig+vec3(-.003,.001,.009)*side;
 float fibre=h(vec2(floor(p.x*.67),floor(p.y*1.81)))-.5;float grain=h(floor(p))-.5;
 c=clamp(c+fibre*.011+grain*.018,0.,1.);
 // Compress the bright faces of distant mountains in the cool, facing half of the valley.
 // It is one smooth optical gradient shared by the entire shot; never a box that follows a word.
 float quiet=(1.-smoothstep(.49,.73,uv.x))*smoothstep(.16,.32,uv.y);
 float water=smoothstep(.69,.79,uv.y)*(1.-smoothstep(.66,.9,uv.x));
 float L=lum(c);float shoulder=pow(1.+L/.073,-.44);c*=mix(1.,shoulder,quiet);
 L=lum(c);c*=mix(1.,pow(1.+L/.245,-.29),water);color=vec4(c,1.);
 proof=vec4(art.a*allow,max(0.,lum(original)-lum(bg)),art.a,lum(c));
}
