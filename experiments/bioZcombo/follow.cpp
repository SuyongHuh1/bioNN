#include "common.h"
using U=uint32_t;
int address[48],expanded[48];int gain[48], rankC[48],thresholdTable[3][16][2][16];
U known[48],saved[48],mark[48],answ[48],fun[48];
void setup(){
 for(int g=-1;g<=1;g++)for(int s=0;s<16;s++)for(int h=0;h<2;h++)for(int p=0;p<16;p++)thresholdTable[g+1][s][h][p]=__builtin_popcount(s^p)+g*h>=2;
}
void network(int seed){
 init(seed);mt19937 r(seed+303000);
 for(int l=0;l<4;l++){auto a=rankC+12*l;iota(a,a+12,0);shuffle(a,a+12,r);}
}
void config(int variant,int subset=15){
 for(int i=0;i<48;i++){
 int l=i/12;
 int g=variant==1?1:variant==2?-1:variant==3?1-2*(l%2):variant==4?2*(l%2)-1:0;
 if(variant>=5)g=(variant-5)%4==l?(variant<9?1:-1):0;
 else if(rankC[i]>=3||!(subset>>l&1))g=0;
 gain[i]=g;
 }}
U lut[3][16];
void update(int i){
 fun[i]=(lut[1+gain[i]][sgn[i]]&~known[i])|saved[i];}
int sim(int w,int t,int store,bool record,bool late){
 int u[2][60]={},win=0,early=-1;bool good=true;
 if(record){fill_n(mark,48,0);fill_n(answ,48,0);}
 for(int k=1;k<=(record||late?172:54);k++){
 int *a=u[1-k%2],*b=u[k%2];
 for(int j=0;j<8;j++)a[j]=k<=24?(w>>j&1):0;
 for(int i=0;i<48;i++){
 auto &v=id[1][i];int p=a[v[0]]+2*a[v[1]]+4*a[v[2]]+8*a[v[3]],h=a[address[i]];
 int j=p+16*h,z=fun[i]>>j&1;b[12+i]=z;
 if(record){
 if(!expanded[i]){
 for(int r=0;r<2;r++){int idx=p+16*r;mark[i]|=1u<<idx;answ[i]|=((fun[i]>>idx)&1u)<<idx;}}
 else{mark[i]|=1u<<j;answ[i]|=U(z)<<j;}
 }}
 win=(win*2+b[readout])&63;bool right=(__builtin_popcount(win)>=4)==t;
 if(k==54)early=right;
 if(k>=150&&k<=169&&!right)good=false;
 }
 return late?good:early;}
void train(int seed,ofstream &f){
 network(seed);mt19937 g(seed*41);int word[256];iota(word,word+256,0);shuffle(word,word+256,g);
 int labels[32];for(int i=0;i<32;i++)labels[i]=i%2;for(int i:{0,16})shuffle(labels+i,labels+i+16,g);
 int orig[48];copy_n(sgn,48,orig);
 for(int store=1;store<=2;store++)for(int v=(store==1?0:15);v<=20;v++){
 config(0);for(int i=0;i<48;i++){
  int l=i/12;
  expanded[i]=(v==20)||(v>=16? l==v-16:((v>>l&1)&&rankC[i]<3));
  address[i]=12+i+(store==2&&expanded[i]? (i%12==11?-11:1):0);
 }copy_n(orig,48,sgn);fill_n(known,48,0);fill_n(saved,48,0);for(int i=0;i<48;i++)update(i);
 int hit[32]={},learned=0,checks=0;
 for(int q=0;q<32;q++){
 int target=labels[q];mt19937 gen(seed*100+q);
 for(int a=0;a<128;a++){
 checks++;
 if(sim(word[q],target,store,false,false)){
 hit[q]=1;learned++;
 if(store){
 assert(sim(word[q],target,store,true,false));
 for(int i=0;i<48;i++){known[i]|=mark[i];saved[i]|=answ[i];update(i);}}
 break;}
 if(a<127){int p[4];for(int i=0;i<4;i++){do{p[i]=gen()%144;}while(find(p,p+i,p[i])!=p+i);int j=p[i]/3;sgn[j]^=1<<(p[i]%3);update(j);}}
 }
 int n=q+1;
 if(n==16||n==32){
 int right=0,kept=0;for(int j=0;j<n;j++){int ok=sim(word[j],labels[j],store,false,true);right+=ok;kept+=hit[j]*ok;}
 f<<seed<<','<<store<<','<<v<<','<<n<<','<<learned<<','<<kept<<','<<right<<','<<checks<<'\n';}
 }
 }}
int main(int argc,char**argv){
 setup();for(int g=0;g<3;g++)for(int s=0;s<16;s++)for(int p=0;p<32;p++)lut[g][s]|=U(thresholdTable[g][s][p/16][p%16])<<p;
 int b=atoi(argv[1]);ofstream f("follow"+to_string(b)+".csv");f<<"seed,store,v,n,learned,kept,right,checks\n";
 for(int seed=16500+b;seed<16740;seed+=8)train(seed,f);return 0;}
