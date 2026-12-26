// Night village with light boxes: square view volumes, photo slabs, daylight inside a box and inside the exact common body of two boxes
#include "core.h"
typedef struct { float p[3],R[9]; float t,d; float col[3]; float fill,face,edge,lit,laser,grid,op; int id; } VBox;
typedef struct { int n; float pl[12][4]; float day,clear; } Gem;  // common body: daylight on the ground inside it, haze of the boxes taken away where it is seen
typedef struct { float c[3],r[3],u[3],w[3]; float hx,hy,hz; int tex; float col[3]; float gain,edge,noise,sat,op,rim,mt; } Slab;
typedef struct { float p[3],col[3],soft; } Glow;
int sz_vbox(){return sizeof(VBox);} int sz_gem(){return sizeof(Gem);} int sz_slab(){return sizeof(Slab);} int sz_glow(){return sizeof(Glow);}
static float G22[4097]; static int ginit=0;
static inline float g22(float x){ x=x<0?0:x>1?1:x; float f=x*4096; int i=(int)f; if(i>4095)i=4095; f-=i; return G22[i]*(1-f)+G22[i+1]*f; }
static inline float flog2(float x){ union{float f;uint32_t i;}v={x}; float e=(float)((int)(v.i>>23)-127); v.i=(v.i&0x7FFFFF)|0x3F800000; float m=v.f; return e+(-1.7417939f+(2.8212026f+(-1.4699568f+(0.44717955f-0.056570851f*m)*m)*m)*m); }
static inline float crv(float y){ y=(flog2(y>1e-10f?y:1e-10f)+12.47393f)*(1.f/16.500004f); y=y<0?0:y>1?1:y; float y2=y*y,y4=y2*y2; float z=15.5f*y4*y2-40.14f*y4*y+31.96f*y4-6.868f*y2*y+.4298f*y2+.1191f*y-.00232f; return z<0?0:z; }
static inline void tone(const float*x,float ev,float*o){ float a=x[0]*ev,b=x[1]*ev,c=x[2]*ev; float p=crv(.842479f*a+.0784336f*b+.0792237f*c),q=crv(.0423282f*a+.878469f*b+.0791661f*c),r=crv(.0423757f*a+.0784336f*b+.879143f*c); p=powf(p,1.06f);q=powf(q,1.06f);r=powf(r,1.06f); float l=.2126f*p+.7152f*q+.0722f*r; p=l+1.16f*(p-l);q=l+1.16f*(q-l);r=l+1.16f*(r-l); o[0]=g22(1.196879f*p-.0980209f*q-.0990297f*r); o[1]=g22(-.0528969f*p+1.151903f*q-.0989612f*r); o[2]=g22(-.0529716f*p-.0980435f*q+1.151074f*r); }
static inline void loc(const VBox*v,const float*p,float*q){ float a[3]={p[0]-v->p[0],p[1]-v->p[1],p[2]-v->p[2]}; q[0]=dot3(a,v->R);q[1]=dot3(a,v->R+3);q[2]=dot3(a,v->R+6); }
static inline int bint(const VBox*v,const float*o,const float*d,float*ta,float*tb,int*sa,int*sb){ float q[3]; loc(v,o,q); float D[3]={dot3(d,v->R),dot3(d,v->R+3),dot3(d,v->R+6)}; float t=v->t; float A[5]={q[0]-t*q[2],-q[0]-t*q[2],q[1]-t*q[2],-q[1]-t*q[2],q[2]-v->d},B[5]={D[0]-t*D[2],-D[0]-t*D[2],D[1]-t*D[2],-D[1]-t*D[2],D[2]}; float a0=0,a1=1e9f; int s0=-1,s1=4; for(int k=0;k<5;k++){ if(fabsf(B[k])<1e-9f){ if(A[k]>0) return 0; continue; } float u=-A[k]/B[k]; if(B[k]>0){ if(u<a1){a1=u;s1=k;} } else if(u>a0){a0=u;s0=k;} if(a0>=a1) return 0; } *ta=a0;*tb=a1;*sa=s0;*sb=s1; return 1; }
// face: distance to its nearest border (blocks) and faint 14-cell grid
static inline float fedge(const VBox*v,int s,const float*q,float px,float*g){ float z=q[2]+1e-5f,t=v->t; float e; float a,b; if(s==4){ e=fminf(t*v->d-fabsf(q[0]),t*v->d-fabsf(q[1])); a=q[0]/(t*v->d); b=q[1]/(t*v->d); float w=2*t*v->d/14; float u=(a*.5f+.5f)*14,m=(b*.5f+.5f)*14; float l=fminf(fabsf(u-roundf(u)),fabsf(m-roundf(m)))*w; *g=clampf(1.2f-l/(.55f*px),0,1); } else { float c=s<2?q[1]:q[0]; e=fminf(t*z-fabsf(c),(v->d-z)*1.2f); *g=0; } return e<0?0:e; }
static inline void ctex(const float*T,int S,float u,float v,float*o){ u=u*S-.5f; v=v*S-.5f; if(u<0)u=0; if(v<0)v=0; if(u>S-1.001f)u=S-1.001f; if(v>S-1.001f)v=S-1.001f; int a=(int)u,b=(int)v; float f=u-a,g=v-b; const float*p=T+(b*S+a)*3; for(int k=0;k<3;k++) o[k]=(p[k]*(1-f)+p[3+k]*f)*(1-g)+(p[S*3+k]*(1-f)+p[S*3+3+k]*f)*g; }
static int MO[10],MS[10];
static inline void tex(const float*T,float u,float v,float lod,float*q){ if(lod<0)lod=0; if(lod>7.9f)lod=7.9f; int l=(int)lod; float f=lod-l,a[3],b[3]; ctex(T+MO[l],MS[l],u,v,a); ctex(T+MO[l+1],MS[l+1],u,v,b); for(int k=0;k<3;k++) q[k]=a[k]*(1-f)+b[k]*f; }
static float NB[3]={.10f,.30f,.40f},NA[3]={.10f,.26f,.32f}; void setnoise(const float*b,const float*a){ for(int k=0;k<3;k++){NB[k]=b[k];NA[k]=a[k];} }
static inline int shit(const Slab*s,const float*o,const float*d,float*t,int*f,float*l){ float a[3]={o[0]-s->c[0],o[1]-s->c[1],o[2]-s->c[2]}; float q[3]={dot3(a,s->r),dot3(a,s->u),dot3(a,s->w)},D[3]={dot3(d,s->r),dot3(d,s->u),dot3(d,s->w)},h[3]={s->hx,s->hy,s->hz}; float tn=-1e9f,tf=1e9f; int F=0; for(int k=0;k<3;k++){ float dd=fabsf(D[k])<1e-7f?1e-7f:D[k]; float i=1/dd; float u=(-h[k]-q[k])*i,v=(h[k]-q[k])*i; int sg=0; if(u>v){float w=u;u=v;v=w;sg=1;} if(u>tn){tn=u;F=k*2+sg;} if(v<tf)tf=v; } if(tn>=tf||tn<.05f) return 0; *t=tn;*f=F; for(int k=0;k<3;k++) l[k]=q[k]+D[k]*tn; return 1; }
static void sshade(const Slab*s,int f,const float*l,const float*d,const float*TXT,size_t ts,const float*NOI,float px,float*q,float*em){ if(s->tex<0){ for(int k=0;k<3;k++) q[k]=s->col[k]*s->gain; *em=s->rim; return; } const float*T=TXT+ts*s->tex; int ax=f/2; float e; float base=log2f(fmaxf(px/(2*s->hx)*512.f,1.f));
  if(ax==2){ float u=l[0]/(2*s->hx)+.5f,v=.5f-l[1]/(2*s->hy); if(f==5) u=1-u; tex(T,u,v,base,q); e=fminf(s->hx-fabsf(l[0]),s->hy-fabsf(l[1]));
    if(s->noise>0){ int iu=(int)(u*28),iv=(int)(v*28); iu=iu<0?0:iu>27?27:iu; iv=iv<0?0:iv>27?27:iv; const float*nz=NOI+(iv*28+iu)*3; float a=sqrtf(1-s->noise*s->noise); for(int k=0;k<3;k++){ float z=sqrtf(fmaxf(q[k],0))*a+(1-a)*NB[k]+s->noise*nz[k]*NA[k]; z=clampf(z,0,1); q[k]=z*z; } }
    if(s->sat<1){ float L=.2126f*q[0]+.7152f*q[1]+.0722f*q[2]; for(int k=0;k<3;k++) q[k]=L+(q[k]-L)*s->sat; } }
  else { float u,v; if(ax==0){ u=f==0?.03f:.97f; v=.5f-l[1]/(2*s->hy); e=fminf(s->hy-fabsf(l[1]),s->hz-fabsf(l[2])); } else { v=f==2?.97f:.03f; u=l[0]/(2*s->hx)+.5f; e=fminf(s->hx-fabsf(l[0]),s->hz-fabsf(l[2])); } tex(T,u,v,fmaxf(base,2.6f),q); if(s->noise>0) for(int k=0;k<3;k++) q[k]=q[k]*(1-s->noise)+NB[k]*NB[k]*s->noise; float g=l[2]/s->hz*.5f+.5f; float sh=(ax==0?.62f:.78f)*(.72f+.40f*(1-g)); float mc=fmaxf(s->col[0],fmaxf(s->col[1],s->col[2]))+1e-4f; for(int k=0;k<3;k++) q[k]=q[k]*sh*(.50f+.50f*1.15f*s->col[k]/mc)+s->col[k]*s->rim*(.13f+.30f*g*g); }
  for(int k=0;k<3;k++) q[k]*=s->gain; float w=fmaxf(s->edge,.9f*px); float a=clampf((w-e)/px+.5f,0,1); for(int k=0;k<3;k++) q[k]=q[k]*(1-a)+s->col[k]*a; *em=.10f+.55f*a; }
typedef struct { float c[3],r[3],u[3],w[3],h[3]; int tex[6],nu[6],nv[6]; } BBox;
int sz_bbox(){return sizeof(BBox);}
static int BHIDE=0; void hidebody(int v){BHIDE=v;} static float*MAT=0; void setmatte(float*p){MAT=p;}
static const BBox*BB=0; static int NBB=0; static const float*BTX=0; static float BC[3],BR=0; static float BN[256][3];
void setbody(const BBox*b,int n,const float*t,const float*bc,float br){ BB=b;NBB=n;BTX=t;BR=br; for(int k=0;k<3;k++)BC[k]=bc[k]; for(int i=0;i<n;i++)for(int f=0;f<6;f++)for(int k=0;k<3;k++){ const float*a=f<2?b[i].r:f<4?b[i].u:b[i].w; BN[i*6+f][k]=(f&1)?a[k]:-a[k]; } }
static inline int btrace(const float*o,const float*d,float tmax,float*t,int*id,float*uv){ if(!NBB) return 0; float e[3]={o[0]-BC[0],o[1]-BC[1],o[2]-BC[2]}; float b=dot3(e,d),c=dot3(e,e)-BR*BR; if(c>0&&(b>0||b*b<c)) return 0; int hit=0; for(int i=0;i<NBB;i++){ const BBox*s=BB+i; float a[3]={o[0]-s->c[0],o[1]-s->c[1],o[2]-s->c[2]}; float q[3]={dot3(a,s->r),dot3(a,s->u),dot3(a,s->w)},D[3]={dot3(d,s->r),dot3(d,s->u),dot3(d,s->w)}; float tn=-1e9f,tf=1e9f; int F=0; for(int k=0;k<3;k++){ float dd=fabsf(D[k])<1e-7f?1e-7f:D[k]; float iv=1/dd,u=(-s->h[k]-q[k])*iv,v=(s->h[k]-q[k])*iv; int sg=0; if(u>v){float w=u;u=v;v=w;sg=1;} if(u>tn){tn=u;F=k*2+sg;} if(v<tf)tf=v; } if(tn>=tf||tn<1e-3f||tn>=tmax) continue; tmax=tn;*t=tn;*id=i*6+F;hit=1; float l[3]={q[0]+D[0]*tn,q[1]+D[1]*tn,q[2]+D[2]*tn}; int ax=F/2; if(ax==0){ uv[0]=l[2]/(2*s->h[2])+.5f; uv[1]=.5f-l[1]/(2*s->h[1]); } else if(ax==1){ uv[0]=l[0]/(2*s->h[0])+.5f; uv[1]=.5f-l[2]/(2*s->h[2]); } else { uv[0]=l[0]/(2*s->h[0])+.5f; uv[1]=.5f-l[1]/(2*s->h[1]); } } return hit; }
static inline void balb(int id,const float*uv,float*a){ const BBox*s=BB+id/6; int f=id%6,nu=s->nu[f],nv=s->nv[f]; int u=(int)(uv[0]*nu),v=(int)(uv[1]*nv); u=u<0?0:u>=nu?nu-1:u; v=v<0?0:v>=nv?nv-1:v; const float*p=BTX+((size_t)s->tex[f]*32*32+v*32+u)*3; for(int k=0;k<3;k++)a[k]=p[k]; }
static inline const float*nrm(int f);
static inline void hemi(const float*n,uint32_t*s,float*d){ float a[3],b[3]; if(fabsf(n[1])<.9f){a[0]=n[2];a[1]=0;a[2]=-n[0];}else{a[0]=1;a[1]=0;a[2]=0;} float l=dot3(a,n); for(int k=0;k<3;k++)a[k]-=l*n[k]; norm3(a); b[0]=n[1]*a[2]-n[2]*a[1]; b[1]=n[2]*a[0]-n[0]*a[2]; b[2]=n[0]*a[1]-n[1]*a[0]; float r1=xf(s),r2=xf(s)*2*PI,r=sqrtf(r1),z=sqrtf(1-r1); for(int k=0;k<3;k++)d[k]=a[k]*r*cosf(r2)+b[k]*r*sinf(r2)+n[k]*z; }
static inline void sunj(uint32_t*s,float*l){ for(int k=0;k<3;k++) l[k]=SUN[k]+(xf(s)-.5f)*.030f; norm3(l); }
// what the ray sees without any overlay, kept between frames while the view stands still
typedef struct { float n[3],d[3],t; uint8_t al[3],f; uint16_t vis; uint16_t pad; } GB;
int sz_gb(){return sizeof(GB);}
static const float FN[8][3]={{-1,0,0},{1,0,0},{0,-1,0},{0,1,0},{0,0,-1},{0,0,1},{0,.92f,0},{0,.92f,0}};
static inline void ray(int x,int y,int sp,int H,int Wd,float f,const float*R,float*d){ float jx=fmodf(.5f+sp*.7548776662f,1.f),jy=fmodf(.5f+sp*.5698402910f,1.f); float u=(x+jx-Wd*.5f)/f,v=(H*.5f-y-jy)/f; for(int k=0;k<3;k++)d[k]=R[k]*u+R[3+k]*v+R[6+k]; norm3(d); }
static inline const float*nrm(int f){ return f<8?FN[f]:BN[f-8]; }
#define PLANT(f) ((f)==6||(f)==7)
static inline void base(const float*cam,const float*d,const float*wn,const float*wd,GB*g){ Hit h; int hw=trace(cam,d,500,&h,-1,0); uint32_t s; { union{float f;uint32_t i;}A={d[0]*917.3f+d[2]*331.7f},B={d[1]*517.9f+d[2]*97.1f}; s=seedh(A.i,B.i); } g->vis=0; float tb,uv[2]; int id; const float ip=1/PI;
  if(!BHIDE&&btrace(cam,d,hw?h.t:500.f,&tb,&id,uv)){ float a[3]; balb(id,uv,a); const float*n=BN[id]; float p[3]; for(int k=0;k<3;k++)p[k]=cam[k]+d[k]*tb+n[k]*.012f; float l[3]; sunj(&s,l); float nl=dot3(n,l),vs=0; Hit q; float t2,u2[2]; int i2; if(nl>0&&!btrace(p,l,200,&t2,&i2,u2)&&!trace(p,l,200,&q,-1,1)) vs=nl; float Es[3]={0,0,0},Eg[3]={0,0,0}; const int NR=5; for(int r=0;r<NR;r++){ float e[3]; hemi(n,&s,e); if(btrace(p,e,16,&t2,&i2,u2)){ float b2[3]; balb(i2,u2,b2); for(int k=0;k<3;k++)Es[k]+=b2[k]*.22f; continue; } if(trace(p,e,60,&q,-1,1)){ for(int k=0;k<3;k++){ Es[k]+=q.a[k]*.42f; Eg[k]+=q.a[k]*.62f*SUNI[k]*ip*2.2f; } continue; } float sc[3]; skyc(e,sc); for(int k=0;k<3;k++)Es[k]+=sc[k]*PI; } for(int k=0;k<3;k++){ Es[k]/=NR; Eg[k]/=NR; g->n[k]=a[k]*ip*(wn[k]*(SUNI[k]*vs+Eg[k])+wn[3+k]*Es[k]); g->d[k]=a[k]*ip*(wd[k]*(SUNI[k]*vs+Eg[k])+wd[3+k]*Es[k]); g->al[k]=(uint8_t)(clampf(sqrtf(a[k]),0,1)*255+.5f); } g->t=tb; g->f=(uint8_t)(8+id); return; }
  if(!hw){ g->t=1e9f; return; } shade(&h,cam,d,wn,g->n,0,0); shade(&h,cam,d,wd,g->d,0,0); g->t=h.t; g->f=h.face; for(int k=0;k<3;k++) g->al[k]=(uint8_t)(clampf(sqrtf(h.a[k]),0,1)*255+.5f);
  if(NBB){ float p[3]; const float*n=FN[h.face&7]; for(int k=0;k<3;k++)p[k]=cam[k]+d[k]*h.t+n[k]*.02f; float t2,u2[2]; int i2; float l[3]; sunj(&s,l); if(btrace(p,l,220,&t2,&i2,u2)){ float ws[9]={1,1,1,0,0,0,0,0,0},q[3]; shade(&h,cam,d,ws,q,0,0); for(int k=0;k<3;k++){ g->d[k]=fmaxf(g->d[k]-.86f*wd[k]*q[k],0); g->n[k]=fmaxf(g->n[k]-.86f*wn[k]*q[k],0); } }
    float e[3]={p[0]-BC[0],p[1]-BC[1],p[2]-BC[2]}; if(dot3(e,e)<900){ int oc=0; for(int r=0;r<4;r++){ float v[3]; hemi(n,&s,v); oc+=btrace(p,v,18,&t2,&i2,u2); } { int ov=0; for(int r=0;r<5;r++){ float v[3]={(xf(&s)-.5f)*.8f,1,(xf(&s)-.5f)*.8f}; norm3(v); ov+=btrace(p,v,40,&t2,&i2,u2); } if(ov){ float m=1-.58f*ov/5; for(int k=0;k<3;k++){ g->d[k]*=m; g->n[k]*=m; } } } if(oc){ float ws[9]={0,0,0,1,1,1,0,0,0},q[3]; shade(&h,cam,d,ws,q,0,0); for(int k=0;k<3;k++){ g->d[k]=fmaxf(g->d[k]-.80f*oc/4*wd[3+k]*q[k],0); g->n[k]=fmaxf(g->n[k]-.80f*oc/4*wn[3+k]*q[k],0); } } } } }
// Render a half-open rectangle while retaining the full frame's coordinates
// and buffer stride. Snapshot the caller's bounds before launching OMP workers.
typedef struct { int x0,y0,x1,y1; } RenderRegion;
static _Thread_local RenderRegion region;
void restrict_region(int x0,int y0,int x1,int y1){
  region=(RenderRegion){x0,y0,x1,y1};
}
static inline RenderRegion render_bounds(int Wd,int H){
  RenderRegion r=region;
  if(!(r.x0|r.y0|r.x1|r.y1)) return (RenderRegion){0,0,Wd,H};
  if(r.x0<0) r.x0=0;
  if(r.y0<0) r.y0=0;
  if(r.x1>Wd) r.x1=Wd;
  if(r.y1>H) r.y1=H;
  if(r.x1<=r.x0||r.y1<=r.y0) return (RenderRegion){0,0,0,0};
  return r;
}
void gbuf(int H,int Wd,float f,const float*cam,const float*R,int spp,const float*wn,const float*wd,GB*G){
  const RenderRegion crop=render_bounds(Wd,H);
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=crop.y0;y<crop.y1;y++) for(int x=crop.x0;x<crop.x1;x++) for(int s=0;s<spp;s++){ float d[3]; ray(x,y,s,H,Wd,f,R,d); base(cam,d,wn,wd,G+((size_t)y*Wd+x)*spp+s); } }
void gvis(int H,int Wd,float f,const float*cam,const float*R,int spp,const VBox*V,int nv,GB*G){  // which points each box camera really sees
  const RenderRegion crop=render_bounds(Wd,H);
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=crop.y0;y<crop.y1;y++) for(int x=crop.x0;x<crop.x1;x++) for(int s=0;s<spp;s++){ GB*g=G+((size_t)y*Wd+x)*spp+s; if(g->t>1e8f) continue; float d[3]; ray(x,y,s,H,Wd,f,R,d); const float*n=nrm(g->f); float p[3]; for(int k=0;k<3;k++)p[k]=cam[k]+d[k]*g->t+n[k]*.02f; for(int i=0;i<nv;i++){ const VBox*v=V+i; float q[3]; loc(v,p,q); if(q[2]<.3f||q[2]>v->d||fabsf(q[0])>v->t*q[2]||fabsf(q[1])>v->t*q[2]) continue; float e[3]={v->p[0]-p[0],v->p[1]-p[1],v->p[2]-p[2]}; float L=sqrtf(dot3(e,e)); for(int k=0;k<3;k++)e[k]/=L; if(!PLANT(g->f)&&dot3(e,n)<=0) continue; Hit h; if(!trace(p,e,L-.3f,&h,-1,3)) g->vis|=1u<<v->id; } } }
// light in the air: along each pixel ray, which of 32 steps inside the box are reached from its camera
void airmask(int H,int Wd,float f,const float*cam,const float*R,const VBox*v,const GB*G,int spp,uint32_t*M){
  const RenderRegion crop=render_bounds(Wd,H);
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=crop.y0;y<crop.y1;y++) for(int x=crop.x0;x<crop.x1;x++){ uint32_t m=0; float d[3]; ray(x,y,0,H,Wd,f,R,d); float a0,a1; int s0,s1; if(bint(v,cam,d,&a0,&a1,&s0,&s1)){ float th=G?G[((size_t)y*Wd+x)*spp].t:1e9f; float j=fmodf(52.9829189f*fmodf(.06711056f*x+.00583715f*y,1.f),1.f); for(int k=0;k<32;k++){ float t=a0+(a1-a0)*(k+j)/32; if(t>th) break; float p[3],e[3]; for(int i=0;i<3;i++){p[i]=cam[i]+d[i]*t;e[i]=v->p[i]-p[i];} float L=sqrtf(dot3(e,e)); for(int i=0;i<3;i++)e[i]/=L; Hit h; if(L<1.2f||!trace(p,e,L-.3f,&h,-1,3)) m|=1u<<k; } } M[(size_t)y*Wd+x]=m; } }
typedef struct { float c[3],r[3],u[3],w[3],h[3]; float op; } Glass; int sz_glass(){return sizeof(Glass);}
typedef struct { float ev,fog,fogd,skymix,time; float fogc[3]; float dusk; int dayb; float dayd,daya,daysoft; float lift; float warm,wave,wp[3]; } Look;
int sz_look(){return sizeof(Look);}
static const float WT[3]={.42f,-.10f,-.42f};
static inline float gin(const Gem*b,const float*p){ float e=1e9f; for(int k=0;k<b->n;k++) e=fminf(e,-(dot3(b->pl[k],p)+b->pl[k][3])); return e; }  // depth of a point inside the body, negative outside
static inline int gseen(const Gem*b,const float*o,const float*d,float th){ float a0=0,a1=1e9f; for(int k=0;k<b->n;k++){ float A=dot3(b->pl[k],o)+b->pl[k][3],B=dot3(b->pl[k],d); if(fabsf(B)<1e-9f){ if(A>0) return 0; continue; } float u=-A/B; if(B>0) a1=fminf(a1,u); else a0=fmaxf(a0,u); if(a0>=a1) return 0; } return a0<th; }  // does the ray meet it before th
void frame4(int H,int Wd,float f,const float*cam,const float*R,int spp,const float*wn,const float*wd,const GB*GBUF,const Look*K,const float*bg,const VBox*V,int nv,uint32_t*const*AM,const Gem*Gm,int ng,const Slab*S,int ns,const Glow*L,int nl,const Glass*GL,const float*TXT,size_t ts,const float*NOI,float*img,float*glow,float*dep,float*mask){
  if(!ginit){ for(int i=0;i<=4096;i++)G22[i]=powf(i/4096.f,2.2f); ginit=1; } { int off=0,s=512; for(int i=0;i<10;i++){MS[i]=s;MO[i]=off;off+=s*s*3;s/=2; if(s<1)s=1;} }
  const RenderRegion crop=render_bounds(Wd,H);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=crop.y0;y<crop.y1;y++) for(int x=crop.x0;x<crop.x1;x++){ float acc[3]={0,0,0},gl[3]={0,0,0},dsum=0,ms=0,mm=0;
    float air[16]; for(int i=0;i<nv;i++){ air[i]=-1; if(AM&&AM[i]&&V[i].op>0&&V[i].fill>0){ float d[3]; ray(x,y,0,H,Wd,f,R,d); VBox F=V[i]; F.d=26.f>F.d?26.f:F.d; float a0,a1; int s0,s1; air[i]=0; if(bint(&F,cam,d,&a0,&a1,&s0,&s1)){ uint32_t m=AM[i][(size_t)y*Wd+x]; float j=fmodf(52.9829189f*fmodf(.06711056f*x+.00583715f*y,1.f),1.f); float sum=0,dt=(a1-a0)/32; for(int k=0;k<32;k++) if(m>>k&1){ float t=a0+dt*(k+j); float p[3],q[3]; for(int c=0;c<3;c++)p[c]=cam[c]+d[c]*t; loc(V+i,p,q); if(q[2]>V[i].d) continue; sum+=1.f/(.45f+.0062f*q[2]*q[2]); } air[i]=sum*dt; } } }
    for(int sp=0;sp<spp;sp++){ float d[3]; ray(x,y,sp,H,Wd,f,R,d); float px1=1.f/f; float C[3],G[3]={0,0,0}; GB tmp; const GB*g; if(GBUF) g=GBUF+((size_t)y*Wd+x)*spp+sp; else { base(cam,d,wn,wd,&tmp); g=&tmp; } float th=g->t; float veil=0;
      if(th<1e8f){ float q[3],p[3]; const float*n=nrm(g->f); for(int k=0;k<3;k++){ q[k]=g->d[k]*(1-K->dusk)*(1+K->warm*WT[k])+g->n[k]*K->dusk; p[k]=cam[k]+d[k]*th; } float al[3]; for(int k=0;k<3;k++){ float a=g->al[k]*(1/255.f); al[k]=a*a; }
        for(int i=0;i<nl;i++){ float v[3]={L[i].p[0]-p[0],L[i].p[1]-p[1],L[i].p[2]-p[2]}; float r2=dot3(v,v); if(r2>900) continue; float c=PLANT(g->f)?.6f:dot3(v,n)/sqrtf(r2+1e-4f); if(c<=0) continue; c/=r2+L[i].soft; for(int k=0;k<3;k++) q[k]+=al[k]*L[i].col[k]*c; }
        float px=th*px1; float las[3]={0,0,0};
        for(int i=0;i<nv;i++){ const VBox*v=V+i; if(v->op<=0||v->d<.1f) continue; float z[3]; loc(v,p,z); float e=fminf(fminf(v->t*z[2]-fabsf(z[0]),v->t*z[2]-fabsf(z[1]))*(1/sqrtf(1+v->t*v->t)),v->d-z[2]); if(z[2]<=0) continue; if(v->laser>0){ float lw=fmaxf(.05f,.8f*px); float l=clampf(1.4f-fabsf(e)/lw,0,1)*v->laser*v->op; for(int k=0;k<3;k++) las[k]+=v->col[k]*l; } if(e>0&&v->lit>0&&(g->vis>>v->id&1)){ float c=PLANT(g->f)?.7f:.35f+.65f*fmaxf(0,((v->p[0]-p[0])*n[0]+(v->p[1]-p[1])*n[1]+(v->p[2]-p[2])*n[2])/sqrtf(dot3(z,z)+1e-4f)); float s=v->lit*v->op*c/(.30f+.0045f*z[2]*z[2]); for(int k=0;k<3;k++) q[k]+=al[k]*v->col[k]*s; } }
        if(K->dayb>=0&&K->daya>0){ const VBox*v=V+K->dayb; float z[3]; loc(v,p,z); float e=fminf(fminf(v->t*z[2]-fabsf(z[0]),v->t*z[2]-fabsf(z[1])),K->dayd-z[2]); float m=clampf(e/fmaxf(K->daysoft,1.2f*px)+.5f,0,1)*K->daya; for(int k=0;k<3;k++) q[k]=q[k]*(1-m)+g->d[k]*K->lift*m; }
        for(int i=0;i<ng;i++){ const Gem*b=Gm+i; if(b->day<=0) continue; float m=clampf(gin(b,p)/fmaxf(.05f,1.2f*px)+.5f,0,1)*b->day; for(int k=0;k<3;k++) q[k]=q[k]*(1-m)+g->d[k]*K->lift*m; }
        float wm=0; if(K->wave>0){ float v[3]={p[0]-K->wp[0],p[1]-K->wp[1],p[2]-K->wp[2]}; float D=sqrtf(dot3(v,v)); wm=clampf((K->wave-D)/5.f,0,1); wm=wm*wm*(3-2*wm); for(int k=0;k<3;k++) q[k]=q[k]*(1-wm)+g->d[k]*(1+K->warm*WT[k])*wm; float r=(K->wave-1.0f-D)/.42f,r2=(K->wave-1.0f-D)/2.4f; float fl=(expf(-r*r)*.62f+expf(-r2*r2)*.10f)*clampf(1.5f-K->wave/80.f,0,1); static const float WC[3]={.75f,.95f,1.f}; for(int k=0;k<3;k++) las[k]+=WC[k]*fl; }
        float fg=1-expf(-fmaxf(0,th-K->fogd)*K->fog); fg*=clampf(1.15f-(p[1]-14)*.012f,0,1)*(1-wm); for(int k=0;k<3;k++) q[k]=q[k]*(1-fg)+K->fogc[k]*fg; tone(q,K->ev,C); for(int k=0;k<3;k++){ C[k]=C[k]+las[k]*(1-C[k]); G[k]+=las[k]*.35f; } }
      else { float gy=(y+.5f)/H; for(int k=0;k<3;k++) C[k]=bg[k]*(1-gy)+bg[3+k]*gy; }
      // photo slabs
      { float bt=th; int bi=-1,bf=0; float bl[3]; for(int i=0;i<ns;i++){ if(S[i].op<=.004f) continue; float t,l[3]; int fc; if(shit(S+i,cam,d,&t,&fc,l)&&t<bt){ bt=t;bi=i;bf=fc;bl[0]=l[0];bl[1]=l[1];bl[2]=l[2]; } } if(bi>=0){ float em,sc[3]; sshade(S+bi,bf,bl,d,TXT,ts,NOI,bt*px1,sc,&em); float o=S[bi].op; for(int k=0;k<3;k++){ C[k]=C[k]*(1-o)+sc[k]*o; G[k]=G[k]*(1-o)+sc[k]*em*o; } if(o>.5f) th=bt; veil=o; mm+=o*S[bi].mt; } }
      if(GL&&GL->op>0){ float a[3]={cam[0]-GL->c[0],cam[1]-GL->c[1],cam[2]-GL->c[2]}; float q[3]={dot3(a,GL->r),dot3(a,GL->u),dot3(a,GL->w)},D[3]={dot3(d,GL->r),dot3(d,GL->u),dot3(d,GL->w)}; float tn=-1e9f,tf=1e9f; int F=0; for(int k=0;k<3;k++){ float dd=fabsf(D[k])<1e-7f?1e-7f:D[k]; float iv=1/dd,u=(-GL->h[k]-q[k])*iv,v=(GL->h[k]-q[k])*iv; int sg=0; if(u>v){float w=u;u=v;v=w;sg=1;} if(u>tn){tn=u;F=k*2+sg;} if(v<tf)tf=v; }
        if(tn<tf&&tn>.05f&&tn<th&&F!=3){ float l[3]={q[0]+D[0]*tn,q[1]+D[1]*tn,q[2]+D[2]*tn}; float cs=fabsf(D[F/2]); float fr=.055f+.60f*powf(1-cs,4); float ry=F/2==1?-D[1]:D[1]; float g=clampf(.5f+ry*.9f,0,1); float s=(F/2==2?l[0]/GL->h[0]:l[2]/GL->h[2])*.5f+l[1]/GL->h[1]*.42f*GL->h[1]/GL->h[0]; float st=(s>.46f&&s<.56f)||(s>.61f&&s<.645f)?.17f:0; float A=clampf(fr+st,0,.8f)*GL->op; for(int k=0;k<3;k++){ float R_=bg[3+k]*(1-g)+bg[k]*g; R_=R_*.85f+st*(.55f+.45f*(1-K->dusk)); C[k]=C[k]*(1-A)+fminf(R_,1.2f)*A; } } }
      ms+=veil;
      float clr=0; for(int i=0;i<ng;i++) if(Gm[i].clear>clr&&gseen(Gm+i,cam,d,th)) clr=Gm[i].clear;
      // view boxes
      for(int i=0;i<nv;i++){ const VBox*v=V+i; if(v->op<=0||v->d<.1f) continue; float a0,a1; int s0,s1; if(!bint(v,cam,d,&a0,&a1,&s0,&s1)||a0>=th) continue; float e1=a1<th?a1:th; float p[3],q[3],a=0,gg=0; float len=e1-a0; float in=air[i]>=0?air[i]:len*.55f; a=1-expf(-v->fill*in);
        for(int e=0;e<2;e++){ float t=e?a1:a0; int s=e?s1:s0; if(s<0||(e&&a1>=th)) continue; for(int k=0;k<3;k++)p[k]=cam[k]+d[k]*t; loc(v,p,q); float nz; { float il=1/sqrtf(1+v->t*v->t); const float*ax=s<2?v->R:v->R+3; float sg=(s&1)?-1:1; float n[3]; if(s==4) for(int k=0;k<3;k++) n[k]=v->R[6+k]; else for(int k=0;k<3;k++) n[k]=(sg*ax[k]-v->t*v->R[6+k])*il; nz=fabsf(dot3(n,d)); } float gr; float ed=fedge(v,s,q,t*px1,&gr); float fr=(1-nz)*(1-nz); float w=e?.65f:1.f; a=1-(1-a)*(1-clampf(w*(v->face*(.45f+1.1f*fr)+v->edge*expf(-ed*.95f)),0,.85f)); gg+=gr*v->grid*w; }
        a*=v->op*(1-veil*.55f)*(1-clr); gg*=v->op*(1-veil)*(1-clr); for(int k=0;k<3;k++){ C[k]+=v->col[k]*a*(1-C[k]*.85f); C[k]+=(v->col[k]*.5f+.5f)*gg*(1-C[k]); G[k]+=v->col[k]*a*.10f; } }
      for(int k=0;k<3;k++){acc[k]+=C[k];gl[k]+=G[k];} dsum+=th>400?400:th; }
    int p=y*Wd+x; for(int k=0;k<3;k++){img[3*p+k]=acc[k]/spp;glow[3*p+k]=gl[k]/spp;} dep[p]=dsum/spp; if(mask) mask[p]=ms/spp; if(MAT) MAT[p]=mm/spp; }
}

void bodyid(int H,int Wd,float f,const float*cam,const float*R,int spp,const uint8_t*part,int np,float*out){
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++) for(int x=0;x<Wd;x++){ float c[4]={0,0,0,0}; for(int s=0;s<spp;s++){ float d[3]; ray(x,y,s,H,Wd,f,R,d); Hit h; int hw=trace(cam,d,500,&h,-1,0); float tb,uv[2]; int id; if(btrace(cam,d,hw?h.t:500.f,&tb,&id,uv)){ int b=id/6; int k=b<np?part[b]:1; if(k<4) c[k]+=1; } } for(int k=1;k<4;k++) out[((size_t)y*Wd+x)*3+k-1]=c[k]/spp; } }

// only the memories: how much of each pixel shows one of them, with the head and the village in front of them or not
void matte4(int H,int Wd,float f,const float*cam,const float*R,int spp,const Slab*S,int ns,int x0,int x1,int y0,int y1,float*out){
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++){ float m=0; for(int s=0;s<spp;s++){ float d[3]; ray(x,y,s,H,Wd,f,R,d); float bt=1e9f; int bi=-1; for(int i=0;i<ns;i++){ if(S[i].op<=.004f) continue; float t,l[3]; int fc; if(shit(S+i,cam,d,&t,&fc,l)&&t<bt){ bt=t;bi=i; } } if(bi<0||S[bi].mt<=0) continue; float tb,uv[2]; int id; if(btrace(cam,d,bt,&tb,&id,uv)) continue; Hit h; if(trace(cam,d,bt,&h,-1,0)) continue; m+=S[bi].op*S[bi].mt; } out[(size_t)y*Wd+x]=m/spp; } }
