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
 int nearest[N]={};
 for(int j=0;j<8;j++)nearest[n.idx[j]]=1<<j;
 for(int d=1;d<N;d++){
 bool any=false;
 for(int i=0;i<N;i++)if(distOut[i]==d){
 any=true;
 }
 if(!any)break;
 for(int i=0;i<N;i++)if(distOut[i]==d-1)
 for(auto edge:n.e[i])if(distOut[edge.j]==d)nearest[edge.j]|=nearest[i];
 }
 struct Item{int q,src,dst,w,bin,hit,t,outputs;double p;};
 vector<Item> cand[2][2];bool enough=true;
 for(int h=0;h<2;h++){
 Learner&l=*z[h];region(n,2);l.run(row[h]);l.change(-1);
 for(int q:valid)if(l.probe[q]>0){
 int i=q/8;auto e=n.e[i][q%8];int anchor=l.bestTime[q],t=-1,hit=0;
 assert(nearest[i]&&anchor>=e.d&&anchor<22&&l.s.x[anchor+3-e.d][e.j]);
 for(int j=0;j<22;j++){
 int y=l.s.x[j+3][i],delta=3*n.sign[e.j]-2*l.weight(q);
 if(j>=e.d&&l.s.x[j+3-e.d][e.j]&&((l.s.v[j+3][i]+delta>=l.th[i])!=y))hit=1;
 if(y&&(t<0||abs(j-anchor)<abs(t-anchor)))t=j;
 }
 cand[h][distOut[i]<3].push_back({q,e.j,i,l.weight(q),ilogb(l.probe[q]),hit,t,nearest[i],l.probe[q]});
 }
 for(auto& pool:cand[h])if(pool.size()<2)enough=false;
 }
 cout<<"N,"<<id;for(auto& path:cand)for(auto& pool:path)cout<<','<<pool.size();cout<<'\n';
 if(!enough){swapB();continue;}
 for(int h=0;h<2;h++){
 Learner&l=*z[h];int old[M];for(int q=0;q<M;q++)old[q]=l.weight(q);
 auto read=[&](){int b=l.check(seed%2);swapB();int a0=l.check(rev);swapB();return a0+16*b;};
 int before=read();assert(before==aa[h]+16*bb[h]);
 auto change=[&](int q){if(q>=0)l.weight(q)=3*n.sign[l.source(q)]-l.weight(q);};
 map<pair<int,int>,int> cache;
 auto measure=[&](int x,int y=-1){
 auto key=minmax(x,y);
 auto it=cache.find(key);if(it!=cache.end()&&argc==2)return it->second;
 assert(x!=y);change(x);change(y);int m=read();change(y);change(x);
 if(it!=cache.end())assert(it->second==m);
 assert(l.weight(x)==old[x]&&(y<0||l.weight(y)==old[y]));
 return cache[key]=m;};
 if(argc>2){
 ifstream prev(string(argv[2])+"/"+to_string(seed)+".csv");assert(prev);string line;
 while(getline(prev,line))if(line[0]=='D'){
 replace(line.begin(),line.end(),',',' ');istringstream in(line.substr(1));int a[23];for(int&v:a)assert(in>>v);
 if(a[1]!=type||a[2]!=rev||a[3]!=h)continue;
 int x=a[8],y=a[11],dx=3-2*abs(a[9]),dy=3-2*abs(a[12]);
 assert(before==a[18]&&measure(x)==a[18+3*dx]&&measure(y)==a[18+dy]&&measure(x,y)==a[18+3*dx+dy]);
 }}
 for(int k=0;k<2;k++){
 auto&pool=cand[h][k];mt19937 rng(9000000+tag*4+h*2+k);
 auto randIdx=[&](int n){return uniform_int_distribution<int>(0,n-1)(rng);};
 double total=0;for(auto& e:pool)total+=e.p;
 for(int j=0;j<16;j++){
 double p=total*((rng()+.5)/4294967296.);int xi=0;
 while((p-=pool.at(xi).p)>=0)xi++;
 auto x=pool[xi];
 auto emit=[&](Item y){cout<<','<<y.q<<','<<y.src<<','<<y.w<<','<<y.bin<<','<<y.hit<<','<<y.t<<','<<y.outputs<<','<<measure(y.q);};
 cout<<"D,"<<id<<','<<h<<','<<k<<','<<j<<','<<first[h]<<','<<before;
 emit(x);
 int c=randIdx(pool.size()-1);if(c>=xi)c++;
 emit(pool[c]);cout<<','<<measure(x.q,pool[c].q)<<'\n';
 using Bucket=pair<vector<int>,vector<int>>;
 map<int,Bucket> groups[5];
 for(int i=0;i<(int)pool.size();i++)if(i!=xi){
 auto y=pool[i];int bin=(y.bin*5+y.w+2)*2+y.hit;
 int test[]={x.dst==y.dst,x.src==y.src,x.src==y.dst||x.dst==y.src,abs(x.t-y.t)<=1,(x.outputs&y.outputs)!=0};
 bool distinct=!test[0]&&!test[1]&&!test[2];int gap=abs(x.dst-y.dst);
 for(int g=0;g<5;g++){
 if(g==3&&(!distinct||x.t<0||y.t<0))continue;
 if(g==4&&(!distinct||min(gap,N-gap)<=32))continue;
 auto& bucket=groups[g][bin];(test[g]?bucket.first:bucket.second).push_back(i);
 }}
 for(int g=0;g<5;g++){
 int count=0;for(auto& [key,b]:groups[g])if(!b.second.empty())count+=b.first.size();
 if(!count)continue;
 int which=randIdx(count);
 for(auto&[key,b]:groups[g])if(!b.second.empty()){
 if(which>=int(b.first.size())){which-=b.first.size();continue;}
 auto y=pool[b.first[which]],ctrl=pool[b.second[randIdx(b.second.size())]];
 cout<<"P,"<<g<<','<<count<<','<<b.second.size();
 emit(y);cout<<','<<measure(x.q,y.q);emit(ctrl);cout<<','<<measure(x.q,ctrl.q)<<'\n';break;
 }}
 }}for(int q=0;q<M;q++)assert(old[q]==l.weight(q));assert(read()==before);
 }
 swapB();
 }}}
