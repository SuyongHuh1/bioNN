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
 if(!late){marks[i]|=1<<p;answ[i]|=y<<p;}}
 if(k>=49&&k<=54)h[k-49]=next[readout];
 if(k>=145){int y=r.push(next[readout]);if(k>=153)bad|=y^target;}
 }
 return late?!bad:vote(h);}

// Overapproximate all possible 3 mutable signs/cell, independent across ticks.
// Bit 0: zero possible, bit 1: one possible. A singleton opposite target proves impossibility.
bool impossible(int word,int target){
 int u[2][60]={},lo=0,hi=0;
 fill_n(u[0],60,1);
 for(int k=1;k<=54;k++){
 int *old=u[(k-1)%2],*next=u[k%2];
 for(int j=0;j<8;j++)old[j]=1<<((k<=24)?(word>>j&1):0);
 for(int i=0;i<48;i++){
 int res=0;
 for(int p=0;p<16&&res!=3;p++){
 bool ok=true;for(int j=0;j<4;j++)if(!(old[id[1][i][j]]&(1<<(p>>j&1)))){ok=false;break;}
 if(ok)res|=(cacheK[i]>>p&1)?(1<<(cacheY[i]>>p&1)):3;
 }
 assert(res);next[12+i]=res;}
 if(k>=49){lo+=next[readout]==2;hi+=!!(next[readout]&2);}
 }
 return target?hi<4:lo>=4;
}
using U=uint64_t;
U seen[48][16][2],reach[48][16][2],avail[48],typeMask[5][48];
int fun[48],oldp[48][16],seenP[48][16];
struct Edit{int i,p,j,v;};
inline int pattern(int *u,int i){auto &a=id[1][i];return u[a[0]]|u[a[1]]<<1|u[a[2]]<<2|u[a[3]]<<3;}
inline int source(int i,int j){return j<12?12+i/12*12+j:j<24?i/12*12+j-12:j<28?id[1][i][j-24]:48+j-28;}
inline int value(int* u,int* lag,int i,int j){return (j>=24&&j<28?lag:u)[source(i,j)];}
void masks(){
 for(int i=0;i<48;i++){
 U own=1ull<<(i%12),peers=4095^own,vert=(i<12?255ull:4095ull)<<12;
 U m[]={own,peers,vert,15ull<<24,i<36?4095ull<<28:0};
 avail[i]=0;
 for(int j=0;j<5;j++){typeMask[j][i]=m[j];avail[i]|=m[j];}
 avail[i]=own;fun[i]=(truth(sgn[i])&~cacheK[i])|cacheY[i];
 }}
// returns training and late success as bits 0 and 1
vector<Edit> exceptions,trial;
int found[48],baseval[48];int calls=0,usedBranch=0;
int probe(int word,int target,Edit e,int track=0){
 if(track==1){fill_n(found,48,0);fill_n(baseval,48,0);}int a[3][60]={},s=0,win=0;bool ok=true;
 for(int k=1;k<=((track==2||track==3)?54:172);k++){
 int *u=a[(k-1)%3],*lag=a[(k+1)%3],*next=a[k%3];
 for(int j=0;j<8;j++)u[j]=k<=24?(word>>j&1):0;
 for(int i=0;i<48;i++){
 int p=pattern(u,i);next[12+i]=(fun[i]>>p)&1;
 if(track==1||track==2){
 U vals=0;for(U b=avail[i];b;b&=b-1){int j=__builtin_ctzll(b);vals|=U(value(u,lag,i,j))<<j;}
 auto &r=track==1?seen:reach;
 r[i][p][1]|=vals;r[i][p][0]|=avail[i]^vals;
 if(track==1){found[i]|=1<<p;baseval[i]|=next[12+i]<<p;}
 else if(cacheK[i]>>p&1)oldp[i][p]=1;
 }}
 if(e.i>=0&&pattern(u,e.i)==e.p&&(e.j<0||value(u,lag,e.i,e.j)==e.v))next[12+e.i]^=1;
 for(auto b:trial)if(pattern(u,b.i)==b.p&&value(u,lag,b.i,b.j)==b.v)next[12+b.i]=1-(fun[b.i]>>b.p&1);
 for(auto b:exceptions)if(pattern(u,b.i)==b.p&&value(u,lag,b.i,b.j)==b.v){next[12+b.i]=1-(fun[b.i]>>b.p&1);if(track==1)usedBranch=1;}
 win=((win<<1)|next[readout])&63;
 if(k==54){s=(__builtin_popcount(win)>=4)==target;if(!s&&!track)return 0;}
 if(k>=150&&k<=169&&((__builtin_popcount(win)>=4)!=target)){ok=false;if(!track)return s;}
 }
 return s+2*ok;}

int main(int argc,char**argv){
 int part=atoi(argv[1]);ofstream f("local"+to_string(part)+".csv");
 f<<"seed,mode,n,learned,late,retained,branches,probes,reuse\n";
 for(int seed=15600+part;seed<15840;seed+=8)for(int mode=1;mode<6;mode++){
 init(seed);mt19937 g(seed*41);int word[256];iota(word,word+256,0);shuffle(word,word+256,g);
 int labels[32];for(int i=0;i<32;i++)labels[i]=i%2;for(int i:{0,16})shuffle(labels+i,labels+i+16,g);
 exceptions.clear();memset(seen,0,sizeof seen);fill_n(cacheK,48,0);fill_n(cacheY,48,0);
 Edit none{-1,0,0,0};int acq[32]={},learned=0,probes=0,reuse=0;
 for(int q=0;q<32;q++){
 int t=labels[q],w=word[q];mt19937 gen(seed*100+q);
 auto mutate=[&](){int p[4];for(int i=0;i<4;i++){do{p[i]=gen()%144;}while(find(p,p+i,p[i])!=p+i);sgn[p[i]/3]^=1<<(p[i]%3);}};
 auto check=[&](Edit e){probes++;return probe(w,t,e,3)&1;};
 masks();bool hit=check(none),added=false;
 for(int a=1;a<128&&!hit;a++){mutate();masks();hit=check(none);}
 if(!hit&&mode==1){
 int temp[48];copy_n(sgn,48,temp);
 for(int j=0;j<16&&!hit;j++){mutate();masks();hit=check(none);}
 if(!hit){copy_n(temp,48,sgn);masks();}
 }
 if(!hit&&mode>=2){
 memset(reach,0,sizeof reach);memset(oldp,0,sizeof oldp);probe(w,t,none,2);vector<Edit> choices, per[48];
 for(int i=0;i<48;i++)for(int p=0;p<16;p++)if(oldp[i][p])
 for(int v=0;v<2;v++)for(U b=reach[i][p][v]&~seen[i][p][v];b;b&=b-1){
 int j=__builtin_ctzll(b);if(mode==2)choices.push_back({i,p,j,v});else per[i].push_back({i,p,j,v});}

 if(mode==2){
 shuffle(choices.begin(),choices.end(),gen);
 for(int j=0;j<min(16,(int)choices.size());j++)if(check(choices[j])){exceptions.push_back(choices[j]);hit=added=true;break;}
 }else{
 // independent local sampling: one eligible pattern per proposing cell, no global ranking
 
 int denom=mode==3?48:mode==4?12:4;
 for(int j=0;j<16&&!hit;j++){
 for(int i=0;i<48;i++)if(!per[i].empty()&&gen()%denom==0)trial.push_back(per[i][gen()%per[i].size()]);
 if(check(none)){exceptions.insert(exceptions.end(),trial.begin(),trial.end());hit=added=true;}
 trial.clear();
 }
 }
 }
 if(hit){
 learned++;acq[q]=1;usedBranch=0;
 assert(probe(w,t,none,1)&1);reuse+=usedBranch&&!added;
 for(int i=0;i<48;i++){cacheY[i]|=baseval[i]&~cacheK[i];cacheK[i]|=found[i];}
 }
 if(q==15||q==31){
 masks();int late=0,kept=0;
 for(int j=0;j<=q;j++){int z=probe(word[j],labels[j],none,4);if(acq[j])assert(z&1);late+=z==3;kept+=acq[j]&&(z==3);}
 f<<seed<<','<<mode<<','<<q+1<<','<<learned<<','<<late<<','<<kept<<','<<exceptions.size()<<','<<probes<<','<<reuse<<'\n';
 }
 }
 }}
