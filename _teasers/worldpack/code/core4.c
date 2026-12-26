#include "core.h"
int NX,NY,NZ,NM,NT; uint16_t*W; uint8_t*DF; Model*MD; float*TX,*TE,*TAV; int*TM; float*GT; int32_t*FI; float*LM; uint8_t*SV; int32_t*PI_; float*PB; float*SKY; int SKH,SKW; float SUN[3],SUNI[3];
static inline int boxhit(const float*o,const float*inv,const float*b,const int*g,float tmin,float*t,int*face){ float tn=-1e30f,tf=1e30f; int f=-1; for(int k=0;k<3;k++){ float a=(g[k]+b[k]-o[k])*inv[k],c=(g[k]+b[3+k]-o[k])*inv[k]; int s=0; if(a>c){float q=a;a=c;c=q;s=1;} if(a>tn){tn=a;f=k*2+s;} if(c<tf)tf=c; } if(tn>=tf||tn<tmin) return 0; *t=tn;*face=f; return 1; }
int trace(const float*o,const float*d0,float tmax,Hit*h,int self,int nowater){
  float d[3],inv[3]; int dim[3]={NX,NY,NZ}; float tn=0,tf=tmax; int ax=-1; for(int k=0;k<3;k++){ d[k]=fabsf(d0[k])<1e-7f?(d0[k]<0?-1e-7f:1e-7f):d0[k]; inv[k]=1.f/d[k]; float a=-o[k]*inv[k],b=(dim[k]-o[k])*inv[k]; if(a>b){float q=a;a=b;b=q;} if(a>tn){tn=a;ax=k;} if(b<tf)tf=b; }
  if(tn>=tf) return 0; float t=tn; int g[3]; for(int k=0;k<3;k++){ float p=o[k]+d[k]*(t+1e-4f); g[k]=(int)floorf(p); if(g[k]<0)g[k]=0; if(g[k]>=dim[k])g[k]=dim[k]-1; }
  int face=ax<0?-1:ax*2+(d[ax]>0?0:1); int SS=NX*NZ; int first=1;
  for(int it=0;it<900;it++){
    int id=(g[1]*NZ+g[2])*NX+g[0]; int w=W[id];
    if(!w){ int k=DF[id]; if(k>1){ float te=1e30f; int ba=0; int bb=0; for(int a=0;a<3;a++){ int b=d[a]>0?g[a]+k:g[a]-(k-1); float ta=(b-o[a])*inv[a]; if(ta<te){te=ta;ba=a;bb=b;} } t=te; if(t>=tf) return 0; for(int a=0;a<3;a++){ if(a==ba) g[a]=d[a]>0?bb:bb-1; else { int q=(int)floorf(o[a]+d[a]*t); int lo=g[a]-(k-1),hi=g[a]+(k-1); g[a]=q<lo?lo:q>hi?hi:q; } } if(g[ba]<0||g[ba]>=dim[ba]) return 0; for(int a=0;a<3;a++) if(g[a]<0||g[a]>=dim[a]) return 0; face=ba*2+(d[ba]>0?0:1); first=0; continue; } }
    else if(id!=self){ const Model*m=MD+w; float ht=-1; int hf=0; const float*px=0; float uu=0,vv=0; int tx=0; float*pp;
      if(m->kind==1){ if(m->top>=1.f){ if(face>=0){ ht=t; hf=face; } } else { float b[6]={0,0,0,1,m->top,1}; float q; int f; if(boxhit(o,inv,b,g,0,&q,&f)&&q<tf){ ht=q; hf=f; } }
        if(ht>=0){ float l[3]={o[0]+d[0]*ht-g[0],o[1]+d[1]*ht-g[1],o[2]+d[2]*ht-g[2]}; fuv(hf,l,&uu,&vv); tx=m->tex[hf]; texel(tx,uu,vv,&pp); px=pp; if((m->flags&1)&&px[3]<.5f) ht=-1; } }
      else if(m->kind==2){ float best=1e30f; for(int b=0;b<m->nbox;b++){ float q; int f; if(boxhit(o,inv,m->box[b].b,g,1e-4f,&q,&f)&&q<best&&q<tf){ float l[3]={o[0]+d[0]*q-g[0],o[1]+d[1]*q-g[1],o[2]+d[2]*q-g[2]}; float u,v; fuv(f,l,&u,&v); texel(m->box[b].tex[f],u,v,&pp); if(pp[3]<.5f) continue; best=q; ht=q; hf=f; px=pp; uu=u; vv=v; tx=m->box[b].tex[f]; } } }
      else if(m->kind==3&&!(nowater&2)){ uint32_t s=seedh(id,77); float jx=(xf(&s)-.5f)*.3f,jz=(xf(&s)-.5f)*.3f; float best=1e30f; for(int q=0;q<2;q++){ float nx=1,nz=q?1:-1; float den=nx*d[0]+nz*d[2]; if(fabsf(den)<1e-5f) continue; float cx=g[0]+.5f+jx,cz=g[2]+.5f+jz; float tt=(nx*(cx-o[0])+nz*(cz-o[2]))/den; if(tt<1e-4f||tt>=best||tt>tf) continue; float lx=o[0]+d[0]*tt-cx,ly=o[1]+d[1]*tt-g[1]; float u=lx/.72f+.5f; if(u<0||u>=1||ly<0||ly>=1) continue; texel(m->tex[0],u,1-ly,&pp); if(pp[3]<.5f) continue; best=tt; ht=tt; hf=6+q; px=pp; uu=u; vv=1-ly; tx=m->tex[0]; } }
      else if(m->kind==4&&!nowater){ int up=(g[1]+1<NY)&&MD[W[id+SS]].kind==4; float b[6]={0,0,0,1,up?1.f:m->top,1}; float q; int f; if(boxhit(o,inv,b,g,-1e-3f,&q,&f)&&q<tf&&!(self==-2)){ int same=0; if(face>=0&&f==face&&f!=3){ int nb[3]={g[0],g[1],g[2]}; nb[f/2]+=(f&1)?1:-1; if(nb[f/2]>=0&&nb[f/2]<dim[f/2]) same=MD[W[(nb[1]*NZ+nb[2])*NX+nb[0]]].kind==4; } if(!same){ ht=q<0?0:q; hf=f; float l[3]={o[0]+d[0]*ht-g[0],o[1]+d[1]*ht-g[1],o[2]+d[2]*ht-g[2]}; fuv(f,l,&uu,&vv); tx=m->tex[f]; texel(tx,uu,vv,&pp); px=pp; } } }
      if(ht>=0&&ht<=tmax){ h->t=ht;h->id=id;h->face=hf;h->tex=tx&1023;h->kind=m->kind;h->type=w;h->u=uu;h->v=vv; h->n[0]=h->n[1]=h->n[2]=0; if(hf<6)h->n[hf/2]=(hf&1)?1.f:-1.f; else { float s=(d[0]+(hf==7?d[2]:-d[2]))>0?-1:1; h->n[0]=s*.7071f; h->n[2]=(hf==7?s:-s)*.7071f; } tinted(tx&1023,px,id,h->a); h->em=TE[tx&1023]; return 1; }
    }
    // step to next cell
    float te=1e30f; int ba=0; for(int a=0;a<3;a++){ float ta=((d[a]>0?g[a]+1:g[a])-o[a])*inv[a]; if(ta<te){te=ta;ba=a;} } t=te; if(t>=tf) return 0; g[ba]+=d[ba]>0?1:-1; if(g[ba]<0||g[ba]>=dim[ba]) return 0; face=ba*2+(d[ba]>0?0:1); first=0;
  }
  return 0;
}
static inline float bil16(const uint8_t*s,float u,float v){ u=u*16-.5f; v=v*16-.5f; if(u<0)u=0; if(v<0)v=0; if(u>14.999f)u=14.999f; if(v>14.999f)v=14.999f; int a=(int)u,b=(int)v; float fu=u-a,fv=v-b; const uint8_t*p=s+b*16+a; return ((p[0]*(1-fu)+p[1]*fu)*(1-fv)+(p[16]*(1-fu)+p[17]*fu)*fv)*(1/255.f); }
// w: [sun, sky, emissive] weights as RGB triplets (9 floats)
void shade(const Hit*h,const float*o,const float*d,const float*w,float*out,float time,int depth){
  if(h->kind==4){ // water: reflection + refraction to the bed
    float p[3]; for(int k=0;k<3;k++)p[k]=o[k]+d[k]*h->t; float n[3]={h->n[0],h->n[1],h->n[2]}; if(h->face==3){ float a=.045f; n[0]+=a*(sinf(p[0]*2.1f+time*1.7f)+.6f*sinf(p[2]*3.7f-time*1.1f+p[0])); n[2]+=a*(cosf(p[2]*2.3f-time*1.4f)+.6f*sinf(p[0]*3.1f+time*1.3f)); norm3(n);} float c=-dot3(d,n); if(c<0.02f)c=.02f; float F=.02f+.98f*powf(1-c,5); float r[3]; for(int k=0;k<3;k++)r[k]=d[k]+2*c*n[k]; norm3(r); if(r[1]<.02f)r[1]=.02f; float q[3]={p[0]+n[0]*1e-3f,p[1]+n[1]*1e-3f,p[2]+n[2]*1e-3f}; float R[3]; Hit g; if(depth<1&&trace(q,r,120,&g,-1,1)) shade(&g,q,r,w,R,time,2); else { skyc(r,R); for(int k=0;k<3;k++)R[k]*=w[3+k]; float s=dot3(r,SUN); if(s>.0f){ float gl=expf((s-1)*900.f)*22.f; for(int k=0;k<3;k++)R[k]+=gl*w[k]; } }
    float B[3]={0,0,0}; float dist=3; float dd[3]; float eta=1/1.33f; float cs=sqrtf(1-eta*eta*(1-c*c)); for(int k=0;k<3;k++)dd[k]=eta*d[k]+(eta*c-cs)*n[k]; norm3(dd); float q2[3]={p[0]-n[0]*2e-3f,p[1]-n[1]*2e-3f,p[2]-n[2]*2e-3f}; if(trace(q2,dd,30,&g,-1,1)){ shade(&g,q2,dd,w,B,time,2); dist=g.t; }
    float ab[3]={1.05f,.34f,.20f}; float E=0; float up[3]={0,1,0}; float sc[3]={.012f,.075f,.15f}; int pi=PI_[h->id]; float am[3]={1,1,1}; if(pi>=0){ const float*P=PB+(size_t)pi*54; for(int k=0;k<3;k++) am[k]=w[k]*(P[3*9+k]+SUNI[k]*SUN[1]*.8f)+w[3+k]*P[3*9+3+k]+w[6+k]*P[3*9+6+k]; } for(int k=0;k<3;k++){ float T=expf(-ab[k]*dist); float base=B[k]*T+sc[k]*am[k]*(1-expf(-1.3f*dist)); out[k]=F*R[k]+(1-F)*base+ (h->a[k]*.10f)*am[k]*(1/PI); } return; }
  float E[3]; const float*n=h->n; int fi=(h->face<6&&h->kind==1)?FI[h->id*6+h->face]:-1;
  if(fi>=0){ float nl=dot3(n,SUN); float sv=nl>0?bil16(SV+(size_t)fi*256,h->u,h->v)*nl:0; const float*lm=LM+(size_t)fi*(L4*L4*9); float u=h->u*(L4-1),v=h->v*(L4-1); int a=(int)u,b=(int)v; if(a>L4-2)a=L4-2; if(b>L4-2)b=L4-2; float fu=u-a,fv=v-b; const float*p00=lm+(b*L4+a)*9,*p01=p00+9,*p10=p00+L4*9,*p11=p10+9; float w00=(1-fu)*(1-fv),w01=fu*(1-fv),w10=(1-fu)*fv,w11=fu*fv; float e[9]; for(int k=0;k<9;k++) e[k]=p00[k]*w00+p01[k]*w01+p10[k]*w10+p11[k]*w11; for(int k=0;k<3;k++) E[k]=w[k]*(e[k]+SUNI[k]*sv)+w[3+k]*e[3+k]+w[6+k]*e[6+k]; }
  else { int pi=PI_[h->id]; float e[9]={0}; float nl; float nn[3]={n[0],n[1],n[2]}; float leaf=0; if(h->kind==3){ nn[0]*=.35f;nn[2]*=.35f;nn[1]=.92f; leaf=1; } if(pi>=0){ const float*P=PB+(size_t)pi*54; float s=0; for(int a=0;a<3;a++){ float x=nn[a]*nn[a]; const float*q=P+(a*2+(nn[a]>0?1:0))*9; for(int k=0;k<9;k++) e[k]+=x*q[k]; s+=x; } for(int k=0;k<9;k++) e[k]/=s; }
    nl=leaf?.35f+.65f*fabsf(dot3(n,SUN)):dot3(n,SUN); float sv=0; if(nl>0&&(w[0]+w[1]+w[2])>1e-4f){ float p[3]; for(int k=0;k<3;k++)p[k]=o[k]+d[k]*h->t+n[k]*3e-3f; if(leaf) p[1]+=.02f; Hit g; sv=trace(p,SUN,200,&g,leaf?h->id:-1,1)?0:nl; if(leaf) sv*=.8f; } for(int k=0;k<3;k++) E[k]=w[k]*(e[k]+SUNI[k]*sv)+w[3+k]*e[3+k]+w[6+k]*e[6+k]; }
  for(int k=0;k<3;k++) out[k]=h->a[k]*E[k]*(1/PI);
  if(h->em>0){ float g=6.5f*h->em; for(int k=0;k<3;k++) out[k]+=h->a[k]*g*(.35f+.65f*w[6+k]); }
}
// ------------------------------------------------------------------ baking
static void basis(const float*n,float*a,float*b){ if(fabsf(n[1])<.9f){a[0]=n[2];a[1]=0;a[2]=-n[0];}else{a[0]=1;a[1]=0;a[2]=0;} norm3(a); b[0]=n[1]*a[2]-n[2]*a[1]; b[1]=n[2]*a[0]-n[0]*a[2]; b[2]=n[0]*a[1]-n[1]*a[0]; norm3(b); }
static float*TL; static int NTL; // torch lights: x y z r g b
void set_torches(float*p,int n){TL=p;NTL=n;}
static inline void sundir(uint32_t*s,float*l,float ang){ float a[3],b[3]; basis(SUN,a,b); float r=ang*sqrtf(xf(s)),ph=2*PI*xf(s); for(int k=0;k<3;k++) l[k]=SUN[k]+r*(cosf(ph)*a[k]+sinf(ph)*b[k]); norm3(l); }
static void torchE(const float*p,const float*n,float*E,uint32_t*s,int one){ for(int q=0;q<NTL;q++){ const float*L=TL+q*6; float v[3]={L[0]-p[0],L[1]-p[1],L[2]-p[2]}; float r2=dot3(v,v); if(r2>200) continue; float r=sqrtf(r2); float c=n?(v[0]*n[0]+v[1]*n[1]+v[2]*n[2])/r:1; if(c<=0) continue; for(int k=0;k<3;k++)v[k]/=r; Hit g; float o[3]={p[0],p[1],p[2]}; if(r>.9f&&trace(o,v,r-.55f,&g,-1,1)) continue; float a=c/(r2+.35f); for(int k=0;k<3;k++)E[k]+=L[3+k]*a; } }
static void gather(const float*p,const float*n,int spp,uint32_t*s,float*E,int self,int nb){ // returns 9 floats irradiance
  float a[3],b[3]; basis(n,a,b); for(int k=0;k<9;k++)E[k]=0; float c0=xf(s),c1=xf(s);
  for(int i=0;i<spp;i++){ float r1=fmodf(c0+i*.7548776662f,1.f),r2=fmodf(c1+i*.5698402910f,1.f); float r=sqrtf(r1),ph=2*PI*r2; float z=sqrtf(1-r1); float d[3]; for(int k=0;k<3;k++) d[k]=a[k]*r*cosf(ph)+b[k]*r*sinf(ph)+n[k]*z; float o[3]={p[0],p[1],p[2]}; float T[3]={1,1,1}; int sf=self;
    for(int bn=0;bn<nb;bn++){ Hit h; if(!trace(o,d,160,&h,sf,0)){ float c[3]; skyc(d,c); for(int k=0;k<3;k++)E[3+k]+=T[k]*c[k]; break; }
      if(h.em>0){ for(int k=0;k<3;k++)E[6+k]+=T[k]*h.a[k]*6.5f; break; }
      const float*av=TAV+h.tex*3; float al[3]; { int m=TM[h.tex]; int c=h.id%(NX*NZ); for(int k=0;k<3;k++) al[k]=av[k]; if(m==1||m==2||m==3){ const float*g=(m==3?GT+NX*NZ*6:m==2?GT+NX*NZ*3:GT)+c*3; for(int k=0;k<3;k++)al[k]*=g[k]; } } if(h.kind==4){al[0]=.05f;al[1]=.12f;al[2]=.22f;}
      float q[3]; for(int k=0;k<3;k++) q[k]=o[k]+d[k]*h.t+h.n[k]*2e-3f; float l[3]; sundir(s,l,.016f); float nl=dot3(h.n,l); Hit g; for(int k=0;k<3;k++) T[k]*=al[k]; if(nl>0&&!trace(q,l,200,&g,-1,1)) for(int k=0;k<3;k++) E[k]+=T[k]*SUNI[k]*nl*(1/PI);
      if(bn==0&&NTL){ float te[3]={0,0,0}; torchE(q,h.n,te,s,0); for(int k=0;k<3;k++)E[6+k]+=T[k]*te[k]*(1/PI); }
      float pm=fmaxf(T[0],fmaxf(T[1],T[2])); if(bn>0){ if(xf(s)>pm) break; for(int k=0;k<3;k++)T[k]/=pm; }
      float na[3],nb_[3]; basis(h.n,na,nb_); float u1=xf(s),u2=xf(s)*2*PI; float rr=sqrtf(u1),zz=sqrtf(1-u1); for(int k=0;k<3;k++){ d[k]=na[k]*rr*cosf(u2)+nb_[k]*rr*sinf(u2)+h.n[k]*zz; o[k]=q[k]; } sf=-1; } }
  for(int k=0;k<9;k++)E[k]*=PI/spp; torchE(p,n,E+6,s,0);
}
void bake_faces(const int32_t*list,int n,int spp,int sspp,int do_ind){ // list: id*6+face
  #pragma omp parallel for schedule(dynamic,32)
  for(int i=0;i<n;i++){ int id=list[i]/6,f=list[i]%6; int g[3]={id%NX,id/(NX*NZ),(id/NX)%NZ}; int ax=f/2; float nn[3]={0,0,0}; nn[ax]=(f&1)?1:-1; float top=MD[W[id]].top; uint32_t s=seedh(list[i],91);
    for(int b=0;b<16;b++)for(int a=0;a<16;a++){ int px=b*16+a; float nl=dot3(nn,SUN); if(nl<=0){SV[(size_t)i*256+px]=0;continue;} float u=(a+.5f)/16,v=(b+.5f)/16; float l[3]; if(f<2){l[0]=f;l[2]=f==0?u:1-u;l[1]=1-v;} else if(f<4){l[0]=u;l[2]=v;l[1]=f==3?top:0;} else {l[2]=f-4;l[0]=f==4?1-u:u;l[1]=1-v;} float p[3]; for(int k=0;k<3;k++)p[k]=g[k]+l[k]+nn[k]*2e-3f; int c=0; for(int q=0;q<sspp;q++){ float d[3]; sundir(&s,d,.016f); Hit h; c+=!trace(p,d,220,&h,-1,1); } SV[(size_t)i*256+px]=(uint8_t)(255.f*c/sspp+.5f); }
    if(do_ind) for(int b=0;b<L4;b++)for(int a=0;a<L4;a++){ float u=clampf(a/(L4-1.f),.03f,.97f),v=clampf(b/(L4-1.f),.03f,.97f); float l[3]; if(f<2){l[0]=f;l[2]=f==0?u:1-u;l[1]=1-v;} else if(f<4){l[0]=u;l[2]=v;l[1]=f==3?top:0;} else {l[2]=f-4;l[0]=f==4?1-u:u;l[1]=1-v;} float p[3]; for(int k=0;k<3;k++)p[k]=g[k]+l[k]+nn[k]*4e-3f; gather(p,nn,spp,&s,LM+((size_t)i*L4*L4+b*L4+a)*9,-1,4); } }
}
void bake_probes(const int32_t*list,int n,int spp){
  #pragma omp parallel for schedule(dynamic,8)
  for(int i=0;i<n;i++){ int id=list[i]; int g[3]={id%NX,id/(NX*NZ),(id/NX)%NZ}; uint32_t s=seedh(id,13); float p[3]={g[0]+.5f,g[1]+.55f,g[2]+.5f}; for(int f=0;f<6;f++){ float nn[3]={0,0,0}; nn[f/2]=(f&1)?1:-1; gather(p,nn,spp,&s,PB+(size_t)i*54+f*9,id,3); } }
}
void setup(int nx,int ny,int nz,uint16_t*w,uint8_t*df,Model*m,int nm,float*tx,float*te,float*tav,int*tm,int nt,float*gt,int32_t*fi,float*lm,uint8_t*sv,int32_t*pi,float*pb,float*sky,int skh,int skw,float*sun,float*suni){ NX=nx;NY=ny;NZ=nz;W=w;DF=df;MD=m;NM=nm;TX=tx;TE=te;TAV=tav;TM=tm;NT=nt;GT=gt;FI=fi;LM=lm;SV=sv;PI_=pi;PB=pb;SKY=sky;SKH=skh;SKW=skw;for(int k=0;k<3;k++){SUN[k]=sun[k];SUNI[k]=suni[k];} }
int sizeof_model(){return sizeof(Model);}
// plain radiance render for previews and memory frames
void render(int H,int Wd,float f,const float*cam,const float*R,int spp,const float*w,const float*bg,float*img,float*dep,float time,int usesky){
  #pragma omp parallel for schedule(dynamic,2)
  for(int y=0;y<H;y++)for(int x=0;x<Wd;x++){ float c[3]={0,0,0}; float dm=1e9f; for(int s=0;s<spp;s++){ float jx=fmodf(.5f+s*.7548776662f,1.f),jy=fmodf(.5f+s*.5698402910f,1.f); float u=(x+jx-Wd*.5f)/f,v=(H*.5f-y-jy)/f; float d[3]; for(int k=0;k<3;k++)d[k]=R[k]*u+R[3+k]*v+R[6+k]; norm3(d); Hit h; float q[3]; if(trace(cam,d,400,&h,-1,0)){ shade(&h,cam,d,w,q,time,0); if(h.t<dm)dm=h.t; } else if(usesky){ float e=clampf(d[1]*1.6f+.05f,0,1); for(int k=0;k<3;k++) q[k]=bg[k]*(1-e)+bg[3+k]*e; } else for(int k=0;k<3;k++) q[k]=bg[k]; for(int k=0;k<3;k++)c[k]+=q[k]; } int p=y*Wd+x; for(int k=0;k<3;k++)img[3*p+k]=c[k]/spp; dep[p]=dm; }
}
