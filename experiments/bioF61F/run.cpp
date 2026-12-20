#define main archived_main
#include "../bioE3/main.cpp"
#undef main
double prob(double c){return -expm1(-rate*c);}
double draw(mt19937&g){return g()/4294967296.;}
using Group=vector<int>;
vector<Group> groups(Learner&z,int k,mt19937&r){
 map<int,Group> cells;vector<Group> out;
 for(int q:valid)if(z.probe[q]>0){
 int key=k==0?q:k<=2?0:k==4?z.bestTime[q]:q/8;
 cells[key].push_back(q);}
 for(auto &[id,v]:cells){
 if(k==5||k==0){out.push_back(v);continue;}
 shuffle(v.begin(),v.end(),r);
 for(int i=0;i<int(v.size());i+=2)out.emplace_back(v.begin()+i,v.begin()+min(i+2,int(v.size())));}
 return out;
}
int main(int argc,char**argv){
 rate=.0625;method=0;
 if(argc==1){mt19937 g(693);int a=0,b=0,j=0;
 for(int i=0;i<1000000;i++){double u=draw(g);bool x=u<prob(.3),y=u<prob(1);a+=x;b+=y;j+=x&&y;}
 assert(j==a&&abs(a/1e6-prob(.3))<.001&&abs(b/1e6-prob(1))<.001);cout<<a<<" "<<b<<" "<<j<<endl;return 0;}
 int seed=atoi(argv[1]);string s=to_string(seed);
 ofstream log(s+".steps"),pairs(s+".pairs"),state(s+".weights");
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 for(int rev:{0,1}){
 string id=s+","+to_string(type)+","+to_string(rev);
 Learner a(n,base,22,F,seed);train(a,rev,seed);int A=a.check(rev);swapB();
 int first=-1;map<int,Group> v;vector<int> ids;
 for(int row=0;row<4;row++)if(a.run(row)!=(seed%2^(row/2)^(row%2))){
 first=row;a.change(-1);for(int q:valid)if(a.probe[q]>0)v[q/8].push_back(q);
 for(auto &[i,g]:v)if(g.size()>=2)ids.push_back(i);break;}
 mt19937 dg(12345+seed*100+type*2+rev);
 if(ids.size()>=2)for(int rep=0;rep<32;rep++){
 shuffle(ids.begin(),ids.end(),dg);Group q;
 for(int j=0;j<2;j++){auto&ls=v[ids[j]];shuffle(ls.begin(),ls.end(),dg);q.insert(q.end(),ls.begin(),ls.begin()+2);}
 for(int i=0;i<4;i++)for(int j=i+1;j<4;j++){
 a.flip(q[i]);a.flip(q[j]);int b=a.check(seed%2);swapB();int ab=a.check(rev);swapB();
 pairs<<id<<","<<rep<<","<<q[i]<<","<<q[j]<<","<<(i/2==j/2)<<","<<ab<<","<<b<<"\n";
 a.flip(q[j]);a.flip(q[i]);}}
 vector<Group> saved;vector<int> end1;
 for(int k=0;k<6;k++){
 Learner z=a;int bs=seed+100000;z.g.seed(bs+6666);mt19937 ord(bs+2222),rg(bs+8911);
 int err=0,zero=0,multi=0,num=0,writes=0,ng=0,step=0;double expected=0;
 for(int b=0;b<32;b++){int o[]={0,1,2,3};shuffle(o,o+4,ord);
 for(int row:o){
 bool bad=z.run(row)!=(seed%2^(row/2)^(row%2));z.change(-1);
 Group hit;int candidates=0;double mass=0;
 if(bad){err++;
 auto list=groups(z,k,rg);ng+=list.size();
 for(auto &g:list){double u=draw(z.g);
 for(int q:g){double p=prob(z.probe[q]);mass+=p;candidates++;
 if(u<p){hit.push_back(q);if(k==1)z.flip(q);}}}
 if(k!=1)for(int q:hit)z.flip(q);
 zero+=hit.empty();multi+=hit.size()>1;num+=candidates;writes+=hit.size();expected+=mass;}
 if(k==1)saved.push_back(hit);if(k==2)assert(saved.at(step)==hit);
 log<<type<<" "<<rev<<" "<<k<<" "<<step++<<" "<<row<<" "<<bad<<" "<<candidates<<" "<<setprecision(12)<<mass;
 for(int q:hit)log<<" "<<q;log<<"\n";
 }}
 int B=z.check(seed%2);swapB();int AB=z.check(rev);swapB();
 Learner replay(n,base,22,F,seed);state<<type<<" "<<rev<<" "<<k;
 for(int q:valid){if(k==1)end1.push_back(z.weight(q));if(abs(z.weight(q))==2){state<<" "<<q;replay.flip(q);}}
 state<<"\n";for(int q=0;q<M;q++)assert(z.weight(q)==replay.weight(q));
 if(k==2){int h=0;for(int q:valid)assert(z.weight(q)==end1.at(h++));}
 assert(replay.check(seed%2)==B);swapB();assert(replay.check(rev)==AB);swapB();
 cout<<id<<","<<k<<","<<A<<","<<AB<<","<<B<<","<<writes<<","<<expected<<","<<num<<","<<ng<<","<<err<<","<<zero<<","<<multi<<","<<first<<","<<ids.size()<<endl;
 }swapB();
 }}}
