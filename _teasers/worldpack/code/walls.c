// The scene renderer defines the body and the camera samples.
// Bake only the visible wall fragments. The source film owns the motion,
// the weighted memory blocks, the shadows, and the full-frame background.
#include "film4.c"

typedef struct {
    float color[3];
    float cover,front,rim,side,inside,localY,localX,eyeGlow;
} Coat;

int coat_size(void) { return sizeof(Coat); }
static int texture_index(int id, const float *uv) {
    const BBox *s=BB+id/6;
    int f=id%6,nu=s->nu[f],nv=s->nv[f],u=(int)(uv[0]*nu),v=(int)(uv[1]*nv);
    if(u<0)u=0; if(u>=nu)u=nu-1; if(v<0)v=0; if(v>=nv)v=nv-1;
    return (s->tex[f]*1024+v*32+u)*3;
}

void surfaces(int H,int Wd,float f,const float *cam,const float *R,
              const float *colors,int x0,int y0,int w,int h,Coat *c,int glowingEyes) {
    const int spp=8;
    #pragma omp parallel for schedule(dynamic,4)
    for(int y=0;y<h;y++)for(int x=0;x<w;x++){
        Coat *g=c+y*w+x; *g=(Coat){0};
        int count=0;
        for(int sp=0;sp<spp;sp++){
            float d[3],uv[2],t; int id;
            ray(x+x0,y+y0,sp,H,Wd,f,R,d);
            if(!btrace(cam,d,500,&t,&id,uv)) continue;
            int off=texture_index(id,uv);
            for(int k=0;k<3;k++)
                g->color[k]+=colors[off+k];
            float v[3];
            for(int k=0;k<3;k++) v[k]=cam[k]+d[k]*t-BB[0].c[k];
            float Y=dot3(v,BB[0].u)/BB[0].h[1],X=dot3(v,BB[0].r)/BB[0].h[0];
            g->localY+=Y; g->localX+=X;
            int face=id%6, box=id/6;
            if(id==5){
                g->front++;
                if(glowingEyes){
                    // Distance to the two eye strips on Enderman's 32 x 32 face.
                    float u=uv[0]*32, v=uv[1]*32;
                    float dx=fmaxf(fabsf(fabsf(u-16)-8.5f)-4.5f,0);
                    float dy=fmaxf(fabsf(v-17)-2,0);
                    float d2=dx*dx+dy*dy;
                    g->eyeGlow+=.72f*expf(-.29f*d2)+.28f*expf(-.044f*d2);
                }
            } else if(face==3 && box!=3) g->rim++;
            else if(face==1 && box!=2) g->side++;
            else g->inside++;
            count++;
        }
        if(count){
            const float a=1.f/count;
            for(int k=0;k<3;k++)g->color[k]*=a;
            g->cover=count/(float)spp; g->front*=a;g->rim*=a;g->side*=a;
            g->inside*=a;g->localY*=a; g->localX*=a;
            g->eyeGlow*=a;
        }
    }
}
static inline uint8_t byte(float f){return (uint8_t)clampf(f+.5f,0.f,255.f);}
static inline void wall_rgb(const Coat *p,float night,float warm,float filled,
                          float glint,float *rgb){
    float y=p->localY;
    float scale=(1.f-.095f*night)*(1+.071f*y-.028f*p->localX);
    scale*=p->front+p->side*(.765f-.04f*night)+p->rim*1.11f+p->inside*(.86f+.075f*y);
    float lip=clampf((y-.54f)*2.2f,0.f,1.f);
    float inner=p->inside*(.44f+.30f*y);
    float spark=glint*(p->rim*.85f+p->front*lip*.48f+p->side*lip*.32f+p->inside*.52f);
    float light[3]={1+.16f*warm+.038f*filled,1-.016f*warm,1-.13f*warm+.048f*night};
    float bounce[3]={.80f,.70f,1.f};
    for(int k=0;k<3;k++){
        float col=p->color[k]*scale*light[k];
        col+=inner*(.04f+.068f*filled)*bounce[k]+.055f*spark*bounce[k];
        if(p->eyeGlow>.0001f){
            const float tint[3]={.74f,.11f,1.f};
            float intensity=p->eyeGlow*(.72f+.28f*night);
            col+=tint[k]*intensity*(.25f+.11f*glint);
        }
        rgb[k]=clampf(col,0.f,1.f)*255;
    }
}
// Input and output are Rec.709 limited range, planar 8-bit 4:2:0.
// Copy every unaffected source byte. Only wall samples outside the memory matte
// can contribute colour. Chroma coverage is integrated over its 2x2 footprint.
void composite(int H,int W,int x0,int y0,int w,int h,const Coat *c,const uint8_t *src,
               const uint8_t *matte,uint8_t *out,float night,float warm,float filled,float glint,
               long long *stats){
    const int pixels=W*H, len=pixels*3/2;
    memcpy(out,src,len);
    long long eligible=0, protected=0, outside=0;
    #pragma omp parallel for reduction(+:eligible,protected,outside) schedule(static)
    for(int y=0;y<h;y+=2)for(int x=0;x<w;x+=2){
        int chroma=((y+y0)/2)*(W/2)+(x+x0)/2;
        float du=0,dv=0;
        int used=0;
        for(int yy=0;yy<2;yy++)for(int xx=0;xx<2;xx++){
            const Coat*p=c+(y+yy)*w+x+xx;
            if(p->cover<=0)continue;
            int t=(y0+y+yy)*W+x0+x+xx;
            // Mask video was encoded limited-range. Remove near-black/white ringing.
            int m=matte[t];
            if(m>=229){protected++;continue;}
            float a=p->cover*clampf((229.f-m)/207.f,0.f,1.f);
            if(a<=0)continue;
            used=1;eligible++;
            {
                float rgb[3];wall_rgb(p,night,warm,filled,glint,rgb);
                float l=.2126f*rgb[0]+.7152f*rgb[1]+.0722f*rgb[2];
                float yv=16.f+l*(219.f/255.f);
                float u=128.f+(rgb[2]-l)*(.5f*224.f/(255.f*(1-.0722f)));
                float v=128.f+(rgb[0]-l)*(.5f*224.f/(255.f*(1-.2126f)));
                out[t]=byte(src[t]+a*(yv-src[t]));
                du+=a*(u-src[pixels+chroma])*.25f;
                dv+=a*(v-src[pixels+pixels/4+chroma])*.25f;
            }
        }
        if(used){
            out[pixels+chroma]=byte(src[pixels+chroma]+du);
            out[pixels+pixels/4+chroma]=byte(src[pixels+pixels/4+chroma]+dv);
        }
    }
    // Independent check of composite before delivery compression.
    #pragma omp parallel for reduction(+:outside)
    for(int y=0;y<H;y++)for(int x=0;x<W;x++){
        int t=y*W+x;
        if(src[t]==out[t]) continue;
        if(x<x0||x>=x0+w||y<y0||y>=y0+h||matte[t]>=229||c[(y-y0)*w+x-x0].cover<=0) outside++;
    }
    stats[0]=eligible;stats[1]=protected;stats[2]=outside;
}
