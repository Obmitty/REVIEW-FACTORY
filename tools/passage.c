// the road between now and then: one still, ray-marched. gcc -O3 -ffast-math -fopenmp p.c -lm
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z;}V;
static inline V v(float a,float b,float c){V r={a,b,c};return r;}
static inline V ad(V a,V b){return v(a.x+b.x,a.y+b.y,a.z+b.z);} static inline V mu(V a,float s){return v(a.x*s,a.y*s,a.z*s);} static inline float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V nm(V a){return mu(a,1/sqrtf(dt(a,a)));} static inline V mx(V a,V b,float k){return ad(mu(a,1-k),mu(b,k));}
static inline float cl(float x){return x<0?0:x>1?1:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);} 
static inline float h3(int x,int y,int z){unsigned n=x*374761393u+y*668265263u+z*2147483647u*3u;n=(n^(n>>13))*1274126177u;n^=n>>16;return (n&0xffffff)/16777215.f;}
static float ns(float x,float y,float z){float fx=floorf(x),fy=floorf(y),fz=floorf(z);int i=fx,j=fy,k=fz;x-=fx;y-=fy;z-=fz;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);
#define H(a,b,c) h3(i+a,j+b,k+c)
 float a=H(0,0,0)+(H(1,0,0)-H(0,0,0))*x,b=H(0,1,0)+(H(1,1,0)-H(0,1,0))*x,c=H(0,0,1)+(H(1,0,1)-H(0,0,1))*x,d=H(0,1,1)+(H(1,1,1)-H(0,1,1))*x;a+=(b-a)*y;c+=(d-c)*y;return a+(c-a)*z;}
static float fb(V p,int o){float a=.5,s=0;for(int i=0;i<o;i++){s+=a*ns(p.x,p.y,p.z);a*=.5;p=v(p.x*2.03+7.1,p.y*2.03+3.3,p.z*2.03+1.7);}return s;}
#define ST 13.0f
static float arch2(float x,float y){x=fabsf(x);float R=3.6f,cy=6.4f; if(y<cy)return fabsf(x-R); // pointed arch: two arcs
 float ox=-1.5f,r=R+1.5f;float dx=x-ox,dy=y-cy;return fabsf(sqrtf(dx*dx+dy*dy)-r);}
static float map(V p,int*id){float d=1e9;*id=0;float n=floorf(p.z/ST);n=n<0?0:n>4?4:n;for(int q=0;q<2;q++){float zc=(n+q+.0f)*ST+4;if(q+n>5)break;float dz=fabsf(p.z-zc);float a=arch2(p.x,p.y);
  float w=.30f+.10f*(p.y<.9f)+.07f*(fabsf(p.y-6.4f)<.22f);float s=fmaxf(a-w,dz-.42f-.08f*(p.y<.9f));s=fmaxf(s,-9-p.y);float gro=fmaxf(a-.10f,fabsf(dz-.42f)-.05f);s=fmaxf(s,-gro);
  if(s<d){d=s;*id=1;}
  float cir=fabsf(sqrtf(p.x*p.x+(p.y-9.2f)*(p.y-9.2f))-.72f);float s2=fmaxf(cir-.09f,dz-.12f);(void)s2;}
 // the road
 float step=floorf(p.z/1.5f)*.0f;float top=-.0f+step;float rx=fabsf(p.x)-2.1f;float ry=fabsf(p.y-top+.35f)-.35f;float rd=fmaxf(rx,ry);rd=fmaxf(rd,p.z-110);if(rd<d){d=rd;*id=2;}
 float ed=fmaxf(fabsf(fabsf(p.x)-2.0f)-.12f,fabsf(p.y-.10f)-.12f);ed=fmaxf(ed,p.z-110);if(ed<d){d=ed;*id=2;}
 return d*.8f;}
static float dens(V p,int o){float b=-1.0f-p.y;float hh=b+3.4f*(fb(v(p.x*.085f+3,p.y*.12f,p.z*.085f),o)-.47f)*2.0f;float l=fabsf(p.x);hh-=2.2f*ss(9,0,l)*ss(60,0,p.z)*.5f;return cl(hh*.55f);}
static V MD;
static V sky(V d){float e=asinf(d.y),az=atan2f(d.x,d.z);V c=mx(v(.075,.17,.31),v(.008,.016,.062),ss(-.02,.55,e));c=ad(c,mu(v(.16,.27,.36),expf(-fabsf(e)*12)*.6f));
 // aurora: three hanging curtains
 for(int i=0;i<3;i++){float x=az*(1.6f+.5f*i)+i*2.1f;float base=.20f+.09f*i+.07f*sinf(x*2.3f+i)+.04f*sinf(x*5.1f+1.3f*i);float u=(e-base);float ray=.55f+.45f*ns(az*46+i*9+u*2.2f,i*3.f,1);ray*=.45f+.75f*ns(az*7+i*5,2.5f,i);float a=ss(-.012f,.02f,u)*expf(-fmaxf(u,0)*(6.0f+i));V q=mx(v(.25,1.0,.78),v(.45,.42,1.0),cl(u*4.2f));c=ad(c,mu(q,a*ray*.50f*ss(.05f,.30f,fabsf(az))));}
 float m=dt(d,MD);float an=acosf(m>1?1:m);float R=.150f;float disc=ss(R+.002f,R-.002f,an);
 c=ad(c,mu(v(.55,.72,.92),.60f*expf(-an*8)+.18f*expf(-an*2.6f)));
 V mo=mu(v(1.45,1.36,1.16),.86f+.24f*fb(v(d.x*26+4,d.y*26,3),5)-.10f*ss(.45,.62,fb(v(d.x*13+9,d.y*13+2,8),4)));mo=mu(mo,.80f+.2f*sqrtf(cl(1-(an*an)/(R*R))));c=mx(c,mo,disc*.97f);
 // the wheel round the moon
 V rt=nm(v(MD.z,0,-MD.x)),up=v(MD.y*rt.z-MD.z*rt.y,MD.z*rt.x-MD.x*rt.z,MD.x*rt.y-MD.y*rt.x);float a=atan2f(dt(d,up),dt(d,rt));float g=0;float rr[4]={.170f,.215f,.223f,.262f};for(int i=0;i<4;i++)g+=expf(-powf((an-rr[i])/.0011f,2))*(.9f)+.10f*expf(-fabsf(an-rr[i])/.006f);
 float k=fabsf(fmodf(a/6.28318f*72+100,1)-.5f);g+=ss(.10,.05,k)*ss(.224,.226,an)*ss(.236,.234,an)*.8f;float k8=fabsf(fmodf(a/6.28318f*8+100,1)-.5f);g+=ss(.012,.004,k8)*ss(.170,.172,an)*ss(.262,.260,an)*.6f;
 for(int i=0;i<8;i++){float t=i*.785398f+.3927f;float dx=an*cosf(a)-.193f*cosf(t),dy=an*sinf(a)-.193f*sinf(t);float r=sqrtf(dx*dx+dy*dy);g+=ss(.0118,.0108,r)*(1-ss(.0105,.0118,sqrtf((dx-.012f*(i%4)/3.f)*(dx-.012f*(i%4)/3.f)+dy*dy))*(i%4?1:0))*.7f;}
 c=ad(c,mu(v(.70,.90,1.0),g*.62f*ss(R,R+.01f,an)));
 // peaks
 float pk=0;{float x=az*3.1f;pk=.02f+.10f*powf(1-fabsf(ns(x*1.7f+3,0,5)*2-1),2)+.035f*fb(v(x*6,1,2),4)-.045f;pk*=ss(.10f,.40f,fabsf(az))*1.5f;}if(e<pk)c=mx(c,mx(v(.045,.09,.17),v(.18,.30,.43),ss(pk,pk-.10f,e)),.86f);
 return c;}
int main(int ac,char**av){int W=1600,H=900,SS=2;unsigned char*o=malloc(W*H*3);V ro=v(0,2.3,-2.5);MD=nm(v(0,.165,1));
#pragma omp parallel for schedule(dynamic,4)
for(int y=0;y<H;y++)for(int x=0;x<W;x++){V S=v(0,0,0);for(int s=0;s<SS*SS;s++){float u=(x+(s%SS+.5f)/SS-W/2.f)/H,w=-(y+(s/SS+.5f)/SS-H/2.f)/H;V d=nm(v(u,w+.17f,1.02f));
 float t=.1f;int id=0,hit=0;for(int i=0;i<150&&t<130;i++){V p=ad(ro,mu(d,t));float q=map(p,&id);if(q<.0015f*t){hit=1;break;}t+=q;}
 V c;float T=hit?t:260;if(hit){V p=ad(ro,mu(d,t));int z;float e=.004f*t+.002f;float b=map(p,&z);V n=nm(v(map(v(p.x+e,p.y,p.z),&z)-b,map(v(p.x,p.y+e,p.z),&z)-b,map(v(p.x,p.y,p.z+e),&z)-b));
  float dif=cl(dt(n,MD)),fr=powf(1-cl(-dt(n,d)),3);float ao=1;for(int i=1;i<5;i++)ao-=cl(i*.22f-map(ad(p,mu(n,i*.22f)),&z)/.8f)*.32f/i;ao=cl(ao);
  float tx=.82f+.3f*fb(mu(p,1.7f),4);V al=mu(v(.62,.68,.78),tx);V am=mx(v(.045,.065,.11),v(.07,.15,.24),n.y*.5f+.5f);
  float sh=1;{float q=.08f;for(int i=0;i<40&&q<30;i++){V r=ad(p,mu(MD,q));float k=map(r,&z);if(k<.002f){sh=0;break;}sh=fminf(sh,9*k/q);q+=k+.02f;}}
  c=v(al.x*(am.x+1.15f*dif*sh),al.y*(am.y+1.25f*dif*sh),al.z*(am.z+1.45f*dif*sh));c=mu(c,.35f+.65f*ao);c=ad(c,mu(v(.42,.62,.85),fr*.9f*(.3f+.7f*sh)));
  if(id==2){float g=fabsf(fmodf(p.z/1.5f+100,1)-.5f);if(g>.485f)c=mu(c,.6f);float m2=fabsf(fabsf(p.x)-1.55f);c=ad(c,mu(v(.35,.75,.95),.75f*ss(.05f,.015f,m2)*(p.y>-.05f)));}
  if(id==1){float a=arch2(p.x,p.y);c=ad(c,mu(v(.35,.78,1.0),1.5f*ss(.055f,.02f,a)*(n.z<-.3f||1)*(fabsf(n.z)>.2f||a<.1f)));}
  if(id==3)c=ad(c,v(.42,.74,.92));
 }else c=sky(d);
 // clouds
 float tr=1;V L=v(0,0,0);float q=1.5f+(h3(x*3+s,y*5,s)*.6f);for(int i=0;i<90&&q<T&&q<230&&tr>.02f;i++){float st=.16f+q*.034f;V p=ad(ro,mu(d,q));if(p.y<2.6f&&p.y>-7){float a=dens(p,5);if(a>.004f){float s1=dens(ad(p,mu(MD,.9f)),4),s2=dens(ad(p,v(0,.9f,.6f)),3);float li=expf(-(s1*1.5f+s2*1.4f));float k=1-expf(-a*st*1.5f);float ph=.75f+.9f*powf(cl(dt(d,MD)),14);V cc=ad(mu(v(.62,.72,.86),li*ph*.78f),mu(v(.045,.085,.17),1));float fog=ss(20,200,q);cc=mx(cc,v(.26,.40,.55),fog*.6f);L=ad(L,mu(cc,k*tr));tr*=1-k;}}q+=st;}
 c=ad(mu(c,tr),L);float hz=hit?1-expf(-t*.0075f):0;c=mx(c,v(.22,.36,.52),hz*.7f*tr);S=ad(S,c);}
 S=mu(S,1.f/(SS*SS));float vg=1-.28f*(powf((x-W/2.f)/W*2,2)*.6f+powf((y-H/2.f)/H*2,2)*.4f);S=mu(S,vg*1.12f);float C[3]={S.x,S.y,S.z};for(int k=0;k<3;k++){float z=C[k];z=z*(2.51f*z*.72f+.03f)/(z*(2.43f*z*.72f+.59f)+.14f)*1.02f;float dn=(h3(x,y,k+40)-.5f)*1.2f;int I=255*powf(cl(z),.88f)+dn+.5f;o[(y*W+x)*3+k]=I<0?0:I>255?255:I;}}
 FILE*f=fopen(av[1],"wb");fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(o,3,W*H,f);fclose(f);}
