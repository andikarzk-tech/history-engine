// Small software renderer: textured meshes, soft-stepped cartoon light with cast shadows, and inked outlines. No dependencies.
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
typedef struct { float r,g,b, tr,tg,tb, tex_amt, tex_scale, lit, line, crease, gloss; int tex, tex2; } Mat;   // colour, colour when seen from behind, texture strength/scale, light amount, line width factor, crease limit
typedef struct { int w,h,n; int off[12]; int lw[12], lh[12], levels; unsigned char *px; } Tex;                           // rgba float mip chain
static Tex TX[256];
int set_tex(int k,int w,int h,const float*src){ Tex*t=&TX[k]; free(t->px); int tot=0,a=w,b=h,l=0; while(l<11){t->off[l]=tot;t->lw[l]=a;t->lh[l]=b;tot+=a*b*4;l++; if(a==1&&b==1)break; a=a>1?a/2:1;b=b>1?b/2:1;}
  t->levels=l;t->w=w;t->h=h;t->px=malloc(tot);for(size_t i=0;i<(size_t)w*h*4;i++){float q=src[i]*255.f+.5f;t->px[i]=q<0?0:q>255?255:(unsigned char)q;}
  for(int i=1;i<l;i++)for(int y=0;y<t->lh[i];y++)for(int x=0;x<t->lw[i];x++)for(int c=0;c<4;c++){int W=t->lw[i-1],H=t->lh[i-1];const unsigned char*s=t->px+t->off[i-1];int x0=2*x<W?2*x:W-1,x1=2*x+1<W?2*x+1:W-1,y0=2*y<H?2*y:H-1,y1=2*y+1<H?2*y+1:H-1;
    t->px[t->off[i]+(y*t->lw[i]+x)*4+c]=(s[(y0*W+x0)*4+c]+s[(y0*W+x1)*4+c]+s[(y1*W+x0)*4+c]+s[(y1*W+x1)*4+c]+2)>>2;} return l; }
static void samp1(const Tex*t,float u,float v,int l,float*o){ int W=t->lw[l],H=t->lh[l]; const unsigned char*s=t->px+t->off[l]; u-=floorf(u);v-=floorf(v); float x=u*W-.5f,y=v*H-.5f; int x0=(int)floorf(x),y0=(int)floorf(y); float fx=x-x0,fy=y-y0; int x1=(x0+1)%W,y1=(y0+1)%H; x0=(x0+W)%W;y0=(y0+H)%H;
  for(int c=0;c<4;c++)o[c]=((s[(y0*W+x0)*4+c]*(1-fx)+s[(y0*W+x1)*4+c]*fx)*(1-fy)+(s[(y1*W+x0)*4+c]*(1-fx)+s[(y1*W+x1)*4+c]*fx)*fy)*(1/255.f); }
static void samp(const Tex*t,float u,float v,float lod,float*o){ if(lod<0)lod=0; if(lod>t->levels-1)lod=t->levels-1; int l=(int)lod; float f=lod-l; samp1(t,u,v,l,o); if(f>.02f&&l+1<t->levels){float q[4];samp1(t,u,v,l+1,q);for(int c=0;c<4;c++)o[c]=o[c]*(1-f)+q[c]*f;} }
static inline float ss(float a,float b,float x){x=(x-a)/(b-a);if(x<0)x=0;if(x>1)x=1;return x*x*(3-2*x);}
// P: camera space x right, y up, z forward. N: camera-space normals. UV in model units. tri: 3 idx. tm: material, ti: ink id. decals come after nmain triangles.
static float*DEP=0; void set_depth(float*d){DEP=d;}
int render(int W,int H,float f,float cx,float cy,int nt,int nmain,const float*P,const float*N,const float*UV,const int*tri,const int*tm,const int*ti,const Mat*M,const float*L,
           int SN,const float*SM,float sbias,const float*shade_rgb,float linew,float fogz,const float*fog,int SS,float*small_){
  int bx0=W,by0=H,bx1=0,by1=0; float*out=calloc((size_t)W*H*4,4);
  size_t n=(size_t)W*H; float*Z=malloc(n*4),*U=malloc(n*8),*NN=malloc(n*12),*LD=malloc(n*4);int*ID=calloc(n,4),*MT=malloc(n*4),*LM=malloc(n*4);float*S=0; for(size_t i=0;i<n;i++)Z[i]=FLT_MAX;
  if(SN){ S=malloc((size_t)SN*SN*4); for(int i=0;i<SN*SN;i++)S[i]=FLT_MAX;       // depth seen from the light; SM = 3x4 camera space -> shadow pixels
    for(int t=0;t<nmain;t++){ if(M[tm[t]].gloss<0)continue; float q[3][3]; for(int k=0;k<3;k++){const float*p=P+3*tri[3*t+k]; for(int r=0;r<3;r++)q[k][r]=SM[4*r]*p[0]+SM[4*r+1]*p[1]+SM[4*r+2]*p[2]+SM[4*r+3];}
      float ar=(q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[1][1]-q[0][1])*(q[2][0]-q[0][0]); if(fabsf(ar)<1e-6f)continue; int x0=floorf(fminf(q[0][0],fminf(q[1][0],q[2][0]))),x1=ceilf(fmaxf(q[0][0],fmaxf(q[1][0],q[2][0]))),y0=floorf(fminf(q[0][1],fminf(q[1][1],q[2][1]))),y1=ceilf(fmaxf(q[0][1],fmaxf(q[1][1],q[2][1])));
      if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=SN)x1=SN-1;if(y1>=SN)y1=SN-1;
      for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float a=((q[1][0]-x)*(q[2][1]-y)-(q[1][1]-y)*(q[2][0]-x))/ar,b=((q[2][0]-x)*(q[0][1]-y)-(q[2][1]-y)*(q[0][0]-x))/ar,c=1-a-b; if(a<-4e-4f||b<-4e-4f||c<-4e-4f)continue; float z=a*q[0][2]+b*q[1][2]+c*q[2][2]; if(z<S[y*SN+x])S[y*SN+x]=z;}}}
  unsigned char*DK=calloc(n,1);
  for(int t=0;t<nt;t++){ int dec=t>=nmain; const int*v=tri+3*t; float X[3],Y[3],iz[3]; int bad=0; for(int k=0;k<3;k++){const float*p=P+3*v[k]; if(p[2]<4){bad=1;break;} iz[k]=1/p[2]; X[k]=cx+f*p[0]*iz[k]; Y[k]=cy-f*p[1]*iz[k];} if(bad)continue;
    if(dec&&M[tm[t]].line==0){ const float*p=P+3*v[0],*q=N+3*v[0]; if(p[0]*q[0]+p[1]*q[1]+p[2]*q[2]>0)continue; }   // drawn lines show only from their own side
    float ar=(X[1]-X[0])*(Y[2]-Y[0])-(Y[1]-Y[0])*(X[2]-X[0]); if(fabsf(ar)<1e-7f)continue; int x0=(int)floorf(fminf(X[0],fminf(X[1],X[2]))),x1=(int)ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))),y0=(int)floorf(fminf(Y[0],fminf(Y[1],Y[2]))),y1=(int)ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2])));
    if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1; if(x0>x1||y0>y1)continue;
    if(x0<bx0)bx0=x0;if(y0<by0)by0=y0;if(x1>bx1)bx1=x1;if(y1>by1)by1=y1;
    const float*u0=UV+2*v[0],*u1=UV+2*v[1],*u2=UV+2*v[2]; float ua=fabsf((u1[0]-u0[0])*(u2[1]-u0[1])-(u1[1]-u0[1])*(u2[0]-u0[0])); const Mat*m=M+tm[t]; float lod=0; if(m->tex>=0){const Tex*q=&TX[m->tex]; const float*a_=P+3*v[0],*b_=P+3*v[1],*c_=P+3*v[2]; float e1[3]={b_[0]-a_[0],b_[1]-a_[1],b_[2]-a_[2]},e2[3]={c_[0]-a_[0],c_[1]-a_[1],c_[2]-a_[2]}; float X_=e1[1]*e2[2]-e1[2]*e2[1],Y_=e1[2]*e2[0]-e1[0]*e2[2],Z_=e1[0]*e2[1]-e1[1]*e2[0]; lod=m->tex_scale*sqrtf(ua*q->w*q->h/(sqrtf(X_*X_+Y_*Y_+Z_*Z_)+1e-9f));}   /* texels per unit */
    for(int y=y0;y<=y1;y++){ for(int x=x0;x<=x1;x++){ float a=((X[1]-x)*(Y[2]-y)-(Y[1]-y)*(X[2]-x))/ar,b=((X[2]-x)*(Y[0]-y)-(Y[2]-y)*(X[0]-x))/ar,c=1-a-b; if(a<-4e-4f||b<-4e-4f||c<-4e-4f)continue;
      float w=a*iz[0]+b*iz[1]+c*iz[2],z=1/w; size_t i=(size_t)y*W+x; if(dec){ if(z>Z[i]+.35f)continue; } else if(z>=Z[i])continue;
      float A=a*iz[0]*z,B=b*iz[1]*z,C=c*iz[2]*z; if(!dec){Z[i]=z;ID[i]=ti[t];LM[i]=tm[t];DK[i]=0;} else DK[i]=1; MT[i]=tm[t]; LD[i]=lod; U[2*i]=A*u0[0]+B*u1[0]+C*u2[0]; U[2*i+1]=A*u0[1]+B*u1[1]+C*u2[1];
      if(!dec||M[tm[t]].lit>0)for(int k=0;k<3;k++)NN[3*i+k]=A*N[3*v[0]+k]+B*N[3*v[1]+k]+C*N[3*v[2]+k]; }}}
  bx0=bx0>14?bx0-14:0;by0=by0>14?by0-14:0;bx1=bx1<W-15?bx1+14:W-1;by1=by1<H-15?by1+14:H-1;
  for(int y=by0;y<=by1;y++)for(int x=bx0;x<=bx1;x++){ size_t i=(size_t)y*W+x; float*o=out+4*i; if(!ID[i]){continue;} const Mat*m=M+MT[i]; float z=Z[i],px=(x-cx)*z/f,py=-(y-cy)*z/f; float nx=NN[3*i],ny=NN[3*i+1],nz=NN[3*i+2],l=sqrtf(nx*nx+ny*ny+nz*nz)+1e-9f; nx/=l;ny/=l;nz/=l;
    int back=(nx*px+ny*py+nz*z)>0; float c[3]={m->r,m->g,m->b}; if(back){nx=-nx;ny=-ny;nz=-nz; c[0]=m->tr;c[1]=m->tg;c[2]=m->tb;}
    for(int pass=0;pass<2;pass++){int tk=pass?m->tex2:m->tex; if(tk<0)continue; float s[4]; float cs=fabsf(nx*px+ny*py+nz*z)/sqrtf(px*px+py*py+z*z); samp(&TX[tk],U[2*i]*m->tex_scale,U[2*i+1]*m->tex_scale,log2f(LD[i]*z/f+1e-9f)+.45f*log2f(1/fmaxf(cs,.04f)),s); float al=s[3]*(pass?1:m->tex_amt); for(int k=0;k<3;k++)c[k]=c[k]*(1-al)+s[k]*al*1.0f;}
    float sh=1; if(S&&m->lit>0){ float q[3]; float ox=px+nx*2.5f,oy=py+ny*2.5f,oz=z+nz*2.5f; for(int r=0;r<3;r++)q[r]=SM[4*r]*ox+SM[4*r+1]*oy+SM[4*r+2]*oz+SM[4*r+3]; int sx=(int)(q[0]+.5f),sy=(int)(q[1]+.5f); float s=0,k=0; for(int dy=-2;dy<=2;dy++)for(int dx=-2;dx<=2;dx++){int X_=sx+dx,Y_=sy+dy;k++; if(X_<0||Y_<0||X_>=SN||Y_>=SN){s++;continue;} s+=q[2]-sbias<=S[Y_*SN+X_];} sh=s/k; }
    if(m->lit>0){ float d=nx*L[0]+ny*L[1]+nz*L[2]; float t=.62f*ss(-.18f,.22f,d)+.38f*ss(.2f,.85f,d); t=fminf(t,.10f+.90f*sh); float rim=ss(.80f,.97f,d)*sh*fmaxf(0,m->gloss); float amb=.5f+.5f*ny; 
      for(int k=0;k<3;k++){ float lo=shade_rgb[k]*(.92f+.10f*amb); float g=lo+(shade_rgb[3+k]-lo)*t; g=1+(g-1)*m->lit; c[k]=c[k]*g+rim*shade_rgb[6+k]; } }
    if(fogz>0){float g=1-expf(-z/fogz);for(int k=0;k<3;k++)c[k]=c[k]*(1-g)+fog[k]*g;}
    for(int k=0;k<3;k++)o[k]=c[k]; o[3]=1; }
  // ink
  float*I=calloc(n,4);
  #define STAMP(px,py,R) {int r_=(int)ceilf(R);for(int dy=-r_;dy<=r_;dy++)for(int dx=-r_;dx<=r_;dx++){int X_=(px)+dx,Y_=(py)+dy;if(X_<0||Y_<0||X_>=W||Y_>=H)continue;float d_=(R)+.5f-sqrtf(dx*dx+dy*dy);if(d_<=0)continue;if(d_>1)d_=1;float*q_=I+(size_t)Y_*W+X_;if(d_>*q_)*q_=d_;}}
  for(int y=by0>1?by0:1;y<=by1&&y<H-1;y++)for(int x=bx0>1?bx0:1;x<=bx1&&x<W-1;x++){ size_t i=(size_t)y*W+x; if(!ID[i])continue; float best=0; for(int k=0;k<4;k++){ size_t j=k==0?i+1:k==1?i-1:k==2?i+W:i-W, jj=k==0?i-1:k==1?i+1:k==2?i-W:i+W; 
      if(Z[j]<Z[i])continue;                      // the nearer surface carries the line
      const Mat*m=M+LM[i]; float lw=0; if(ID[j]!=ID[i]){ if(!ID[j])lw=1.12f; else {float dz=Z[j]-Z[i]; lw=(ID[i]>>8)==(ID[j]>>8)&&dz<6?.62f:(dz>10?1.05f:.85f); if(M[LM[i]].line<=0||(M[LM[j]].line<=0&&dz<4))lw=0;} }
      else { float dz=Z[j]-Z[i]; float prev=ID[jj]==ID[i]?Z[i]-Z[jj]:0; if(dz-fabsf(prev)*2.0f>.012f*Z[i])lw=.9f; else if(m->crease>0){const float*a=NN+3*i,*b=NN+3*j; float la=sqrtf(a[0]*a[0]+a[1]*a[1]+a[2]*a[2]),lb=sqrtf(b[0]*b[0]+b[1]*b[1]+b[2]*b[2]); if((a[0]*b[0]+a[1]*b[1]+a[2]*b[2])/(la*lb+1e-9f)<m->crease)lw=.6f;} }
      lw*=m->line; if(lw>best)best=lw; }
    if(best>0){ float u=U[2*i]*.045f,v=U[2*i+1]*.045f; float wob=.86f+.14f*(sinf(u*1.7f+v*2.3f)+sinf(v*1.1f-u*.7f)*.6f); float R=linew*best*f/Z[i]*wob; float cap=linew*best*3.0f; (void)cap; if(R<.55f)R=.55f; if(R>11)R=11; STAMP(x,y,R); } }
  for(int y=by0;y<=by1;y++)for(int x=bx0;x<=bx1;x++){size_t i=(size_t)y*W+x; if(I[i]<=0)continue; float a=I[i]*.96f;float*o=out+4*i; float ink[3]={.125f,.08f,.07f}; if(fogz>0&&ID[i]){float g=1-expf(-Z[i]/fogz);for(int k=0;k<3;k++)ink[k]=ink[k]*(1-g)+fog[k]*g*.55f;} for(int k=0;k<3;k++)o[k]=o[k]*(1-a)+ink[k]*a; if(o[3]<a)o[3]=a;}
  if(DEP)for(int y=0;y<H/SS;y++)for(int x=0;x<W/SS;x++){size_t i=(size_t)y*SS*W+x*SS; DEP[y*(W/SS)+x]=ID[i]?Z[i]:1e9f;}
  { int w=W/SS,h=H/SS; float k=1.f/(SS*SS); for(int y=by0/SS;y<=by1/SS&&y<h;y++)for(int x=bx0/SS;x<=bx1/SS&&x<w;x++){ float a[4]={0,0,0,0}; for(int q=0;q<SS;q++)for(int r=0;r<SS;r++){const float*o=out+4*((size_t)(y*SS+q)*W+x*SS+r); for(int c=0;c<4;c++)a[c]+=o[c];} for(int c=0;c<4;c++)small_[4*((size_t)y*w+x)+c]=a[c]*k; } } free(out);
  free(Z);free(U);free(NN);free(LD);free(ID);free(MT);free(LM);free(S);free(DK);free(I); return 0; }
