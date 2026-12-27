#include <cmath>
#include <algorithm>
#include <cstdint>
extern "C" void draw_triangles(const float* vertices,const int* faces,const uint8_t* colors,int nt,int w,int h,uint8_t* image,float* depth){
 for(int t=0;t<nt;++t){
  const float *a=vertices+3*faces[t*3],*b=vertices+3*faces[t*3+1],*c=vertices+3*faces[t*3+2];
  float den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);
  if(std::abs(den)<1e-8)continue;
  int x0=std::max(0,(int)std::floor(std::min({a[0],b[0],c[0]}))),x1=std::min(w-1,(int)std::ceil(std::max({a[0],b[0],c[0]})));
  int y0=std::max(0,(int)std::floor(std::min({a[1],b[1],c[1]}))),y1=std::min(h-1,(int)std::ceil(std::max({a[1],b[1],c[1]})));
  for(int y=y0;y<=y1;++y)for(int x=x0;x<=x1;++x){
   float px=x+.5f,py=y+.5f;
   float u=((b[1]-c[1])*(px-c[0])+(c[0]-b[0])*(py-c[1]))/den;
   float v=((c[1]-a[1])*(px-c[0])+(a[0]-c[0])*(py-c[1]))/den;
   float q=1-u-v;if(u<0||v<0||q<0)continue;
   float z=u*a[2]+v*b[2]+q*c[2];int p=y*w+x;
   if(z>depth[p]){depth[p]=z;for(int k=0;k<3;++k)image[p*3+k]=colors[t*3+k];}
  }
 }
}
