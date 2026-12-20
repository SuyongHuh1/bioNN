#include "common.h"
using U=uint32_t;
U inputs[8],target;
int probed;
struct Response{U early,late,unstable,sensitive;};
Response eval(int j,int len){
 U a[2][60]={};copy_n(inputs,8,a[0]);copy_n(inputs,8,a[1]);
 U buf[6]={},early=0,late=0,unst=0,sens=0;
 for(int k=1;k<=len;k++){
 U *old=a[1-k%2],*next=a[k%2];
 if(k==25)for(auto &q:a)fill_n(q,8,0);
 tick(old,next,1,sgn,~U(0));
 if(j>=0&&k<=54){
 int i=j/3;sgn[i]^=1<<(j%3);
 auto v=[&](int b){U u=old[id[1][i][b]];return sgn[i]>>b&1?~u:u;};
 sens|=next[12+i]^fire(v(0),v(1),v(2),v(3));sgn[i]^=1<<(j%3);}
 buf[k%6]=next[readout];
 if(k==54||k>=150){
 U one=0,two=0,three=0,four=0;
 for(U x:buf){four|=three&x;three|=two&x;two|=one&x;one|=x;}
 if(k==54)early=four;else if(k==150)late=four;else unst|=late^four;}
 }
 return {early,late,unst,sens};}
void flip(int j){sgn[j/3]^=1<<(j%3);}
int pc(U x){return __builtin_popcount(x);}
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream d("d"+to_string(part)+".csv"),f("f"+to_string(part)+".csv");
 d<<"seed,layer,sensitive,changed,stableFlip,total\n";
 f<<"seed,n,mode,seen,ever,right,stable,edits,errors\n";
 for(int seed=17000+part;seed<17240;seed+=8){
 init(seed);int orig[48];copy_n(sgn,48,orig);mt19937 g(seed*41);
 int word[256];iota(word,word+256,0);shuffle(word,word+256,g);
 fill_n(inputs,8,0);for(int j=0;j<32;j++)for(int i=0;i<8;i++)inputs[i]|=U(word[j]>>i&1)<<j;
 target=0;for(int k=0;k<8;k++){int p[]={0,0,1,1};shuffle(p,p+4,g);for(int j=0;j<4;j++)target|=U(p[j])<<(4*k+j);}
 auto ref=eval(-1,169);
 for(int l=0;l<4;l++){
 int ns=0,nc=0,nf=0;
 for(int j=l*36;j<(l+1)*36;j++){
 U s=eval(j,54).sensitive;flip(j);auto z=eval(-1,169);flip(j);assert(!((z.early^ref.early)&~s));
 ns+=pc(s);nc+=pc(z.early^ref.early);nf+=pc((z.late^ref.late)&~(z.unstable|ref.unstable));}
 d<<seed<<','<<l<<','<<ns<<','<<nc<<','<<nf<<",1152\n";}
 for(int n:{32,4,16})for(int mode=0;mode<4;mode++){
 copy_n(orig,48,sgn);mt19937 rng(seed*123+n);int checks=0,edits=0,errors=0;
 U ever=0,mask=n==32?~0u:(1u<<n)-1;
 for(int k=0;k<(n==32?4096:2048);k++){
 int row=n==32?k/128:rng()%n;U bit=1u<<row;
 int j=rng()%144;
 auto z=eval(j,54);checks++;
 bool wrong=(z.early^target)&bit;
 if(!wrong){ever|=bit;if(n==32)k=(row+1)*128-1;}
 else{errors++;
 bool change=mode==0||(mode==1&&(z.sensitive&bit))||(mode==2&&(z.sensitive&(1u<<((row+1)%n))))||(mode==3&&((z.sensitive&bit)!=0));
 if(change&&(n!=32||k%128!=127)){
 flip(j);edits++;
 if(mode==3&&((eval(-1,54).early^target)&bit))flip(j);
 }}
 if(n!=32&&(k+1==128||k+1==512||k+1==2048)||n==32&&k==4095){
 auto r=eval(-1,169);U ok=mask&~(target^r.late)&~r.unstable;
 f<<seed<<','<<n<<','<<mode<<','<<checks<<','<<pc(ever)<<','<<pc(ok)<<','<<pc(mask&~r.unstable)<<','<<edits<<','<<errors<<'\n';}
 }
 }}
}
