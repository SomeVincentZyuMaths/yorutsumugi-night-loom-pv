#version 330
uniform sampler2D page;in vec2 uv,local;flat in vec2 halfsize;flat in int rule;in vec4 tint;out vec4 frag;
void main(){float a=0.;if(rule==1){vec2 d=halfsize-abs(local),f=max(vec2(.001),fwidth(local));vec2 cov=clamp(d/f+.5,0.,1.)*min(vec2(1.),halfsize*2./f);a=cov.x*cov.y;}
else{vec2 dx=dFdx(uv),dy=dFdy(uv);for(int y=0;y<4;y++)for(int x=0;x<4;x++)a+=texture(page,uv+(float(x)*.25-.375)*dx+(float(y)*.25-.375)*dy).r;a*=.0625;}
frag=vec4(tint.rgb,tint.a*a);}
