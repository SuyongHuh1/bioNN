#define main original_main
#include "../bioE3/main.cpp"
#undef main
using Bits=bitset<64>;
struct Snap{
 int pred=0;
 Bits y[8];
 bitset<M> active,linked;
};
int main(int argc,char**argv){
 method=0;rate=.0625;
 string file=argv[1];int seed=stoi(file);
 ofstream raw(file+".frames"),log(file+".changes");
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 bitset<N> boundary[22],cone[22];
 for(int t=21;t>=0;t--){
 if(t>=14)for(int i:n.idx)cone[t][i]=boundary[t][i]=1;
 for(int i=0;i<N;i++)if(cone[t][i]&&!(n.in[i]>=0&&t<10)&&!(n.out[i]>=0&&t<4))
 for(auto e:n.e[i])if(t>=e.d){cone[t-e.d][e.j]=1;if(t>=14&&boundary[t][i])boundary[t-e.d][e.j]=1;}
 }
 for(int rev:{0,1}){
 string id=to_string(type)+" "+to_string(rev);
 auto snap=[&](Learner&z,char phase){
 Snap u;array<array<bitset<N>,22>,8> h{};
 for(int r=0;r<8;r++){
 if(r==4)swapB();
 int ans=z.run(r%4);u.pred|=ans<<r;
 for(int t=0;t<22;t++)for(int i=0;i<N;i++)h[r][t][i]=z.s.x[t+3][i];
 if(r<4)for(int q:valid){auto e=n.e[q/8][q%8];for(int t=e.d;t<22;t++)if(h[r][t-e.d][e.j]){
 u.active[q]=1;if(cone[t][q/8])u.linked[q]=1;}}
 int sum=0;
 for(int j=0;j<8;j++)for(int t=14;t<22;t++){
 bool v=h[r][t][n.idx[j]];u.y[r][j*8+t-14]=v;
 sum+=(2*v-1)*(1-2*n.pat[0][1][j]);}
 assert(ans==(sum>0));raw<<id<<" "<<phase<<" "<<r<<" "<<sum<<" "<<u.y[r].to_ullong();
 auto eq=[&](int s,int t,bool cut){
 for(int b=t-2;b<=t;b++){auto a=h[r][b]^h[s][b];if(cut)a&=boundary[b];if(a.any())return false;}return true;};
 for(int t=9;t<=21;t++){
 int s=0;while(!eq(s,t,false))s++;raw<<" "<<s;
 for(int b=t+1;b<22;b++)assert(h[r][b]==h[s][b]);
 }
 int s=0;while(!eq(s,13,true))s++;assert(u.y[r]==u.y[s]);raw<<" "<<s;
 for(int t=0;t<22;t++)raw<<" "<<h[r][t].count();
 raw<<"\n";
 }swapB();return u;};
 Learner a(n,base,22,F,seed);auto init=snap(a,'I');train(a,rev,seed);int A=a.check(rev);auto first=snap(a,'A');
 Learner z=a;swapB();int bs=seed+100000;z.g.seed(bs+6666);mt19937 ord(bs+2222);z.proposals=0;fill(z.touched,z.touched+M,0);
 int prev=A,step=0;vector<int> old(M);for(int q:valid)old[q]=z.weight(q);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int r:o){bool correct=z.run(r)==(seed%2^(r/2)^(r%2));z.change(-1);int prior=z.proposals;z.propose(correct,method);int num=z.proposals-prior;
 int changes=0;log<<id<<" "<<step++<<" "<<r<<" "<<correct<<" "<<num;
 if(num){for(int q:valid)if(old[q]!=z.weight(q)){old[q]=z.weight(q);changes++;log<<" "<<q;}
 swapB();prev=z.check(rev);swapB();}
 assert(num==changes);log<<" "<<prev<<"\n";
 }}
 int B=z.check(seed%2);swapB();int AB=z.check(rev);assert(prev==AB);
 auto last=snap(z,'F');int target=(rev?9:6)+16*(seed%2?9:6);
 assert((255^target^last.pred)==AB+16*B);assert(((255^target^first.pred)&15)==A);
 bitset<M> changed;for(int q:valid)changed[q]=a.weight(q)!=z.weight(q);
 int outdiff=0;for(int r=0;r<4;r++)outdiff+=(first.y[r]^last.y[r]).count();
 cout<<seed<<","<<type<<","<<rev<<","<<init.pred<<","<<A<<","<<AB<<","<<B<<","<<a.proposals<<","<<z.proposals<<","<<first.pred<<","<<last.pred<<","<<changed.count()<<","<<(first.active&changed).count()<<","<<(first.linked&changed).count()<<","<<outdiff<<endl;
 }}}
