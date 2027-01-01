// Selector device laws. Units are normalized to 2 max(F); g in microSiemens.
struct Config {
 string name;
 float gain=0, cycle=0, read=0, write=0, ceiling=1, asym=0, rc=0, theta=0;
 int levels=0;
 float age=0;
 bool pulse=false, verify=false, knowm=false, sensed=false, core=false;
 explicit Config(string id):name(id) {}
};
Config joint(string id="M"){
 Config x(id);
 x.verify=x.sensed=x.core=true; x.age=10; x.theta=x.rc=.05;
 return x;
}
vector<Config> scan(){
 vector<Config> out{Config("I")};
 auto add=[&](string name,float Config::*field,initializer_list<float> levels){
  int i=0;
  for(float v:levels){Config x(name+to_string(++i));x.*field=v;out.push_back(x);}
 };
 add("gain",&Config::gain,{.01,.05,.15});
 add("cycle",&Config::cycle,{.10,.45,.90});
 add("read",&Config::read,{.001,.005,.02});
 add("write",&Config::write,{.001,.005,.02});
 for(int n:{256,64,22,8}){Config x("q"+to_string(n));x.levels=n;out.push_back(x);}
 add("cap",&Config::ceiling,{.75,.5,.25});
 add("asym",&Config::asym,{.25,.5,1});
 add("age",&Config::age,{1,10,86400});
 add("tau",&Config::rc,{.05,.15,.30});
 add("th",&Config::theta,{.05,.15,.30});
 Config x("verify");x.verify=true;out.push_back(x);
 x=Config("Cr");x.knowm=true;out.push_back(x);
 x=Config("pulse");x.pulse=true;x.cycle=.90;x.asym=1;out.push_back(x);
 for(int i=1;i<=3;i++){
  x=Config("mix"+to_string(i));x.gain=x.theta=x.rc=i==1?.01:i==2?.05:.15;
  x.read=x.write=i==1?.001:i==2?.005:.02;
  x.cycle=i==1?.1:i==2?.45:.9;x.asym=i==1?.25:i==2?.5:1;
  x.levels=i==1?256:i==2?64:22;x.ceiling=i==1?1:i==2?.75:.5;
  x.age=i==1?1:i==2?10:86400;out.push_back(x);
 }
 x=joint("keys");x.core=false;out.push_back(x);
 x=Config("core");x.core=true;out.push_back(x);
 out.push_back(joint());return out;
}
struct Rand{
 mt19937 engine;
 normal_distribution<float> dist{0,1};
 Rand(unsigned s):engine(s){}
 float operator()(){return dist(engine);}
};
struct Device {
 Config c;
 int d;
 float span;
 State decay;
 Rand cw,wr,rd;
 // Fast read model, tabulated at 0.01 uS intervals.
 array<float,8201> sigma{};
 Device(Config c,int seed,int d,float span):c(c),d(d),span(span),
     cw(seed+750000),wr(seed+760000),rd(seed+770000){
  Rand tau(seed+780000);
  for(auto &a:decay)a=c.rc?pow(.5,1./max(.1f,1+c.rc*tau())):.5;
  if(c.sensed)for(int k=0;k<=8200;k++)
    sigma[k]=.0277316483*log10(8+.01*k)*sqrt(log((10+1e-6)/2e-6))/82;
 }
 State advance(State z,int a,const U&f) const{
  for(int k=0;k<d;k++)z[k]=decay[k]*z[k]+f[a*DIM+k];
  return z;
 }
 State encodeCue(Hist h,int L,const U&f) const{
  State z{};for(int k=6-L;k<6;k++)z=advance(z,h[k],f);return z;
 }
 float sense(float x){
  if(!c.read&&!c.sensed)return x;
  float sd=c.read?c.read:sigma[clamp(int(x*8200/span+.5f),0,8200)];
  return clamp(x+span*sd*rd(),0.f,span);
 }
 float age(float x,Rand&r)const{
  if(!c.age)return x;
  double t=log(c.age);
  return span*clamp(x/span+(-.08900206*t+(.04201137*t+.41183342)*r())/82.,0.,1.);
 }
 float update(float old,float target,float factor,bool first,long long &count){
  float dest=first?target:old+.25f*(target-old);
  if(c.name=="I") {count+=dest!=old;return dest;}
  float w=old/span,delta=(dest-old)/span;
  if(c.pulse){
   // round the requested increment to nearest pulses; never accumulate hidden fractions
   int n=lround(abs(delta)*22);count+=n;
   float sign=delta>=0?1:-1;
   for(int i=0;i<n;i++){
    float f=sign>0?(1-w)/.61f:w/.39f;
    w=clamp(w+sign*(f+c.cycle*cw())/22,0.f,1.f);
   }
   return span*w;
  }
  float step=delta*factor;
  if(c.asym)step*=1+c.asym*((step>=0?(1-w)/.61f:w/.39f)-1);
  if(c.cycle)step*=1+c.cycle*cw();
  float v=w+step;
  if(c.write)v+=c.write*wr();
  if(c.verify||c.knowm){
   float g=8+82*clamp(v,0.f,1.f);
   g=c.verify?g+(.01129027418f*g+.0112185391f)*wr():g/max(.1f,1+.045f*wr());
   v=(g-8)/82;
  }
  if(c.levels)v=round(v*(c.levels-1))/(c.levels-1);
  float value=span*clamp(v,0.f,c.ceiling);
  count+=value!=old;
  return value;
 }
};
