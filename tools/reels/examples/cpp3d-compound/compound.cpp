// Money Psychology: compound interest as glass stacks, one per year. 100 EUR/month at 7 %/yr for 30 years.
// Adapted from C++ 3D Styles recipe #392 "Queue architecture" (petergpt/cpp-3d-styles, MIT): its tiled concourse,
// bevelled glass slats with transmitted floor tint, and two-pass develop(); scene, timing and data are new.
#include "photometry.hpp"
#include <cstdlib>
enum{marble=1,cream,glassA,glassB,trim,back,mark};
static float DUR=24*30;  // frames, set from argv
// balance after y years (monthly deposits, monthly compounding)
float balance(float y){ float r=.07f/12,n=y*12; return 100.f*(powf(1+r,n)-1)/r; }
float paid(float y){ return 1200.f*y; }
V spot(int i){ return {-2.6f+i*.2f, 7.2f-i*.5f, 0}; }   // year 1 at the back left, year 30 at the front right
void scene(Pass& g){
 float f=g.F, T=DUR;
 float yr=30.f*sm(.05f*T,.45f*T,f);          // the year counter sweeps 0 -> 30
 const float gap=.46f, k=3.2f/122000.f;        // metres per euro: the 30th stack is 3.2 tall
 float x0=-gap*14.5f;
 // camera: start low and close on year one, pull back and up to show the whole curve
 float u=sm(.03f*T,.55f*T,f);
 V tgt=mix(spot(2)+Z*.3f, spot(21)+Z*1.5f, u);
 V cam=tgt+V(0, mix(-3.4f,-9.5f,u), mix(1.8f,4.2f,u));
 g.lens(cam,tgt,mix(2.4f,9.2f,u),mix(.03f,.014f,u));
 g.sun({-.55f,-.6f,1.3f},{tgt.x,tgt.y,.5f},18,1400,2.0f);
 g.bloom=.16f;g.vig=.18f;g.aoGain=.82f;
 for(int i=-9;i<=9;i++)for(int j=-10;j<=6;j++) g.box(marble,{i*1.84f,j*1.84f,-.25f},{1.84f,1.84f,.5f});
 for(int i=-14;i<=14;i++) g.box(back,{i*.9f,9.4f,1.1f},{.86f,.12f,2.2f},.02f);    // back wall panels
 for(int i=0;i<30;i++) g.box(mark,spot(i)-Z*.003f,{.42f,.5f,.008f},.004f);      // floor marks under each year
 g.develop([&](Hit h){
  V p=h.p;
  if(h.m==marble){
   float grout=sm(.017f,.004f,min(fabsf(saw(p.x/.46f)),fabsf(saw(p.y/.46f))));
   int v=int(floorf(p.x/.46f+.5f))+int(floorf(p.y/.46f+.5f));
   V c=rgb(v%2?0xcfc3b0:0xe7dcc6);
   float mott=.026f*noise(17*p.x,17*p.y)+.04f*noise(122*p.x,83*p.y);
   return c*((.76f+mott-.35f*grout)*(.40f+.60f*h.sh))*h.ao;
  }
  return finish(h,g.L,rgb(h.m==back?0x1f2a44:0x8a8578),.05f);
 },[](V){return rgb(0x1f2a44);});
 vector<V> deck=g.im;
 const float sz=.07f;
 for(int i=0;i<30;i++){
  float y=sat(yr-i);                           // how far this year has grown
  if(y<=0)continue;
  float tot=balance(i+y)*k, base=paid(i+y)*k, z=0; V at=spot(i);
  int n=int(ceilf(tot/sz));
  for(int j=0;j<n;j++){
   float h=min(sz,tot-z); if(h<.003f)break;
   int m= z+h*.5f<base ? cream : (j%2?glassB:glassA);
   g.box(m,at+Z*(z+h*.5f),{.34f,.42f,h*.95f},min(.012f,h*.38f));
   z+=h;
  }
  g.box(trim,at+Z*(z+.012f),{.36f,.44f,.024f},.008f);   // a gold cap on every stack
 }
 g.develop([&](Hit h){
  V p=h.p;
  if(h.m==glassA||h.m==glassB){
   V cp=g.project(p);
   V through=g.at(deck,g.W,g.H,cp.x+h.n.x*8.f+2,cp.y+5*h.n.y-2);
   float up=sat(h.n.z);
   V tint=h.m==glassA?V(.95f,.62f,.14f):V(1.f,.74f,.25f);
   float lip=sm(.30f,.46f,fabsf(saw(p.z/.07f)));
   V c=through*tint*.38f+tint*(.10f+.09f*h.sh+.14f*up)+windows(h.r,h.p)*(.15f+.53f*q4(h.fres));
   return (c+V(.34f,.24f,.08f)*lip)*(.68f+.32f*h.ao);
  }
  if(h.m==cream) return finish(h,g.L,rgb(0xf2ead6),.04f,.36f);
  if(h.m==trim) return brightMetal(h,g.L,{1.18f,.66f,.21f});
  V cp=g.project(p);int x=clamp(int(cp.x),0,g.W-1),y=clamp(int(cp.y),0,g.H-1);
  return deck[y*g.W+x]*(.59f+.41f*h.sh)*(.86f+.14f*h.ao);
 },[](V){return rgb(0x1f2a44);});
}
int main(int argc,char** argv){
 if(argc!=6)return 1;
 int w=atoi(argv[1]),h=atoi(argv[2]),first=atoi(argv[3]),count=atoi(argv[4]);DUR=atof(argv[5]);
 for(int f=first;f<first+count;f++){Pass p(w,h,f);scene(p);p.print();}
}
