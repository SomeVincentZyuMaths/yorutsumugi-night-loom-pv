#version 330
uniform vec2 res,travel;
uniform float dawn,clock;
out vec4 color;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+31.73);return fract((q.x+q.y)*q.z);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float wash(vec2 p){return .55*noise(p)+.27*noise(p*2.17+13.1)+.13*noise(p*4.37+31.9)+.05*noise(p*9.1);}
void main(){
 vec2 uv=gl_FragCoord.xy/res,p=uv*vec2(1920,1080),q=p+travel*.08;
 float u=uv.x,v=uv.y;float n=wash(q*.004+vec2(clock*.005,0.));
 vec3 zen=mix(vec3(.065,.092,.180),vec3(.137,.163,.264),dawn);
 vec3 blue=mix(vec3(.203,.294,.426),vec3(.442,.420,.529),dawn);
 vec3 air=mix(vec3(.493,.499,.563),vec3(.984,.737,.596),dawn);
 float horizon=clamp(v*.94+u*.21+.11*(n-.5),0.,1.);
 vec3 c=mix(zen,blue,smoothstep(.04,.69,horizon));c=mix(c,air,smoothstep(.37,.87,horizon)*(.44+.56*smoothstep(.11,.91,u)));
 // Translucent bands of gouache, with dry edges and lacunae instead of a gradient-only sky.
 float field=wash(vec2(q.x*.0029+.1,q.y*.0121))+ .16*wash(q*.017);
 float arc=.235-.16*u+.13*sin(u*6.1+.45);float width=.038+.05*n;
 float stripe=exp(-pow((v-arc-.074*(n-.5))/width,2.));
 c=mix(c,vec3(.565,.609,.699),(.05+.23*field)*stripe*smoothstep(.30,.69,field));
 float mist=exp(-pow((v-.55-.06*sin(u*7.)-.06*(field-.5))/.095,2.));
 c=mix(c,mix(vec3(.49,.50,.62),vec3(1.,.774,.641),dawn),(.10+.16*field)*mist);
 float morning=smoothstep(.23,.59,v+.043*(field-.5))*(.09+.91*smoothstep(.31,.90,u))*dawn;
 c=mix(c,vec3(1.,.777,.608),morning*.84);c+=(n-.5)*.078+(field-.52)*.031;
 float pulp=(noise(q*vec2(.11,.56))-.5)*.010+(h(floor(p*1.01))-.5)*.027;
 c+=pulp;color=vec4(c,1.);
}
