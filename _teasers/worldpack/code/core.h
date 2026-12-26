// Voxel world ray tracer: DDA with distance-field skipping, sub-block models, baked light (sun / sky / emissive groups)
#include <stdlib.h>
#include <stdio.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#ifdef _OPENMP
#include <omp.h>
#endif
#define PI 3.14159265358979f
#define L4 4
typedef struct { float b[6]; int tex[6]; } Box;
typedef struct { int kind,nbox,opaque,flags; float top; int tex[6]; Box box[6]; } Model;
typedef struct { float t; int id,face,tex,kind,type; float u,v; float n[3]; float a[3]; float em; } Hit;
extern int NX,NY,NZ,NM,NT; extern uint16_t*W; extern uint8_t*DF; extern Model*MD; extern float*TX,*TE,*TAV; extern int*TM; extern float*GT; extern int32_t*FI; extern float*LM; extern uint8_t*SV; extern int32_t*PI_; extern float*PB; extern float*SKY; extern int SKH,SKW; extern float SUN[3],SUNI[3];
static inline float dot3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static inline void norm3(float*a){float l=1.f/sqrtf(dot3(a,a)+1e-20f);a[0]*=l;a[1]*=l;a[2]*=l;}
static inline float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline uint32_t xr(uint32_t*s){uint32_t x=*s;x^=x<<13;x^=x>>17;x^=x<<5;*s=x;return x;}
static inline float xf(uint32_t*s){return (xr(s)>>8)*(1.f/16777216.f);}
static inline uint32_t seedh(uint64_t a,uint64_t b){uint64_t z=(a*0x9E3779B97F4A7C15ull)^(b*0xD1B54A32D192ED03ull);z=(z^(z>>30))*0xBF58476D1CE4E5B9ull;z=(z^(z>>27))*0x94D049BB133111EBull;return (uint32_t)(z^(z>>31))|1u;}
static inline void skyc(const float*d,float*c){ float el=asinf(clampf(d[1],-1,1)); float v=(el/PI+.5f)*(SKH-1); float az=atan2f(d[2],d[0])/(2*PI)+.5f; float u=az*SKW-.5f; int v0=(int)v; if(v0>SKH-2)v0=SKH-2; if(v0<0)v0=0; float fv=v-v0; int u0=(int)floorf(u); float fu=u-u0; int a=((u0%SKW)+SKW)%SKW,b=(a+1)%SKW; for(int k=0;k<3;k++){ float p=SKY[(v0*SKW+a)*3+k]*(1-fu)+SKY[(v0*SKW+b)*3+k]*fu,q=SKY[((v0+1)*SKW+a)*3+k]*(1-fu)+SKY[((v0+1)*SKW+b)*3+k]*fu; c[k]=p*(1-fv)+q*fv; } }
// face uv: side faces have v down from the top edge
static inline void fuv(int f,const float*l,float*u,float*v){ if(f<2){*u=f==0?l[2]:1-l[2];*v=1-l[1];} else if(f<4){*u=l[0];*v=l[2];} else {*u=f==4?1-l[0]:l[0];*v=1-l[1];} }
static inline int texel(int tex,float u,float v,float**px){ if(tex&1024){float q=u;u=v;v=q;} int t=tex&1023; int iu=(int)(u*16),iv=(int)(v*16); iu=iu<0?0:iu>15?15:iu; iv=iv<0?0:iv>15?15:iv; *px=TX+((t*16+iv)*16+iu)*4; return t; }
static inline void tinted(int t,const float*px,int id,float*a){ int m=TM[t]; if(!m||(m==4&&px[3]<1.5f)){a[0]=px[0];a[1]=px[1];a[2]=px[2];return;} int c=id%(NX*NZ); const float*g=(m==3?GT+NX*NZ*6:m==2?GT+NX*NZ*3:GT)+c*3; a[0]=px[0]*g[0];a[1]=px[1]*g[1];a[2]=px[2]*g[2]; }
int trace(const float*o,const float*d,float tmax,Hit*h,int self,int nowater);
void shade(const Hit*h,const float*o,const float*d,const float*w,float*out,float time,int depth);
