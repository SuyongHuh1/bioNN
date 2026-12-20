#include "engine.h"
using Flags=array<int,M>;
int score(Net&n,Net&orig,bool improve){
 int total=0;
 for(int i=0;i<N;i++){
 auto e=n.e[i];int mat[8][8]={};
 for(int k=0;k<8;k++)for(int j=0;j<k;j++)if(n.sign[e[k].j]==n.sign[e[j].j])
 for(auto a:orig.e[e[k].j])for(auto b:orig.e[e[j].j])mat[k][j]+=a.j==b.j&&a.d==b.d;
 auto val=[&](){int c=0;for(int k=0;k<8;k++)for(int j=0;j<k;j++)if(e[k].d==e[j].d)c+=mat[k][j];return c;};
 int now=val();
 if(improve)for(;;){
 int was=now;
 for(int k=0;k<8;k++)for(int j=0;j<k;j++)if(n.sign[e[k].j]==n.sign[e[j].j]){
 swap(e[k].d,e[j].d);int v=val();if(v>now)now=v;else swap(e[k].d,e[j].d);}
 if(now==was)break;}
 total+=now;}
 return total;
}
struct Trial{W wa,wb;vector<int> edits;int arm;};
int main(int argc,char**argv){
 int seed=atoi(argv[1]);rate=.0625;method=0;string file=to_string(seed);
 ofstream edits(file+".writes"),obs(file+".probes"),masks(file+".masks");
 for(int type:{0,5}){
 Net orig(seed,N,16);wire(orig,seed,type);assert(ports(orig,seed,4));setup(orig);
 Net shuffled=orig;
 mt19937 rng(seed*100+type);
 for(int i=0;i<N;i++)for(int sg:{1,-1}){
 vector<int> ds;for(auto e:orig.e[i])if(orig.sign[e.j]==sg)ds.push_back(e.d);shuffle(ds.begin(),ds.end(),rng);
 for(auto &e:shuffled.e[i])if(orig.sign[e.j]==sg){e.d=ds.back();ds.pop_back();}}
 Net aligned=shuffled;int pre=score(shuffled,orig,false);assert(score(aligned,orig,true)>=pre);
 Net* net[]={&orig,&aligned,&shuffled};
 vector<int> cells;for(int q:valid)if(!(q%8))cells.push_back(q/8);int size=cells.size()/4;
 Flags random{},region{},scattered{};vector<int> pool=valid;shuffle(pool.begin(),pool.end(),rng);
 for(int j=0;j<8*size;j++)random[pool[j]]=1;
 int st=rng()%cells.size();for(int j=0;j<size;j++)for(int k=0;k<8;k++)region[8*cells[(st+j)%cells.size()]+k]=1;
 shuffle(cells.begin(),cells.end(),rng);for(int j=0;j<size;j++)for(int k=0;k<8;k++)scattered[8*cells[j]+k]=1;
 for(auto ptr:{&random,&region,&scattered}){assert(accumulate(ptr->begin(),ptr->end(),0)==8*size);masks<<type;for(int q:valid)if((*ptr)[q])masks<<" "<<q;masks<<endl;}
 vector<Sim> bases;int alignment[3];
 for(int j=0;j<3;j++){auto &n=*net[j];
 for(int i=0;i<N;i++){int h[2][4]={};for(int k=0;k<8;k++){auto a=n.e[i][k],b=orig.e[i][k];assert(a.j==b.j);int u=n.sign[a.j]>0;h[u][a.d]++;h[u][b.d]--;}
 for(auto &v:h)for(int z:v)assert(!z);}
 alignment[j]=score(n,n,false);bases.emplace_back(n);bases.back().tune(n,seed);}
 for(int rev:{0,1}){
 target=(rev?9:6)+16*(seed%2?9:6);vector<Trial> trials;int cap=INT_MAX;
 Flags common{};for(int q:valid)common[q]=1;
 vector<string> lines;
 for(int arm=0;arm<9;arm++){
 int j=arm<5?0:1+(arm-5)%2;
 auto&n=*net[j];auto&base=bases[j];prepare(n,base,seed);
 Flags flag{};if(arm==1||arm==2)flag=random;if(arm==3||arm>=7)flag=region;if(arm==4)flag=scattered;
 W init=extract(base);int pred=fast(n,init);long fire=0;set<int> states;int mix=0;
 for(int t=3;t<25;t++)for(int i=0;i<N;i++)fire+=__builtin_popcountll(x[t][i]);
 for(int r=0;r<8;r++){int code=0;for(int l=0;l<8;l++){int v=0;for(int t=17;t<25;t++)v+=x[t][n.idx[l]]>>(8*r)&1;code=code*9+v;}states.insert(code);}
 for(int t=17;t<25;t++)for(int i:n.idx)for(int r:{0,4}){
 auto bit=[&](int k){return int(x[t][i]>>(8*(r+k))&1);};mix+=abs(bit(0)-bit(1)-bit(2)+bit(3));}
 Learner z(n,base,22,F,seed);W best=init;int bestval=-1;
 mt19937 query(seed*100+type+876543);
 int pct[]={5,20,50,80};obs<<type<<" "<<rev<<" "<<arm;
 for(int b=0;b<256;b++){W w=init;for(int q:valid)if(int(query()%100)<pct[b%4]&&(!flag[q]||arm==2))w[q]*=2;
 int val=pc(255^target^fast(n,w));obs<<" "<<val;if(val>bestval){best=w;bestval=val;}}
 obs<<endl;assert(pc(255^target^verify(z,best))==bestval);
 for(int q=0;q<M;q++)z.weight(q)=init[q];
 auto learn=[&](int label,int sd){
 vector<int> history;z.g.seed(sd+6666);mt19937 ord(sd+2222);
 edits<<type<<" "<<rev<<" "<<arm<<" "<<(sd!=seed);
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int a:o){bool bad=z.run(a)!=(label^(a/2)^(a%2));z.change(-1);edits<<" |";
 if(bad)for(int q:valid)if(z.probe[q]>0){
 double p=-expm1(-rate*z.probe[q]);if(flag[q])p*=arm==2?.1:0;
 if(double(z.g())/4294967296.<p){z.flip(q);history.push_back(q);edits<<" "<<q;}}}}
 edits<<endl;return history;};
 auto ha=learn(rev,seed);W wa=extract(z.s);int A=z.check(rev);
 int ma=255^target^verify(z,wa);assert((ma&15)==A);
 for(int q:valid){auto e=n.e[q/8][q%8];bool on=false;for(int t=e.d;t<22;t++)on|=(x[t+3-e.d][e.j]&0x01010101ULL)!=0;common[q]&=on;}
 swapB(n);auto hb=learn(seed%2,seed+100000);int B=z.check(seed%2);swapB(n);int AB=z.check(rev);
 W wb=extract(z.s);assert((255^target^verify(z,wb))==AB+16*B);
 int distinct=0,altered=0,remain=0;
 for(int q:valid){distinct+=wa[q]!=wb[q];altered+=wa[q]!=init[q];remain+=wa[q]!=init[q]&&wa[q]==wb[q];if(flag[q]&&arm!=2)assert(wa[q]==init[q]&&wb[q]==init[q]);}
 cap=min(cap,int(hb.size()));trials.push_back({wa,wb,hb,arm});
 ostringstream l;l<<seed<<","<<type<<","<<rev<<","<<arm<<","<<valid.size()<<","<<8*size<<","<<alignment[j]<<","<<fire<<","<<states.size()<<","<<mix<<","<<pred<<","<<bestval<<","<<A<<","<<AB<<","<<B<<","<<ha.size()<<","<<hb.size()<<","<<distinct<<","<<altered<<","<<remain;lines.push_back(l.str());
 }
 vector<int> active;for(int q:valid)if(common[q])active.push_back(q);
 for(auto &tr:trials){
 int arm=tr.arm,j=arm<5?0:1+(arm-5)%2;auto &n=*net[j];prepare(n,bases[j],seed);Learner z(n,bases[j],22,F,seed);
 auto toggle=[&](W&w,int q){w[q]=3*n.sign[n.e[q/8][q%8].j]-w[q];};
 W w=tr.wa;for(int i=0;i<cap;i++)toggle(w,tr.edits[i]);
 int limited=255^target^verify(z,w);
 auto a=active;mt19937 pr(seed*100+type*2+rev+92877);int before=fast(n,tr.wa)&15;int delta=0,lost=0;
 if(a.size()>=16)for(int r=0;r<16;r++){shuffle(a.begin(),a.end(),pr);w=tr.wa;for(int i=0;i<16;i++)toggle(w,a[i]);
 int after=fast(n,w)&15;delta+=pc(before^after);lost+=pc((before^after)&~(before^target));}
 else delta=lost=-1;
 cout<<lines[arm]<<","<<cap<<","<<limited<<","<<a.size()<<","<<delta<<","<<lost<<endl;
 }
 }}}
