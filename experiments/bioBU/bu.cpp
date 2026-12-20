#include "common.h"
int score(int y,int target){return 4-__builtin_popcount(y^target);}
int signum(int x){return (x>0)-(x<0);}
void flip(int j){sgn[j/3]^=1<<(j%3);}
int run(){
 Net n;n.until(49);int h[6];for(auto &v:h){v=n.now()[readout];n.step();}return vote(h);}
using Mask=bitset<144>;
int lateErr(int t){
 Net n;n.until(145);Reader r;int m=0;
 for(int i=0;i<28;i++){int y=r.push(n.now()[readout]);if(i>=8)m|=y^t;n.step();}return m;}
using P=array<int,4>;
P propose(mt19937 &g){P p;for(int i=0;i<4;i++){do{p[i]=g()%144;}while(find(p.begin(),p.begin()+i,p[i])!=p.begin()+i);}return p;}
int occ[48],lut[48],shuf[48],base[48];
int fire1(int i,int p,int sign){return __builtin_popcount(p^sign)>=2;}
int addr(int i,const S& s,int x){int p=0;for(int j=0;j<4;j++)p|=((s[id[1][i][j]]>>x)&1)<<j;return p;}
int eval(int mode, Mask *sensitive=nullptr,bool record=false,bool late=false,int target=0){
 Net n;Reader r;int h[6],e=0;
 for(int k=1;k<=(late?172:54);k++){
 if(!record&&mode!=4&&mode!=5&&mode!=7&&!(k==49&&sensitive)){n.step();}
 else{
 S pre=n.now();if(k==25)fill_n(pre.begin(),8,0);n.step();
 for(int i=0;i<48;i++){
 if(!record&&!sensitive&&sgn[i]==base[i])continue;
 for(int x=0;x<4;x++){
 int p=addr(i,pre,x);int bit=1<<p;
 if(record&&x<2)occ[i]|=bit;
 if((mode==4||mode==5||mode==7)&&((mode==5?shuf[i]:occ[i])&bit))
 n.now()[12+i]=(n.now()[12+i]&~(1<<x))|(((lut[i]>>p)&1)<<x);
 if(k==49&&sensitive&&x>=2)for(int j=0;j<3;j++)
 if(fire1(i,p,sgn[i])!=fire1(i,p,sgn[i]^(1<<j)))sensitive->set(3*i+j);
 }}}
 if(late&&k>=145){int y=r.push(n.now()[readout]);if(k>=153)e|=y^target;}
 if(k>=49&&k<=54)h[k-49]=n.now()[readout];
 }
 return late?e:vote(h);
}
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("data"+to_string(part)+".csv"),a("acq"+to_string(part)+".csv");
 a<<"seed,first,success,occupied,sens,harm,overlap\n";f<<"seed,target,start,mode,proposed,accepted,old,new,both,everLost,any,lateMismatch\n";
 for(int seed=11400+part;seed<11880;seed+=8){
 init(seed);mt19937 g(seed*17);int y=run(),q=0;
 for(;q<256&&(y&3)!=2;q++){
 auto p=propose(g);for(int j:p)flip(j);int z=run();
 if((z^2)&~(y^2)&3){for(int j:p)flip(j);}else y=z;}
 if((y&3)!=2){a<<seed<<",256,0,0,0,0,0\n";continue;}
 copy_n(sgn,48,base);fill_n(occ,48,0);Mask sens,harm;
 assert(eval(0,&sens,true)==y);int number=0;
 for(int i=0;i<48;i++){
 int arr[16];iota(arr,arr+16,0);shuffle(arr,arr+16,g);shuf[i]=lut[i]=0;
 for(int p=0;p<16;p++){lut[i]|=fire1(i,p,base[i])<<p;if(occ[i]>>p&1){shuf[i]|=1<<arr[p];number++;}}}
 for(int j=0;j<144;j++){flip(j);if((run()&3)!=2)harm.set(j);flip(j);}
 a<<seed<<','<<q<<",1,"<<number<<','<<sens.count()<<','<<harm.count()<<','<<(sens&harm).count()<<'\n';
 vector<P> seq;for(int i=0;i<256;i++)seq.push_back(propose(g));
 for(int t:{6,10})if(((y^t)&12))for(int mode=0;mode<8;mode++){
 copy_n(base,48,sgn);int cur=y,used=0,accepted=0,lost=0,any=0;Mask sensitive=sens;mt19937 gen(seed*13+t);
 for(int i=0;i<256;i++){
 auto p=seq[i];P change;int count=0;
 if(mode==1||mode==2){
 for(int j:p)count+=!sensitive[j];
 if(mode==2){shuffle(p.begin(),p.end(),gen);change=p;}
 else{count=0;for(int j:p)if(!sensitive[j])change[count++]=j;}
 }else{count=4;change=p;}
 int prev[48];copy_n(sgn,48,prev);for(int h=0;h<count;h++)flip(change[h]);
 if(mode==3){
 for(int j:p){int u=j/3;for(int w=occ[u];w;w&=w-1){int b=__builtin_ctz(w);
 if(fire1(u,b,sgn[u])!=((lut[u]>>b)&1)){sgn[u]=prev[u];break;}}}
 }
 if(count){
 Mask next;int z=eval(mode,mode==1||mode==2?&next:nullptr);
 int filter=mode==6?15:mode==7?4<<(i%2):12;
 bool reject=(z^t)&~(cur^t)&filter;
 if(mode==3){count=0;for(int j:p)count+=sgn[j/3]!=prev[j/3];}
 if(reject){copy_n(prev,48,sgn);}
 else{accepted++;cur=z;sensitive=next;}
 used+=count;}
 lost|=(cur^t)&3;any|=cur==t;
 }
 int e=eval(mode,nullptr,false,true,t);
 f<<seed<<','<<t<<','<<2-__builtin_popcount((y^t)&12)<<','<<mode<<','<<used<<','<<accepted<<','<<!(e&3)<<','<<!(e&12)<<','<<!e<<','<<!!lost<<','<<any<<','<<(e!=(cur^t))<<'\n';
 }
 }}
