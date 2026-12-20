#define main original_main
#include "../bioE3/main.cpp"
#undef main
using Lanes=uint64_t;
constexpr Lanes one=0x0101010101010101ULL;
Lanes x[25][N],forced[10][N];
int src[M],offsets[N],alt[2][8],target,margin;
using W=array<int,M>;
void swapB(Net&n){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);}
void prepare(Net&n,Sim&s,int seed){
 mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 for(int i=0;i<N;i++){
 offsets[i]=128-int(ceil(s.th[i]));
 for(int k=0;k<8;k++){auto e=n.e[i][k];src[i*8+k]=(3-e.d)*N+e.j;}
 if(n.in[i]>=0)for(int t=0;t<10;t++){
 Lanes v=0;for(int r=0;r<8;r++)v|=Lanes((r<4?n.pat[t<4][0]:alt[t<4])[n.in[i]]^((r%4)>>(t<4)&1))<<(8*r);
 forced[t][i]=v;}
 }
}
int fast(Net&n,const W&w){
 // Eight independent byte lanes. Signed sum plus offset stays within [106,143].
 for(int t=0;t<22;t++){
 for(int i=0;i<N;i++){
 Lanes v=one*offsets[i];
 for(int q=i*8;q<i*8+8;q++)v+=w[q]*x[t+src[q]/N][src[q]%N];
 x[t+3][i]=(v>>7)&one;
 if(t<10&&n.in[i]>=0)x[t+3][i]=forced[t][i];
 if(t<4&&n.out[i]>=0)x[t+3][i]=0;
 }}
 Lanes sum=one*64;
 for(int t=17;t<=24;t++)for(int j=0;j<8;j++)sum+=(1-2*n.pat[0][1][j])*x[t][n.idx[j]];
 int pred=0; margin=0;
 for(int r=0;r<8;r++){int v=int((sum>>(8*r))&255)-64;pred|=(v>0)<<r; margin+=clamp((2*v-1)*((target>>r&1)?1:-1),-15,3);}
 return pred;
}
W extract(Sim&s){W w;for(int q=0;q<M;q++)w[q]=s.w[q/8][q%8];return w;}
int verify(Learner&z,W w,bool small=false){
 auto&n=z.n;int pred=fast(n,w),ref=0;
 for(int q=0;q<M;q++){int sg=n.sign[n.e[q/8][q%8].j];assert(w[q]==sg||((small||okcell[q/8])&&w[q]==2*sg));z.weight(q)=w[q];}
 for(int r=0;r<8;r++){
 if(r==4)swapB(n);
 ref|=z.run(r%4)<<r;
 for(int t=0;t<22;t++)for(int i=0;i<N;i++)if(z.s.x[t+3][i]!=int(x[t+3][i]>>(8*r)&1)){
 cerr<<"INVALID row tick cell "<<r<<" "<<t<<" "<<i<<endl;exit(2);}
 }swapB(n);assert(ref==pred);return pred;
}
void tiny(){
 // Isolate 32 cells including input and output ports, eight variable edges.
 Net n(77,N,16);fill(n.out,n.out+N,-1);
 for(int j=0;j<8;j++)n.out[n.idx[j]=24+j]=j;
 for(int i=0;i<32;i++)for(int k=0;k<8;k++)n.e[i][k].j=(i+31-2*k)%32;
 Sim s(n);prepare(n,s,77);Learner z(n,s,22,F,77);
 set<int> reachable;W init=extract(s);
 for(int m=0;m<256;m++){W w=init;for(int k=0;k<8;k++)w[(16+k)*8+k]*=1+(m>>k&1);
 reachable.insert(verify(z,w,true));}
 assert(reachable.size()>1&&reachable.size()<256);
 cout<<"tiny assignments 256, SAT target masks "<<reachable.size()<<", UNSAT "<<256-reachable.size()<<endl;
}
void save(string path,const W&w){ofstream f(path);for(int q=0;q<M;q++)if(abs(w[q])==2)f<<q<<" ";f<<endl;assert(f.good());}
int pc(int x){return __builtin_popcount(x);}
int main(int argc,char**argv){
 if(argc==1){tiny();return 0;}
 int seed=atoi(argv[1]);rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);prepare(n,base,seed);
 Learner ini(n,base,22,F,seed);
 for(int rev:{0,1}){
 string id=to_string(seed)+"_"+to_string(type)+"_"+to_string(rev);
 target=(rev?9:6)+16*(seed%2?9:6);
 method=0;Learner a=ini;train(a,rev,seed);int A=a.check(rev);
 save(id+".A",extract(a.s));
 cout<<seed<<","<<type<<","<<rev<<","<<valid.size()<<","<<A;
 for(method=0;method<2;method++){
 Learner z=a;swapB(n);train(z,seed%2,seed+100000);int B=z.check(seed%2);swapB(n);int AB=z.check(rev);
 W w=extract(z.s);int mask=255^(verify(z,w)^target);assert(mask==AB+16*B);
 save(id+".L"+to_string(method),w);cout<<","<<AB<<","<<B<<","<<z.proposals;
 }
 if(argc>2){cout<<endl;continue;}
 W init=extract(base),best=init,cur=init;mt19937 gen(seed*100+type*2+rev);
 auto start=chrono::steady_clock::now();auto elapsed=[&](){return chrono::duration<double>(chrono::steady_clock::now()-start).count();};
 int count=0,bscore=-9999,score=-9999,bmask=0;
 ofstream trace(id+".log");
 while(count<4096&&elapsed()<30&&bmask!=255){
 W w=cur; bool reset=count%64==0;
 if(reset){w=init;int pct=(int[]){0,2,5,10,20,35,50,75}[(count/64)%8];for(int q:valid)if(int(gen()%100)<pct)w[q]*=2;}
 else {int loops=1<<(gen()%9);while(loops--){int q=valid[gen()%valid.size()];w[q]=3*init[q]-w[q];}}
 int mask=255^(fast(n,w)^target),value=pc(mask)*200+margin;
 count++;trace<<mask<<" "<<margin<<"\n";
 if(reset||value>=score){cur=w;score=value;}
 if(value>bscore){bmask=mask;bscore=value;best=w;}
 }
 double seconds=elapsed();
 Learner replay=ini;assert((255^(verify(replay,best)^target))==bmask);save(id+".D",best);
 cout<<","<<(bmask&15)<<","<<(bmask>>4)<<","<<count<<","<<seconds<<","<<count_if(best.begin(),best.end(),[](int v){return abs(v)==2;})<<endl;
 }}}
