#include <cmath>
#include <cstdio>
#include <vector>
#include <algorithm>
#include <random>
using namespace std;
constexpr double pi=M_PI;
double sat(double u){return clamp(u,0.,1.);}
double sm(double a,double b,double x){double t=sat((x-a)/(b-a));return t*t*(3-2*t);}
double sq(double x){return x*x;}
struct RGB{
 double r,g,b;
 RGB operator*(double s) const {return {r*s,g*s,b*s};}
 RGB operator+(RGB q) const {return {r+q.r,g+q.g,b+q.b};}
};
RGB rgb(unsigned int code){return {(double)(code>>16),(double)((code>>8)&255),(double)(code&255)};}
RGB mix(RGB a,RGB b,double t){t=sat(t);return a*(1-t)+b*t;}
mt19937 gen(7341);
double rnd(){return double(gen())/gen.max();}
struct canvas{
 int w,h;vector<RGB> p;
 canvas(int w,int h):w(w),h(h),p(w*h){}
 RGB& at(int x,int y){return p[((y+h)%h)*w+(x+w)%w];}
 void write(const char* name){
  FILE*f=fopen(name,"wb");fprintf(f,"P6\n%d %d\n255\n",w,h);
  for(auto c:p)for(auto x:{c.r,c.g,c.b})fputc(round(clamp(x,0.,255.)),f);
  fclose(f);
 }
 void hair(double x,double y,double dx,double dy,double bend,RGB c,double alpha,double width,bool tile=true){
  int n=2+int(hypot(dx,dy)*1.3);
  for(int k=0;k<=n;k++){double t=1.*k/n,b=t*(1-t)*bend;
   double X=x+dx*t-dy*b,Y=y+dy*t+dx*b;
   int x0=floor(X),y0=floor(Y);
   double a=alpha*(1-t*t)*min(.55+t*6,1.);
   for(int i=x0-1;i<=x0+2;i++)for(int j=y0-1;j<=y0+2;j++){
    if(!tile&&(j<0||j>=h))continue;
    double m=sat(1-hypot(i-X,j-Y)/(width*(1-.5*t)+.43));
    if(m>0)at(i,j)=mix(at(i,j),c,m*a);
   }
  }
 }
};
double gauss(double u,double v){return exp(-u*u-v*v);}
RGB face(double u,double v){
 double a=2*pi*(u-.5),phi=(.5-v)*pi,s=sin(phi),x=abs(sin(a))*cos(phi)*(.45-.032*s),z=s*.37,f=sm(-.23,.42,cos(a)),angle=abs(a);
 double q=(sin(7*a+4*phi)+.5*sin(14*a-5*phi)+.24*cos(27*a-phi*7));
 RGB c=mix(rgb(0x9b331e),rgb(0xd9531d),sm(-.66,.25,s));
 c=mix(c,rgb(0xf88834),.6*f+.20*cos(a*3+phi)+.04*q);
 c=mix(c,rgb(0x84311d),sm(.45,1.9,angle)*.46+sm(.4,.99,s)*.20);
 double cheek=-.076-.024*gauss((x-.19)/.08,0)+.044*gauss((x-.37)/.085,0)+.003*q;
 double cream=sm(cheek+.015,cheek-.012,z)*sm(2.42,1.05,angle);
 double mask=1-sqrt(sq(x/.182)+sq((z+.126)/.110));
 cream=max(cream,sm(-.09,.1,mask)*f);
 RGB pale=mix(rgb(0xe4ac72),rgb(0xffefd2),sm(-.35,-.145,z)*.45+.53*f);
 c=mix(c,pale,cream);
 c=mix(c,rgb(0x94251c),.38*gauss((x-.196)/.145,(z-.025)/.131)*f);
 c=mix(c,rgb(0x562228),.35*gauss((x-.205)/.121,(z-.025)/.104)*f);
 double brow=.161+.015*cos((x-.21)*30)-.14*(x-.20);
 c=mix(c,rgb(0xffdea1),.98*sm(1.25,.78,hypot((x-.2)/.067,(z-brow)/.025))*f);
 c=mix(c,rgb(0xff9062),.63*gauss((x-.30)/.056,(z+.094)/.031)*f);
 // Thin, flame-shaped central blaze, two smaller inlaid leaf marks.
 double w=.01+.036*exp(-sq((z-.125)/.065))+.024*sm(.064,-.027,z);
 c=mix(c,rgb(0xffe6ad),.94*sm(w+.006,w-.006,x)*sm(.235,.191,z)*sm(-.123,.042,z)*f);
 for(int i=0;i<2;i++){
  double zz=z-.163-i*.048,xx=x-.070-i*.029;
  c=mix(c,rgb(0xffdb81),sm(1.17,.77,hypot((xx-zz*.55)/.012,(zz+xx*.36)/.032))*f);
 }
 for(int i=0;i<3;i++){
  double dx=x-.305-.028*i,dz=z+.061-.019*(i==1?1.5:i*.65);
  c=mix(c,rgb(0xffefb8),sm(.011,.005,hypot(dx,dz))*f);
 }
 return c*(1+.015*q);
}
int main(){
 canvas h(1536,768);
 for(int y=0;y<h.h;y++)for(int x=0;x<h.w;x++)h.at(x,y)=face((x+.5)/h.w,(y+.5)/h.h);
 for(int i=0;i<358000;i++){
  double x=rnd()*h.w,y=rnd()*h.h,u=x/h.w,v=y/h.h,a=(u-.5)*2*pi;
  double dx=sin(a)*1.8,dy=(v-.55)*4-.18-cos(a*3)*.10;
  dy-=.92*exp(-sq((v-.59)/.125))*sm(.37,.97,abs(a));
  double A=atan2(dy,dx)+.13*sin(24*a+v*60)+.035*sin(65*a-v*25)+.35*(rnd()-.5);
  double len=3+12*rnd();RGB col=face(u,v)*(.80+.43*rnd());
  h.hair(x,y,len*cos(A),len*sin(A),.55*(rnd()-.5),col,.38,.45+.6*rnd(),false);
 }
 h.write("forest_face.ppm");
 canvas fur(512,512);
 for(auto &c:fur.p)c=rgb(0xf3f3f3);
 for(int i=0;i<96000;i++){
  double x=rnd()*512,y=rnd()*512,t=rnd(),A=.17*sin(x/512*8*pi+sin(y/512*4*pi))+.08*sin(x/512*18*pi-y/512*8*pi)+.31*(rnd()-.5),l=7+rnd()*23;
  fur.hair(x,y,l*sin(A),l*cos(A),rnd()*.45-.225,rgb(0xffffff)*(.69+.40*t),.59,.47+.69*rnd());
 }
 fur.write("fur.ppm");
 canvas eye(512,512);
 for(int j=0;j<eye.h;j++)for(int i=0;i<eye.w;i++){
  double x=(i+.5)/256-1,y=1-(j+.5)/256,r=hypot(x,y),a=atan2(y,x);
  double star=sin(57*a+.7*sin(13*a)+6*r)+cos(97*a+9*r)+sin(144*a-13*r)*.75+.42*sin(226*a+18*r);
  double halo=sm(.38,.93,r)*sm(1.,.87,r);
  RGB c=mix(rgb(0x064456),rgb(0x39e8c1),sm(.56,-.74,y));
  c=mix(c,rgb(0xd3fa8a),sm(-.42,-.8,y)*.65+sm(1,.54,r)*.25);
  c=c*(.83+.28*halo+.085*star+.055*sin(28*r-4*a));
  c=mix(c,rgb(0x042330),sm(.80,.99,r)); c=mix(c,rgb(0x091220),sm(.65,.97,y));
  double pupil=hypot(x/.617,(y-.119)/.762);
  c=mix(c,rgb(0x07121b),sm(1.025,.965,pupil));
  c=mix(c,rgb(0x456183),sm(.14,.68,y)*sm(1.1,.5,r)*.63);
  eye.at(i,j)=c;
 }
 eye.write("iris.ppm");
}
