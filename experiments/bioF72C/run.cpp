#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
int main(int argc,char**argv){
 cout<<setprecision(15);

 int seed=atoi(argv[1]);method=0;rate=.0625;
 for(int type:{0,5}){
 Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
 Sim base(n);base.tune(n,seed);
 int alt[2][8];mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,alt[t]);do{shuffle(alt[t],alt[t]+8,gen);}while(inner_product(a,a+8,alt[t],0)!=2);}
 auto swapB=[&](){for(int t=0;t<2;t++)for(int j=0;j<8;j++)swap(alt[t][j],n.pat[t][0][j]);};
 auto order=[](int s){vector<int> v;mt19937 g(s+2222);
 for(int j=0;j<32;j++){int o[]={0,1,2,3};shuffle(o,o+4,g);v.insert(v.end(),o,o+4);}return v;};
 for(int rev:{0,1}){
 region(n,0);Learner a(n,base,22,F,seed);
 for(int r:order(seed)){bool good=a.run(r)==(rev^(r/2)^(r%2));if(!good){a.change(-1);a.propose(false,0);}}
 int A=a.check(rev),bs=seed+100000;bool elig=__builtin_popcount(A)>=3;
 swapB();int B=a.check(seed%2);Learner u=a,v=a;
 string id=to_string(seed)+","+to_string(type)+","+to_string(rev);
 int ed=0,step=0,aa[2]={A,A},bb[2]={B,B},first[2]={},repeat[2]={};
 Learner* z[]={&u,&v};
 for(auto l:z){l->g.seed(bs+6666);fill(l->touched,l->touched+M,0);}
 unsigned tag=seed*4+(type==5)*2+rev;
 auto pick=[&](Learner&l,int k){
 region(n,k);l.change(-1);double sum=0;for(int q:valid)sum+=l.probe[q];
 if(!sum)return -1;
 double p=sum*((l.g()+.5)/4294967296.);
 for(int q:valid)if((p-=l.probe[q])<0)return q;
 abort();};
 if(elig)for(int r:order(bs)){
 step++;int y=seed%2^(r/2)^(r%2);bool c=u.run(r)==y,d=v.run(r)==y;
 if(c||d)continue;
 int q[]={pick(u,0),pick(v,1)};
 if(q[0]<0||q[1]<0)continue;
 ed++;
 for(int h=0;h<2;h++){
 Learner&l=*z[h];repeat[h]+=l.touched[q[h]]>0;l.flip(q[h]);
 bb[h]=l.check(seed%2);swapB();aa[h]=l.check(rev);swapB();
 if(!first[h]&&aa[h]!=A)first[h]=ed;
 cout<<"E,"<<id<<','<<ed<<','<<h<<','<<step<<','<<r<<','<<q[h]<<','<<aa[h]<<','<<bb[h]<<'\n';}
 if(ed==8)break;
 }
 vector<int> rows[2];int row[2]={-1,-1};
 if(ed==8)for(int h=0;h<2;h++){
 Learner& l=*z[h];region(n,2);
 for(int j=0;j<4;j++)if(!(bb[h]>>j&1)){
 l.run(j);l.change(-1);int mask=0;
 for(int q:valid)if(l.probe[q]>0)mask|=1<<(distOut[q/8]<3);
 if(mask==3)rows[h].push_back(j);}
 mt19937 g(7000000+tag*128+ed*2+h);
 if(rows[h].size())row[h]=rows[h][uniform_int_distribution<int>(0,rows[h].size()-1)(g)];
 }
 cout<<"S,"<<id<<','<<A<<','<<B<<','<<a.proposals<<','<<ed<<','<<step<<','<<row[0]<<','<<row[1]<<'\n';
 if(row[0]<0||row[1]<0){swapB();continue;}
 struct Item{int q,w,dir;double p;};
 vector<Item> cand[2][2];bool enough=true;
 for(int h=0;h<2;h++){
 Learner&l=*z[h];region(n,2);int r=row[h];l.run(r);l.change(-1);
 for(int q:valid)if(l.probe[q]>0){
 int i=q/8;auto e=n.e[i][q%8];double trace=0;
 for(int t=e.d;t<22;t++)if(l.s.x[t+3-e.d][e.j])
 for(int b=0;b<22;b++)if(l.s.x[b+3][i]&&t!=b)trace+=(b>t?1:-1)*exp(-.5*abs(b-t));
 cand[h][distOut[i]<3].push_back({q,l.weight(q),abs(trace)<1e-12?0:trace>0?1:-1,l.probe[q]});
 }
 for(int k=0;k<2;k++)if(cand[h][k].size()<2)enough=false;
 }
 cout<<"N,"<<id;
 for(auto& path:cand)for(auto& pool:path)cout<<','<<pool.size();
 cout<<'\n';
 if(!enough){swapB();continue;}
 for(int h=0;h<2;h++){
 Learner&l=*z[h];int old[M];for(int q=0;q<M;q++)old[q]=l.weight(q);
 auto read=[&](){int b=l.check(seed%2);swapB();int a0=l.check(rev);swapB();return a0+16*b;};
 int before=read();assert(before==aa[h]+16*bb[h]);
 assert(!(bb[h]>>row[h]&1));
 map<pair<int,int>,int> cache;
 for(int k=0;k<2;k++)for(int mode=0;mode<2;mode++){
 auto& pool=cand[h][k];
 mt19937 rng(6000000+tag*8+h*4+k*2+mode);
 auto draw=[&](int skip)->Item{
 double sum=0;
 for(auto &e:pool)if(e.q!=skip)sum+=mode?e.p:1.;
 double p=sum*((rng()+.5)/4294967296.);
 for(auto &e:pool)if(e.q!=skip){p-=mode?e.p:1.;if(p<0)return e;}
 abort();};
 for(int j=0;j<24;j++){
 auto x=draw(-1),y=draw(x.q);assert(x.q!=y.q);
 auto put=[&](Item e,int d){
 assert(abs(e.w)==1||abs(e.w)==2);
 l.weight(e.q)=e.w+(e.w>0?d:-d);};
 cout<<"D,"<<id<<','<<h<<','<<k<<','<<mode<<','<<j<<','<<first[h];
 for(auto e:{x,y})cout<<','<<e.q<<','<<e.w<<','<<e.dir;
 for(int dx=-1;dx<=1;dx++)for(int dy=-1;dy<=1;dy++){
 put(x,dx);put(y,dy);int out=read();
 if(dx==0&&dy==0)assert(out==before);
 else if(dx==0||dy==0){
 auto rec=cache.emplace(make_pair(dx?x.q:y.q,dx?dx:dy),out);
 assert(rec.first->second==out);}
 cout<<','<<out;put(x,0);put(y,0);
 }
 cout<<'\n';
 }}
 for(int q=0;q<M;q++)assert(l.weight(q)==old[q]);
 assert(read()==before);
 }
 swapB();
 }}}
