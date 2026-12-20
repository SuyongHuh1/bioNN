#include "common.h"
int recordMode; int seen[48],out[48],capt[48],ans[48];
int test(int word,bool save=false,bool late=false,int target=0){
 Net n;for(auto &a:n.states)for(int j=0;j<8;j++)a[j]=word>>j&1;
 Reader r;int h[6],bad=0;
 if(save){fill_n(capt,48,0);fill_n(ans,48,0);}
 for(int k=1;k<=(late||(save&&recordMode==5)?172:54);k++){
 int *prev=n.now().data();
 if(k>=25)fill_n(prev,8,0);for(int j=0;j<8;j++)assert(prev[j]==(k<=24?(word>>j&1):0));
 n.k++;int *next=n.now().data();
 for(int i=0;i<48;i++){
 auto &a=id[1][i];int p=prev[a[0]]+2*prev[a[1]]+4*prev[a[2]]+8*prev[a[3]];
 int m=1<<p;
 int y=(seen[i]&m)?!!(out[i]&m):__builtin_popcount(p^sgn[i])>=2;
 next[12+i]=y;
 if(save&&(recordMode!=3||k<=24)&&(recordMode!=4||k>24)){capt[i]|=m;if(y)ans[i]|=m;}
 }
 if(k>=49&&k<=54)h[k-49]=next[readout];
 if(k>=145){int y=r.push(next[readout]);if(k>=153)bad|=y^target;}
 }
 return late?!bad:vote(h);
}
int main(int argc,char**argv){
 ofstream f("extra"+string(argv[1])+".csv");
 f<<"seed,mode,n,learned,full,stableLearned,late,all,occupancy,successFirst,checks\n";
 for(int seed=12600+atoi(argv[1]);seed<12840;seed+=8)for(int mode=0;mode<6;mode++){
 recordMode=mode;init(seed);mt19937 g(seed*41);int word[256];iota(word,word+256,0);shuffle(word,word+256,g);
 int labels[16];for(int i=0;i<16;i++)labels[i]=i%2;shuffle(labels,labels+16,g);fill_n(seen,48,0);fill_n(out,48,0);
 int hit[16]={};int learned=0,first=0,checks=0;
 for(int q=0;q<16;q++){
 int target=labels[q];
 mt19937 gen(seed*100+q);
 for(int a=0;a<128;a++){
 checks++;
 if(test(word[q],true)==target){
 hit[q]=1;first+=!a;learned++;
 if(mode==1||mode>=3)for(int i=0;i<48;i++){seen[i]|=capt[i];out[i]|=ans[i];}
 if(mode==2)for(int i=0;i<48;i++){
 int k=__builtin_popcount(capt[i]&~seen[i]);int p[16];iota(p,p+16,0);shuffle(p,p+16,g);
 for(int j:p)if(k&&!(seen[i]>>j&1)){seen[i]|=1<<j;out[i]|=(__builtin_popcount(j^sgn[i])>=2)<<j;k--;}
 }
 break;}
 if(a<127){
 int p[4];for(int i=0;i<4;i++){do{p[i]=gen()%144;}while(find(p,p+i,p[i])!=p+i);sgn[p[i]/3]^=1<<(p[i]%3);}
 }
 }
 int n=q+1;
 if(n==2||n==4||n==8||n==16){
 int right=0,occ=0,kept=0;for(int j=0;j<n;j++){int ok=test(word[j],false,true,labels[j]);right+=ok;kept+=hit[j]*ok;}
 for(int i:seen)occ+=__builtin_popcount(i);
 f<<seed<<','<<mode<<','<<n<<','<<learned<<','<<(learned==n)<<','<<kept<<','<<right<<','<<(right==n)<<','<<occ/768.<<','<<first<<','<<checks<<'\n';
 }
 }
 }}
