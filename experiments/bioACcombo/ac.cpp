#include "base.h"
using W=array<U,32>;
Result memo[65536];
struct Net{
 int L;
 int out(const W&w){
 if(!L)return memo[w[0]].value;
 U x[4]={0xaaaa,0xcccc,0xf0f0,0xff00},y[4];
 for(int i=0;i<L;i++){
 int v=w[i];
 for(int j=0;j<(i==L-1?1:4);j++,v>>=4)y[j]=cell(x[0]^-(v&1),x[1]^-((v>>1)&1),x[2]^-((v>>2)&1),x[3]^-((v>>3)&1));
 if(i+1<L)copy_n(y,4,x);}
 return y[0];}
 int err(const W&w,int t){return L?out(w)^t:bad(memo[w[0]],t);}
 int n(){return L?16*(L-1)+4:16;}
};
void test(ofstream&f,Net net,int t,int r,W a,int p,int hold,int scope){
 int L=net.L;mt19937 g(23000000+t*32+r),h(391000+t*32+r);g();
 W w=a,b=w;int row=-1,attempt=0,edits=0,commits=0,joint=0,trip=0,other=0;
 vector<int> live;
 for(int q=0;q<4096;q++){
 if(row<0||!hold)row=g()%16;
 if(!(net.err(b,t)>>row&1)){
 if(!live.empty()){
 commits++;
 if(L&&live.size()>=2&&live.size()<=3&&(net.err(w,t)>>row&1)){
 int layers=0;for(int j:live)layers|=1<<(j/16);
 bool minimal=__builtin_popcount((unsigned)layers)==int(live.size());
 for(int mask=1;minimal&&mask<(1<<live.size())-1;mask++){
 W c=w;for(int k=0;k<int(live.size());k++)if(mask>>k&1)c[live[k]/16]^=1<<(live[k]%16);
 minimal=net.err(c,t)>>row&1;}
 if(minimal){if(live.size()==2)joint++;else trip++;}}
 if(!(net.err(w,t)>>row&1))other++;
 w=b;live.clear();}
 row=-1;attempt=0;continue;}
 if(p==-1&&attempt==4){b=w;live.clear();row=-1;attempt=0;continue;}
 if(q==4095)break;
 for(int k=int(live.size())-1;k>=0;k--)if(p>=0&&int(h()%8)>=p){
 int j=live[k];b[j/16]^=1<<(j%16);live[k]=live.back();live.pop_back();}
 int j=scope==1?net.n()-4+g()%4:scope==2?g()%16:g()%net.n();
 auto it=find(live.begin(),live.end(),j);if(it==live.end())live.push_back(j);else live.erase(it);
 b[j/16]^=1<<(j%16);attempt++;edits++;
 }
 int e=net.err(w,t),required=0,changed=0,minlayers=-1;
 if(!e&&L){
 for(int i=0;i<L;i++){W c=w;c[i]=a[i];required+=!!net.err(c,t);changed+=a[i]!=w[i];}
 if(L<=8){minlayers=L;for(int m=0;m<1<<L;m++)if(__builtin_popcount(m)<minlayers){
 W c=a;for(int i=0;i<L;i++)if(m>>i&1)c[i]=w[i];if(!net.err(c,t))minlayers=__builtin_popcount(m);}}
 }
 f<<L<<','<<t<<','<<r<<','<<p<<','<<hold<<','<<scope<<','<<!e<<','<<16-__builtin_popcount(e)<<','<<edits<<','<<commits<<','<<joint<<','<<trip<<','<<other<<','<<required<<','<<changed<<','<<minlayers<<','<<!net.err(a,t)<<'\n';
}
int main(int argc,char**argv){
 int id=atoi(argv[1]);ofstream f("ac"+to_string(id)+".csv");
 f<<"L,t,r,p,hold,scope,exact,right,edits,commits,pair,triple,already,required,changed,minlayers,initial\n";
 dim=4;set<int> tasks;
 for(int j=0;j<65536;j++){auto z=memo[j]=simulate(j);if(!z.unst&&depends(z.value))tasks.insert(z.value);}
 assert(tasks.size()==245);
 for(int L:{4,8,16,32})for(int r=id;r<512;r+=8){
 Net n{L};mt19937 g(43190+L*10000+r);W w={},a={};for(int i=0;i<L;i++)a[i]=g();
 int t=0;for(int k=0;k<100000;k++){for(int i=0;i<L;i++)w[i]=g();t=n.out(w);if(depends(t))break;}assert(depends(t));
 for(int p:{0,4,6,7,8})for(int hold:{0,1})test(f,n,t,r,a,p,hold,0);
 for(int scope:{1,2})test(f,n,t,r,a,6,1,scope);
 }
 int k=0;for(int t:tasks)if(k++%8==id)for(int r=0;r<32;r++){
 W a={};mt19937 g(23000000+t*32+r);a[0]=g();
 for(int p:{-1,0,4,6,7,8})for(int hold:{0,1})if(p>=0||hold)test(f,{0},t,r,a,p,hold,0);}
 return 0;
}
