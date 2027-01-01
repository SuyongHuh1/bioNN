// One upstream Run. No bank, selection, remembered command or phase tag in step/teach.
#include "../online/prior.inc"
using Four=array<int,4>;
constexpr int delays[]={0,1,2,4,8,16,32};
enum Op{SET_A,SET_B,MERGE,MOVE_U,MOVE_V,FORK,CHANGE};
struct Task{
 int seed,L;Four sym{0,1,2,3},out{0,1,2,3};
 array<int,7> g{0,1,2,3,4,5,6};
 Four rule[5];vector<int> moves[2],truth[2];
 int target;
 Task(int s,int length):seed(s),L(length){
   mt19937 r(s+40932);auto perm=[&](auto& x){shuffle(x.begin(),x.end(),r);};
   perm(sym);perm(out);perm(g);
   for(int j=0;j<3;j++)rule[j].fill(sym[j+1]);
   for(int j:{3,4}){rule[j]={0,1,2,3};perm(rule[j]);}
   moves[0]={0,1,2};moves[1]={1,0,2};
   for(int k=0;k<L;k++){int op=3+r()%2;for(auto& v:moves)v.push_back(op);}
   for(int i:{0,1}){
     truth[i].push_back(sym[0]);
     for(int op:moves[i])truth[i].push_back(rule[op][truth[i].back()]);
   }
   target=truth[0].back();
   assert(target==truth[1].back()&&truth[0][1]==truth[1][2]&&truth[1][1]==truth[0][2]);
 }
};
// During study there are observed events; during a test only x_0 and the operators arrive.
struct Arrived{int x;State z;bool ok;};
Arrived pass(Model&m,const Task&t,int i,bool study){
 Arrived p{t.sym[0],{},true};
 for(size_t k=0;k<t.moves[i].size();k++){
   int y=m.step(p.x,t.g[t.moves[i][k]],p.z);
   p.ok&=(y==t.truth[i][k+1]);
   p.x=study?t.truth[i][k+1]:y;
 }
 return p;
}
using Pair=array<Arrived,2>;
Pair pairAt(Model&m,const Task&t,bool study){
 return {pass(m,t,0,study),pass(m,t,1,study)};
}
State changed(const Pair&p,int i,char intervention){
 if(intervention=='Z')return {};
 if(intervention=='X')return p[1-i].z;
 return p[i].z;
}
Run initial(const Task&t){
 Analog base(t.seed,settings(),3);
 Run r(base,t.seed);
 mt19937 mix(t.seed+30221);
 vector<array<int,3>> ops;
 for(int j=0;j<5;j++)for(int x=0;x<4;x++)ops.push_back({x,t.g[j],t.rule[j][x]});
 auto b=ops;
 for(int i:{0,1})b.push_back({t.target,t.g[FORK],t.out[i]});
 b.push_back({t.target,t.g[CHANGE],t.out[2]});
 for(int rep=0;rep<6;rep++){
   shuffle(b.begin(),b.end(),mix);
   for(auto [x,g,y]:b)r.m.base.see(x,g,y);
 }
 r.rest();
 for(int ep=1;ep<=40;ep++){
   for(int v:{0,1}){
     (void)v;shuffle(ops.begin(),ops.end(),mix);
     for(auto [x,g,y]:ops){State z{};r.teach(x,g,y,z);}
   }
   array<int,32> order{};fill_n(order.begin(),16,1);
   shuffle(order.begin(),order.end(),mix);
   for(int i:order){
     auto p=pass(r.m,t,i,true);
     r.teach(p.x,t.g[FORK],t.out[i],p.z);
   }
   if(ep%10==0)r.prune(0,0);
 }
 return r;
}
// Normalized 10-second code-4 core snapshot. Use a separate stream for each matrix bank.
void age(Model&m,int seed){
 Noise n(4,seed+100000);
 auto transfer=[](Noise&n,float*data,int len,bool sign){
   float peak=1e-6;for(int i=0;i<len;i++)peak=max(peak,abs(data[i]));
   for(int i=0;i<len;i++)data[i]=n.transfer(data[i],peak,sign);
 };
 transfer(n,m.base.u.data(),4*DIM,false);
 for(int g=0;g<7;g++){
   Noise k(4,seed+400000*(g+1));Noise& rnd=g?k:n;
   transfer(rnd,m.base.W.data()+g*4*DIM,4*DIM,true);
   auto& h=m.h[g];float peak=1e-6;
   for(auto& row:h.R)for(float v:row)peak=max(peak,abs(v));
   for(auto& row:h.R)for(float& v:row)v=rnd.transfer(v,peak,true);
 }
}
State feature(Model&m,int x,const State&z){
 State f{};assert(x<4);
 for(int d=0;d<DIM;d++)f[d]=(d%4<2?1:-1)*readX(d,m.base.u[x*DIM+d],z[d]);
 return f;
}
double dotp(const State&a,const State&b){return inner_product(a.begin(),a.end(),b.begin(),0.);}
double distanceZ(const State&a,const State&b){
 double d=0;for(int k=0;k<DIM;k++){double v=double(a[k])-b[k];d+=v*v;}
 return sqrt(d);
}
Scores scores(Model&m,int x,int g,const State& z){
 auto v=m.h[g].b;v[m.base.ask(x,g)]++;
 auto f=feature(m,x,z);
 for(int k=0;k<4;k++)v[k]+=inner_product(f.begin(),f.end(),m.h[g].R[k].begin(),0.f);
 State q=z;assert(int(max_element(v.begin(),v.end())-v.begin())==m.step(x,g,q));
 return v;
}
double gap(Model&m,const Task&t,int g,int a,int b,const State&z){
 auto s=scores(m,t.target,t.g[g],z);return double(s[a])-s[b];
}
struct Read{
 int y=0,branch=0,whole=0,end=0;bool all()const{return whole==8;}
};
// t and expected labels are confined to the harness. The circuit sees x,g,z only.
Read probe(Model&m,const Task&t,const Pair&p,int i,int op,int expected,char how){
 auto z=changed(p,i,how);
 int ans=m.step(p[i].x,t.g[op],z);
 Read a{ans,int(p[i].ok&&ans==expected),0,0};
 for(int code=0;code<8;code++){
   int x=ans,y=expected;auto q=z;bool ok=a.branch;
   for(int j=0;j<3;j++){
     int k=3+((code>>j)&1);
     x=m.step(x,t.g[k],q);y=t.rule[k][y];ok&=x==y;
   }
   a.whole+=ok;a.end+=x==y;
 }
 return a;
}
struct Baseline{int f=1,old=1;};
Baseline prepare(Model&m,const Task&t,int aged){
 Pair p=pairAt(m,t,false),u=pairAt(m,t,true);
 auto& U=m.base.u;
 double expected=.5*ldexp(1.,-t.L)*sqrt(inner_product(U.begin()+t.sym[1]*DIM,U.begin()+(t.sym[1]+1)*DIM,
      U.begin()+t.sym[2]*DIM,0.,plus<double>(),[](float a,float b){return (double(a)-b)*(double(a)-b);}));
 double dz=distanceZ(u[0].z,u[1].z);
 assert(abs(dz-expected)<5e-6);
 double margin0=gap(m,t,FORK,t.out[0],t.out[1],u[0].z);
 double margin1=gap(m,t,FORK,t.out[0],t.out[1],u[1].z);
 double sep=margin0-margin1;
 int pre=p[0].ok&&p[1].ok,anchor=0,hit=1,swaps=1,zero=1,orig=1,already=0,events=0,final=0;
 for(int i:{0,1}){
   auto a=probe(m,t,p,i,FORK,t.out[i],'N');
   hit&=a.all();anchor+=a.branch;events+=a.whole;final+=a.end;
   auto b=probe(m,t,p,i,FORK,t.out[i],'Z');
   zero&=b.all();
   swaps&=probe(m,t,p,i,FORK,t.out[1-i],'X').all();
   orig&=probe(m,t,p,i,CHANGE,t.out[2],'N').all();
   already+=m.base.ask(t.target,t.g[CHANGE])==t.out[2];
 }
 assert(!zero);
 int hist2=(t.truth[0][t.L+2]!=t.truth[1][t.L+2]||t.truth[0][t.L+1]!=t.truth[1][t.L+1]);
 // Last two *past* inputs, separately from current. The table stores both demonstrated answers.
 assert(hist2==(t.L<=1));
 // Reference tables, fitted on the two observed F episodes, with last-write ties.
 auto tag=[&](int i,int mode){
   if(!mode)return 0;
   if(mode==1)return int(t.moves[i].front()==SET_B);
   auto& v=t.truth[i];return 4*v[v.size()-3]+v[v.size()-2];
 };
 for(int which=0;which<3;which++){
   array<int,16> table{};
   for(int i:{0,1})table[tag(i,which)]=t.out[i];
   bool correct=true;
   for(int i:{0,1})correct&=table[tag(i,which)]==t.out[i];
   assert(correct==(which==2?bool(hist2):bool(which)));
 }
 cout<<t.seed<<','<<t.L<<','<<aged<<",B,0,N,"<<pre<<','<<hit<<','<<orig<<','<<anchor<<','<<events<<','<<final<<','
     <<zero<<','<<swaps<<','<<dz<<','<<expected<<','<<sep<<','<<(dz==0)<<','<<hist2<<','<<already/2<<",0,0,0,0,0,0,0,0,0,0,0,0\n";
 return {hit,orig};
}

// Two opposite assignments, otherwise identical output stream. No label in p besides z.
struct Twin{
 Run left,right;
 Twin(const Run& base):left(base),right(base){}
 Run& at(int i){return i?right:left;}
};
void teachOne(Run&r,const Task&t,int path,int obs,char intervention){
 auto p=pass(r.m,t,intervention=='X'?1-path:path,true);
 if(intervention=='Z')p.z.fill(0);
 r.teach(p.x,t.g[CHANGE],obs,p.z);
}
void assess(Twin&tw,const Task&t,const Run&init,Baseline old,int aged,char kind,int n,char how){
 int chosen=0,spared=0,paired=1,reversed=1,zero=1,fp=1,gpair=1;
 int events=0,last=0,success=0,pre=1;
 double self=0,cross=0,err=0;
 for(int side:{0,1}){
   Model m=tw.at(side).m;
   assert(m.base.u==init.m.base.u&&m.base.W==init.m.base.W);
   for(int g=0;g<7;g++)if(g!=t.g[CHANGE]){
     assert(m.h[g].R==init.m.h[g].R&&m.h[g].b==init.m.h[g].b);
   }
   if(aged)age(m,t.seed);
   Pair p=pairAt(m,t,false);Pair observed=pairAt(m,t,true);
   auto train=feature(m,t.target,changed(observed,side,how));
   for(int k:{0,1}){
     int y=t.out[k==side?3:2];
     pre&=p[k].ok;
     auto a=probe(m,t,p,k,CHANGE,y,'N');
     auto b=probe(m,t,p,k,CHANGE,t.out[k==side?2:3],'N');
     auto c=probe(m,t,p,k,CHANGE,y,'Z');
     auto f=probe(m,t,p,k,FORK,t.out[k],'N');
     if(k==side)chosen+=a.all();else spared+=a.all();
     success+=a.branch;events+=a.whole;last+=a.end;
     paired&=a.all();reversed&=b.all();zero&=c.all();fp&=f.all();gpair&=a.branch;
     double v=gap(m,t,CHANGE,t.out[3],t.out[2],observed[k].z);
     // The G head receives no writes prior to the intervention.
     auto &head=init.m.h[t.g[CHANGE]];
     for(auto &row:head.R)for(float value:row)assert(value==0);
     for(float value:head.b)assert(value==0);
     if(!aged){
       int y0=m.base.ask(t.target,t.g[CHANGE]);v-=(y0==t.out[3])-(y0==t.out[2]);
       if(n==1&&kind=='I'&&y0==t.out[2]){
         auto fk=feature(m,t.target,observed[k].z);
         double expect=.2*(1+dotp(train,fk))/(1+dotp(train,train));
         err=max(err,abs(expect-v));assert(err<2e-6);
       }
     }else{
       // M columns give post-snapshot margins only. Analytic increments use I.
     }
     if(k==side)self+=v*.5;else cross+=v*.5;
   }
 }
 assert(!zero);
 if(how=='Z'||n==0)assert(!paired&&!reversed);
 assert(fp==old.f);
 int complete=pre&&(kind=='R'||old.old)&&old.f&&fp;
 cout<<t.seed<<','<<t.L<<','<<aged<<','<<kind<<','<<n<<','<<how<<','<<pre<<','<<fp<<','<<old.old
     <<','<<success<<','<<events<<','<<last<<",0,0,0,0,0,0,0,0,"
     <<chosen<<','<<spared<<','<<paired<<','<<gpair<<','<<(complete&&paired)<<','<<(complete&&reversed)
     <<','<<zero<<','<<self<<','<<cross<<','<<self-cross<<','<<err<<','<<(complete&&chosen==2)<<'\n';
}
void study(const Task&t){
 auto trained=initial(t);
 Baseline base[2];
 for(int agebit:{0,1}){
    Model m=trained.m;
    if(agebit)age(m,t.seed);
    base[agebit]=prepare(m,t,agebit);
 }
 Twin blank(trained);for(int ab:{0,1})assess(blank,t,trained,base[ab],ab,'I',0,'N');
 for(char kind:string("IR"))for(char how:string("NZX")){
   Twin pair(trained);mt19937 gen(t.seed+7901);
   int stop=kind=='I'?64:640;
   for(int n=1;n<=stop;n++){
     bool first=gen()%2;
     for(int i:{0,1}){
       Run&r=pair.at(i);
       if(kind=='I')teachOne(r,t,i,t.out[3],how);
       else for(int j:{int(first),1-int(first)})teachOne(r,t,j?i:1-i,t.out[j?3:2],how);
     }
     if(n==1||n==6||n==16||n==64||n==640)
       for(int ab:{0,1})assess(pair,t,trained,base[ab],ab,kind,n,how);
   }
 }
}
int main(int argc,char**argv){
 assert(argc==3);gate='K';setMode(-2);int q=0;
 while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50);cout<<setprecision(11);
 for(int s=atoi(argv[1]);s<=atoi(argv[2]);s++)for(int d:delays)study(Task(s,d));
}
