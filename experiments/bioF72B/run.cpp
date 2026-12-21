#include "learner.h"
void region(Net& n,int L){
 valid.clear();
 for(int i=0;i<N;i++){
 int d=distOut[i];
 okcell[i]=n.in[i]<0&&d<999&&(L==0?d>=3:L==1?d==1||d==2:L==2?d>=1:true);
 if(okcell[i])for(int k=0;k<8;k++)valid.push_back(8*i+k);
 }}
struct Edge{
 int q,group,hit,window;
 double trace,probe;
};
int main(int argc,char**argv){
 cout<<setprecision(15);bool dev=argc>2;
 ofstream raw(string(argv[1])+".edges");assert(raw);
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
 for(int h=0;h<2;h++){
 Learner&l=*z[h];region(n,2);int r=row[h];string key=id+","+to_string(h);
 static int ref[8][22][N];int hit[M]={};vector<Edge> candidates[2];int old[M];
 for(int q=0;q<M;q++)old[q]=l.weight(q);
 swapB();
 for(int j=0;j<8;j++){
 if(j==4)swapB();
 int ok=l.run(j%4)==((j<4?rev:seed%2)^((j%4)/2)^(j%2));
 assert(ok==((j<4?aa[h]:bb[h])>>(j%4)&1));
 for(int t=0;t<22;t++)copy_n(l.s.x[t+3],N,ref[j][t]);
 if(j==4+r)l.change(-1);
 for(int q:valid){
 int i=q/8;auto e=n.e[i][q%8];int delta=3*n.sign[e.j]-2*old[q];
 int cnt=0,margin=100,win=0;double trace=0;
 for(int t=e.d;t<22;t++)if(ref[j][t-e.d][e.j]){
 int y=ref[j][t][i],value=l.s.v[t+3][i];
 if((value+delta>=l.th[i])!=y)hit[q]|=1<<j;
 if(j!=4+r||l.probe[q]<=0)continue;
 cnt++;margin=min(margin,y?value-l.th[i]:l.th[i]-1-value);
 for(int b=0;b<22;b++)if(ref[j][b][i]){
 if(b==t||b==t+1)win=1;
 if(b!=t)trace+=(b>t?1:-1)*exp(-.5*abs(b-t));}
 }
 if(j==4+r&&l.probe[q]>0){
 assert(cnt&&margin>=0);
 int c4=hit[q]>>j&1;
 int group=(((cnt>=8?3:cnt>=4?2:cnt>=2?1:0)*3+min(2,margin))*5+old[q]+2)*2+c4;
 candidates[distOut[i]<3].push_back({q,group,c4,win,abs(trace)<1e-12?0:abs(trace),l.probe[q]});}
 }}
 for(int k=0;k<2;k++){
 auto&cs=candidates[k];assert(!cs.empty());
 double totals[7]={},sum[120]={};int counts[120]={};
 for(auto e:cs){counts[e.group]++;sum[e.group]+=e.probe;}
 auto weights=[&](Edge e){return array<double,7>{1,e.probe,e.trace,double(e.window),double(e.hit),e.trace*e.probe,sum[e.group]/counts[e.group]};};
 for(auto e:cs){auto w=weights(e);for(int i=0;i<7;i++)totals[i]+=w[i];}
 assert(abs(totals[6]-totals[1])<1e-7);
 double results[7][13]={};
 int checks=0;
 for(auto e:cs){
 int q=e.q,m=aa[h],b=bb[h],changed=0;int& wt=l.weight(q);
 wt=3*n.sign[l.source(q)]-old[q];
 bool verify=dev||q%97==0;
 if(verify)checks++;
 for(int p=0;p<2;p++){
 swapB();
 for(int j=4*p;j<4*p+4;j++){
 bool affected=hit[q]>>j&1;
 if(!verify&&!affected)continue;
 int y=l.run(j%4)==((p?seed%2:rev)^((j%4)/2)^(j%2));
 int& mask=p?b:m;
 if(verify){
 bool any=false;for(int t=0;t<22;t++)any|=memcmp(l.s.x[t+3],ref[j][t],sizeof(ref[j][t]))!=0;
 assert(any==affected);
 if(!affected)assert(y==(mask>>(j%4)&1));}
 mask=(mask&~(1<<(j%4)))|(y<<(j%4));
 if(!p)for(int t=14;t<22;t++)for(int i:n.idx)changed+=l.s.x[t+3][i]!=ref[j][t][i];
 }}
 wt=old[q];
 if(!changed)assert(aa[h]==m);
 int da=__builtin_popcount(m)-__builtin_popcount(aa[h]),db=__builtin_popcount(b)-__builtin_popcount(bb[h]);
 bool joint=m==aa[h]&&db>0;
 double vals[]={double(joint),double(da<0),12.5*(da+db),double(db>0),double(db<0),double(aa[h]!=m),double(joint&&!first[h]),double(changed>0),double((hit[q]&15)!=0),double((b>>r)&1),double(da+db>0),double(da+db<0),double(counts[e.group]==1)};
 auto w=weights(e);
 for(int i=0;i<7;i++){
 int src=totals[i]?i:i==5?1:0;
 for(int j=0;j<13;j++)results[i][j]+=w[src]/totals[src]*vals[j];}
 raw<<q<<','<<hit[q]<<','<<m+16*b<<','<<changed<<','<<e.group<<','<<e.window<<'\n';
 }
 for(int i=0;i<7;i++){
 cout<<"R,"<<key<<','<<k<<','<<i<<','<<cs.size()<<','<<checks<<','<<totals[i]<<','<<aa[h]<<','<<bb[h]<<','<<first[h];
 for(double val:results[i])cout<<','<<val;
 cout<<'\n';}
 }
 for(int q=0;q<M;q++)assert(l.weight(q)==old[q]);
 assert(l.check(seed%2)==bb[h]);swapB();assert(l.check(rev)==aa[h]);swapB();
 }
 swapB();
 }}
 raw.close();assert(raw);
}
