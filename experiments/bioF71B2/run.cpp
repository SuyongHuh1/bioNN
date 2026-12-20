#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
struct Log{
 int prev,ed=0,err=0;
 string path,events;
 bitset<M> seen;
 Log(int a):prev(a){}
 void step(int nw,bool good){
 ed+=nw;err+=!good;
 path+="0123456789abcdef"[prev];events+=nw?'1':'0';
 }};
int cells(bitset<M> b){bitset<N> c;for(int q=0;q<M;q++)if(b[q])c[q/8]=1;return c.count();}
int main(int argc,char**argv){
 int seed=atoi(argv[1]);method=0;rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 bitset<N> f[22],b[22],through;
 bitset<M> routes;
 auto fixed=[&](int i,int t){return (t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0);};
 for(int t=0;t<22;t++)for(int i=0;i<N;i++){
 if(fixed(i,t)){f[t][i]=n.in[i]>=0;continue;}
 for(auto e:n.e[i])if(t>=e.d&&f[t-e.d][e.j])f[t][i]=1;
 }
 for(int t=21;t>=0;t--){
 if(t>=14)for(int i:n.idx)b[t][i]=1;
 for(int i=0;i<N;i++)if(b[t][i]&&!fixed(i,t))for(int k=0;k<8;k++){
 auto e=n.e[i][k];if(t<e.d)continue;
 b[t-e.d][e.j]=1;if(f[t-e.d][e.j])routes[i*8+k]=1;}
 through|=f[t]&b[t];}
 auto order=[](int s){vector<int> v;mt19937 g(s+2222);
 for(int j=0;j<32;j++){int o[]={0,1,2,3};shuffle(o,o+4,g);v.insert(v.end(),o,o+4);}return v;};
 for(int rev:{0,1}){
 region(n,0);Learner a(n,base,22,F,seed);
 for(int r:order(seed)){bool good=a.run(r)==(rev^(r/2)^(r%2));if(!good){a.change(-1);a.propose(false,0);}}
 int A=a.check(rev);region(n,3);
 bitset<M> live,sent,cand;bitset<N> fired;
 for(int row=0;row<8;row++){
 if(row==4)swapB();
 a.run(row%4);
 if(row<4){for(int q=0;q<M;q++)if(a.active(q))live[q]=1;}
 else{a.change(-1);for(int q:valid)if(a.probe[q]>0)cand[q]=1;}
 for(int t=0;t<22;t++)for(int i=0;i<N;i++)if(b[t][i]&&f[t][i]){
 if(a.s.x[t+3][i])fired[i]=1;
 if(!fixed(i,t))for(int k=0;k<8;k++){auto e=n.e[i][k];
 if(t>=e.d&&f[t-e.d][e.j]&&a.s.x[t+3-e.d][e.j])sent[8*i+k]=1;}
 }}
 assert((sent&~routes).none()&&(fired&~through).none());
 int pre=a.check(seed%2),bs=seed+100000;auto seq=order(bs);
 auto start=[&](Learner&z){
 z.g.seed(bs+6666);z.proposals=0;fill(z.touched,z.touched+M,0);
 assert(z.check(seed%2)==pre);swapB();assert(z.check(rev)==A);swapB();};
 auto test=[&](Learner&z,int r){return z.run(r)==(seed%2^(r/2)^(r%2));};
 auto assess=[&](Learner&z,Log&h,int nw,bool ok){
 if(nw){swapB();h.prev=z.check(rev);swapB();}h.step(nw,ok);};
 auto report=[&](Learner&z,Log&h,string name){
 int B=z.check(seed%2);swapB();assert(h.prev==z.check(rev));swapB();
 bitset<M> net;int edits=0;for(int q=0;q<M;q++){net[q]=a.weight(q)!=z.weight(q);edits+=z.touched[q];if(z.touched[q])h.seen[q]=1;}
 assert(edits==h.ed&&h.path.size()==128);
 cout<<seed<<','<<N<<','<<type<<','<<rev<<','<<name<<','<<A<<','<<pre<<','<<h.prev<<','<<B<<','<<a.proposals<<','<<h.ed<<','<<h.err<<','<<net.count()<<','<<(net&live).count()<<','<<h.seen.count()<<','<<cells(h.seen)<<','<<through.count()<<','<<routes.count()<<','<<fired.count()<<','<<sent.count()<<','<<cand.count()<<','<<cells(cand)<<','<<h.path<<','<<h.events<<'\n';};
 for(int L=0;L<=4;L++){
 region(n,L);Learner z=a;start(z);Log h(A);
 for(int r:seq){bool ok=test(z,r);int before=z.proposals;
 if(!ok&&L!=4){z.change(-1);z.propose(false,0);}
 assess(z,h,z.proposals-before,ok);}
 if(L==4)assert(h.ed==0&&pre==z.check(seed%2));
 report(z,h,L==4?"Z":"L"+to_string(L));}
 Learner u=a,v=a;start(u);start(v);Log x(A),y(A);
 auto pick=[&](Learner&z,int L){
 region(n,L);z.change(-1);double sum=0;for(int q:valid)sum+=z.probe[q];
 if(!sum)return -1;
 double p=sum*((z.g()+.5)/4294967296.);
 for(int q:valid)if((p-=z.probe[q])<0)return q;
 abort();};
 for(int r:seq){
 bool c=test(u,r),d=test(v,r);int nw=0;
 if(!c&&!d){int q=pick(u,0),w=pick(v,1);
 if(q>=0&&w>=0){u.flip(q);v.flip(w);nw=1;}}
 assess(u,x,nw,c);assess(v,y,nw,d);}
 assert(x.events==y.events&&x.ed==y.ed);
 report(u,x,"M0");report(v,y,"M1");swapB();
 }}}
