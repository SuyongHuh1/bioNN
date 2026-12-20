#include "common.h"
int mode,marks[48],answ[48],tab[48],val[48],cacheY[48],cacheK[48],hits,adds,merges,drops;
struct Rule{int mask,word,y;};
vector<Rule> rules[48];
int pat[4]={0xaaaa,0xcccc,0xf0f0,0xff00};
int gate(int a,int b,int c=0,int d=0){return fire(a,b,c,d);}
int match(Rule r,int p){return (p&r.mask)==r.word;}
int truth(int s){return gate(pat[0]^(-(s&1)&65535),pat[1]^(-(s>>1&1)&65535),pat[2]^(-(s>>2&1)&65535),pat[3]^(-(s>>3&1)&65535));}
struct Wire{int v,d;};
int countG,maxD;
Wire cell(Wire a,Wire b,Wire c={0,0},Wire d={0,0}){
 countG++;return {gate(a.v,b.v,c.v,d.v),1+max({a.d,b.d,c.d,d.d})};}
Wire inv(Wire x){return {65535^x.v,x.d};}
Wire one{65535,0};
Wire combine(vector<Wire> v){
 if(v.empty())return {0,0};
 while(v.size()>1){
 vector<Wire>w;
 for(int j=0;j<v.size();j+=3){
 if(j+1==v.size())w.push_back(v[j]);
 else w.push_back(cell(v[j],v[j+1],j+2<v.size()?v[j+2]:Wire{0,0},one));}
 v=w;}
 return v[0];}
// each bit is one of the 16 possible local inputs
Wire circuit(int i,Wire base){
 vector<Wire> side[2];
 for(auto r:rules[i]){
 Wire x[4];int n=0;
 for(int j=0;j<4;j++)if(r.mask>>j&1)x[n++]={pat[j]^((r.word>>j&1)?0:65535),0};
 Wire m=one;
 if(n==1)m=x[0];
 if(n==2)m=cell(x[0],x[1]);
 if(n>=3)m=inv(cell(inv(x[0]),inv(x[1]),inv(x[2]),one));
 if(n==4)m=cell(m,x[3]);
 side[r.y].push_back(m);}
 if(side[0].size())base=cell(base,inv(combine(side[0])));
 if(side[1].size())base=cell(base,combine(side[1]),one);
 return base;
}
void compileCell(int i){
 int k=0,y=0;
 for(int p=0;p<16;p++)for(auto r:rules[i])if(match(r,p)){assert(!((k>>p)&1)||((y>>p)&1)==r.y);k|=1<<p;y|=r.y<<p;}
 cacheK[i]=k;cacheY[i]=y;
 assert(circuit(i,{0,1}).v==y&&circuit(i,one).v==(y|(~k&65535)));
}
void writeCell(int i){
 auto &v=rules[i];int cap=mode==4?4:mode==5?8:16;
 for(int p=0;p<16;p++)if(marks[i]>>p&1){
 int y=answ[i]>>p&1;
 if(mode==0){tab[i]|=1<<p;val[i]|=y<<p;continue;}
 bool known=false;
 for(auto r:v)if(match(r,p)){assert(r.y==y);known=true;break;}
 if(known){hits++;continue;}
 Rule r={15,p,y};
 if(mode==3){
 int m=0;
 for(int j=0;j<4&&__builtin_popcount(m)<(y?2:3);j++)if(((sgn[i]^p)>>j&1)==y)m|=1<<j;
 assert(__builtin_popcount(m)==(y?2:3));
 bool ok=true;for(auto a:v)if(a.y!=y&&!((a.word^p)&a.mask&m))ok=false;
 if(ok)r={m,p&m,y};
 }
 if(mode==2||mode==4||mode==5){
 bool found=true;while(found){found=false;
 for(int j=0;j<v.size();j++){auto a=v[j];int diff=a.word^r.word;
 if(a.y==r.y&&a.mask==r.mask&&__builtin_popcount(diff)==1){
 r.mask^=diff;r.word&=r.mask;v.erase(v.begin()+j);merges++;found=true;break;}}}}
 if(v.size()<cap){v.push_back(r);adds++;}else drops++;
 }
 if(mode==0){cacheK[i]=tab[i];cacheY[i]=val[i];}
 else compileCell(i);
}
int test(int word,bool late=false,int target=0){
 Net n;for(auto &a:n.states)for(int j=0;j<8;j++)a[j]=word>>j&1;
 Reader r;int h[6],bad=0,fun[48];
 for(int i=0;i<48;i++){
 marks[i]=answ[i]=0;int b=truth(sgn[i]);fun[i]=(b&~cacheK[i])|cacheY[i];
 if(late&&mode!=0)assert(circuit(i,{b,1}).v==fun[i]);}
 for(int k=1;k<=(late?172:54);k++){
 int *prev=n.now().data();if(k>=25)fill_n(prev,8,0);for(int j=0;j<8;j++)assert(prev[j]==(k<=24?(word>>j&1):0));
 n.k++;int *next=n.now().data();
 for(int i=0;i<48;i++){
 auto &a=id[1][i];int p=prev[a[0]]+2*prev[a[1]]+4*prev[a[2]]+8*prev[a[3]];
 int y=fun[i]>>p&1;
 if(late&&mode!=0){
 int z=__builtin_popcount(p^sgn[i])>=2;
 for(auto b:rules[i])if(match(b,p)){z=b.y;break;}
 assert(z==y);}
 next[12+i]=y;
 if(!late&&k>24){marks[i]|=1<<p;answ[i]|=y<<p;}}
 if(k>=49&&k<=54)h[k-49]=next[readout];
 if(k>=145){int y=r.push(next[readout]);if(k>=153)bad|=y^target;}
 }
 return late?!bad:vote(h);}
int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("x"+to_string(part)+".csv");
 f<<"seed,mode,n,learned,kept,right,full,checks,rules,occupied,gates,depth,hits,adds,merges,drops\n";
 for(int seed=13000+part;seed<13240;seed+=8){
 int gold[32][48]={},resp[32][48]={};
 for(mode=0;mode<=6;mode++){
 init(seed);mt19937 g(seed*41);int word[256];iota(word,word+256,0);shuffle(word,word+256,g);
 int labels[32];for(int i=0;i<32;i++)labels[i]=i%2;for(int i:{0,16})shuffle(labels+i,labels+i+16,g);
 for(int i=0;i<48;i++){rules[i].clear();cacheK[i]=cacheY[i]=tab[i]=val[i]=0;}
 hits=adds=drops=merges=0;
 int hit[32]={},learned=0,checks=0;
 for(int q=0;q<32;q++){
 int target=labels[q];mt19937 gen(seed*100+q);
 for(int a=0;a<128;a++){
 checks++;
 if(test(word[q])==target){hit[q]=1;learned++;
 if(mode!=6)for(int i=0;i<48;i++)writeCell(i);
 break;}
 if(a<127){int p[4];for(int i=0;i<4;i++){do{p[i]=gen()%144;}while(find(p,p+i,p[i])!=p+i);sgn[p[i]/3]^=1<<(p[i]%3);}}
 }
 for(int i=0;i<48;i++){
 if(mode==0){gold[q][i]=cacheK[i];resp[q][i]=cacheY[i];}
 if(mode==1||mode==2)assert(cacheK[i]==gold[q][i]&&cacheY[i]==resp[q][i]);}
 int n=q+1;if(n==4||n==8||n==16||n==32){
 int right=0,kept=0,occ=0,nr=0;
 for(int j=0;j<n;j++){int ok=test(word[j],true,labels[j]);right+=ok;kept+=hit[j]*ok;}
 countG=maxD=0;
 for(int i=0;i<48;i++){occ+=__builtin_popcount(cacheK[i]);nr+=rules[i].size();maxD=max(maxD,circuit(i,{truth(sgn[i]),1}).d);}
 f<<seed<<','<<mode<<','<<n<<','<<learned<<','<<kept<<','<<right<<','<<(right==n)<<','<<checks<<','<<nr<<','<<occ<<','<<countG<<','<<maxD<<','<<hits<<','<<adds<<','<<merges<<','<<drops<<'\n';
 }
 }
 }}}
