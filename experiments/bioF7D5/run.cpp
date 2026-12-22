#include "../bioE0/net.h"
const int T=28,END=22;const double RATE=.0625;
void wire(Net&n,int seed,int type){
 int N=n.n;mt19937 g(1500000+seed);if(!type)return;
 for(int i=0;i<N;i++)for(int k=0;k<8;k++){int j;bool ok;do{
  if(k==7){do{j=g()%N;}while(min(abs(i-j),N-abs(i-j))<=16);}
  else j=(N+(i/16-(k>=4))*16+int(g()%32))%N;
  ok=j!=i;for(int l=0;l<k;l++)if(n.e[i][l].j==j)ok=false;}while(!ok);n.e[i][k].j=j;}
 for(int i=0;i<N;i++)n.dist[i]=n.in[i]<0?999:0;
 bool c=true;while(c){c=false;for(int i=0;i<N;i++)for(auto a:n.e[i])if(n.dist[i]>1+n.dist[a.j]){n.dist[i]=1+n.dist[a.j];c=true;}}
}
struct Brain{
 int n,sg[512][8],sign[512],in[512],out[512],src[512][8],dl[512][8],w[512][8],th[512];float fth[512];double rate[512];
 int pat[2][8],osg[8];vector<int> outs;vector<int> valid;bool ok[512];
 int x[T+3][512],v[T+3][512];float probe[4096];
 int run(int a,int end=END){
  for(int t=0;t<end;t++)for(int i=0;i<n;i++){
   int y=0;for(int k=0;k<8;k++)y+=w[i][k]*x[t+3-dl[i][k]][src[i][k]];
   v[t+3][i]=y;
   x[t+3][i]=in[i]>=0&&t<10?(pat[t<4?1:0][in[i]]^(t<4?a/2:a%2)):out[i]>=0&&t<4?0:y>=fth[i];}
  return score(0,n);}
 int score(int lo,int hi){int s=0;for(int i:outs)if(i>=lo&&i<hi)for(int t=END-8;t<END;t++)s+=(2*x[t+3][i]-1)*osg[out[i]];return s;}
 void tune(int seed){mt19937 g(seed+88800);int o[]={0,1,2,3};for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int a:o){run(a,T);
  for(int i=0;i<n;i++){int c=0;for(int t=4;t<T;t++)c+=x[t+3][i];if(in[i]<0)fth[i]=clamp(fth[i]+.5f*(c/24.f-.15f),1.f,6.f);}}}}
 void setup(){
  vector<int> d(n);for(int i=0;i<n;i++)d[i]=out[i]>=0?0:999;
  bool c=true;while(c){c=false;for(int i=0;i<n;i++)for(int k=0;k<8;k++)if(d[src[i][k]]>d[i]+1){d[src[i][k]]=d[i]+1;c=true;}}
  valid.clear();for(int i=0;i<n;i++){ok[i]=in[i]<0&&out[i]<0&&d[i]>=3&&d[i]<999;if(ok[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);th[i]=ceil(fth[i]);}}
 static float mg(float x,float y){return x+(1.f-x)*y;}
 void back(){
  static float b[25][512];memset(b,0,sizeof b);memset(probe,0,sizeof probe);
  for(int t=END-8;t<END;t++)for(int i:outs)b[t+3][i]=1;
  for(int t=END-1;t>=0;t--)for(int i=0;i<n;i++){
   float a=b[t+3][i];if(!a||(t<10&&in[i]>=0)||(t<4&&out[i]>=0))continue;
   int V=v[t+3][i],y=x[t+3][i],m=y?V-th[i]:th[i]-1-V;float soft=a/((1+m)*(1+m));
   for(int k=0;k<8;k++){int p=t+3-dl[i][k],j=src[i][k],q=i*8+k,s=x[p][j],W=w[i][k];
    bool hit=(V+(1-2*s)*W>=th[i])!=y;float r=hit?a:soft*.25f;
    if(p>=3&&W)b[p][j]=mg(b[p][j],r);
    if(!s||!ok[i])continue;
    float u=((V+3*sg[i][k]-2*W>=th[i])!=y)?a:soft*.25f;if(u>0)probe[q]=mg(probe[q],u);}}}
};
void load(Brain&b,Net&n,int off){
 for(int i=0;i<n.n;i++){int c=i+off;b.sign[c]=n.sign[i];b.in[c]=n.in[i];b.out[c]=n.out[i];b.fth[c]=n.th[i]-.5;b.rate[c]=RATE;
  for(int k=0;k<8;k++){b.src[c][k]=n.e[i][k].j+off;b.dl[c][k]=n.e[i][k].d;b.sg[c][k]=n.sign[n.e[i][k].j];}
  if(n.out[i]>=0)b.outs.push_back(c);}}
int main(int argc,char**argv){
 bool dev=argc>3;
 for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int type:{0,5}){if(type)continue;
  Net L(seed,512,16),S(seed,256,16);wire(L,seed,type);wire(S,seed,type);
  int cl=L.pick(seed,4),cs=S.pick(seed,4);if(cl<16||cs<8){cout<<"SKIP,"<<seed<<endl;continue;}
  Net S2(seed+700000,256,16);
  if(S2.pick(seed+700000,4)<8){cout<<"SKIP,"<<seed<<endl;continue;}
  Net L16=L;
  vector<int> pool;for(int i=0;i<512;i++)if(L.dist[i]==4)pool.push_back(i);
  mt19937 rng(900000+seed+80000);shuffle(pool.begin(),pool.end(),rng);
  for(int i=0;i<8;i++){assert(pool[i]==L.idx[i]);L16.out[pool[i+8]]=i;}
  clock_t startTime=clock();
  if(cs<8){cout<<"SKIP,"<<seed<<','<<type<<','<<cs<<'\n';if(!dev)continue;}
  int alt[2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto a=L.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
  auto order=[](int s){vector<int> v;mt19937 g(s+2222);for(int j=0;j<32;j++){int o[]={0,1,2,3};shuffle(o,o+4,g);v.insert(v.end(),o,o+4);}return v;};
  for(string arm:{"big8","big16","dup8","dup16","div8","div16"}){
   static Brain b;b=Brain();b.n=512;
   if(arm=="big8")load(b,L,0);
   else if(arm=="big16")load(b,L16,0);
   else {
    load(b,S,0);load(b,arm.substr(0,3)=="dup"?S:S2,256);
    if(arm.back()=='8'){
     int count[2]={};bool keep[8];
     for(int i=0;i<8;i++)keep[i]=count[L.pat[0][1][i]]++<2;
     vector<int> selected;
     for(int i:b.outs)if(keep[b.out[i]])selected.push_back(i);else b.out[i]=-1;
     b.outs=selected;
    }
   }
   assert(b.outs.size()==(arm.back()=='8'?8:16));
   for(int i=0;i<b.n;i++)for(int k=0;k<8;k++)b.w[i][k]=b.sg[i][k];
   memcpy(b.pat[0],L.pat[0][0],32);memcpy(b.pat[1],L.pat[1][0],32);for(int j=0;j<8;j++)b.osg[j]=1-2*L.pat[0][1][j];
   b.tune(seed);b.setup();static Brain start;start=b;
   for(int rev:{0,1}){
    b=start;
    bool done=false;vector<int> changed;

    auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],b.pat[t][j]);};
    auto check=[&](int y,int lo,int hi){int m=0;for(int a=0;a<4;a++){b.run(a);m|=((b.score(lo,hi)>0)==(y^(a/2)^(a%2)))<<a;}return m;};
    int k0=0;for(int a=0;a<4;a++)k0+=b.run(a)>0;int by=seed%2,A0=check(rev,0,b.n),A=0,B=0,prev=0,wr[2]={},sc[4],slowW=0;string path;mt19937 g(seed+6666);
    for(int p=0;p<2;p++){g.seed(seed+p*100000+6666);
     for(int r:order(seed+p*100000)){
      bool good=(b.run(r)>0)==((p?by:rev)^(r/2)^(r%2));int bf=wr[p];
      changed.clear();if(!good){b.back();for(int q:b.valid)if(b.probe[q]>0&&double(g())/4294967296.<-expm1(-b.rate[q/8]*b.probe[q])){
        int&W=b.w[q/8][q%8];W=3*b.sg[q/8][q%8]-W;wr[p]++;changed.push_back(q);slowW+=b.rate[q/8]<RATE;}}
      if(p&&!done&&changed.size()>=2){
       done=true;
       auto state=[&](){int h=check(by,0,512);swapB();int l=check(rev,0,512);swapB();return 16*h+l;};
       auto flip=[&](int q){int &W=b.w[q/8][q%8];W=3*b.sg[q/8][q%8]-W;};
       int full=state();for(int q:changed)flip(q);
       int initial=state();assert((initial&15)==prev);
       cout<<"G,"<<seed<<','<<rev<<','<<arm<<','<<path.size()<<','<<initial<<','<<full;
       for(int q:changed){flip(q);cout<<','<<q<<':'<<state();flip(q);}
       for(int q:changed)flip(q);
       assert(state()==full);cout<<'\n';
      }
      if(p){if(wr[p]!=bf){swapB();prev=check(rev,0,b.n);swapB();}path+="0123456789abcdef"[prev];}}
     if(!p){A=prev=check(rev,0,b.n);for(int a=0;a<4;a++)sc[a]=b.run(a);swapB();B=check(by,0,b.n);}}
    int Bf=check(by,0,b.n),Ba=check(by,0,256),Bb=b.n>256?check(by,256,512):0;swapB();
    int Af=check(rev,0,b.n),Aa=check(rev,0,256),Ab=b.n>256?check(rev,256,512):0;assert(Af==prev);
    cout<<"R,"<<seed<<','<<type<<','<<rev<<','<<arm<<','<<A0<<','<<A<<','<<B<<','<<Af<<','<<Bf<<','<<wr[0]<<','<<wr[1]<<','<<slowW<<','<<Aa<<','<<Ab<<','<<Ba<<','<<Bb<<','<<(k0==0||k0==4);
    for(int s:sc)cout<<','<<s;cout<<','<<path<<'\n';}
  }assert(double(clock()-startTime)/CLOCKS_PER_SEC<120);}
}
