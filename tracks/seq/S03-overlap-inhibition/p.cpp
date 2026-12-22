#include "learner.h"
struct Train {
 Learner z;
 mt19937 ord,loc;
 int w=0,blocked=0,guard[M]={},seen=0;
 vector<int> pool;
 Train(Net&n,Sim&base,int seed):z(n,base,22,F,seed),ord(seed+2222),loc(seed+7000000),pool(valid){}
 void mark(){
  for(int q:valid)if(guard[q]<3){
   int i=q/8;auto edge=z.n.e[i][q%8];int delta=(3-2*abs(z.weight(q)))*z.n.sign[edge.j];
   for(int t=3+edge.d;t<25;t++)if(z.s.x[t-edge.d][edge.j]&&
    (z.s.v[t][i]+delta>=z.th[i])!=bool(z.s.x[t][i])){guard[q]++;break;}
  }
 }
 bool update(int r,int y,char arm){
  seen++;
  if(z.run(r)==(y^(r/2)^(r%2))){if(arm=='P')mark();return true;}
  z.change(-1);int count=0;
  for(int q:valid)if(z.probe[q]>0&&double(z.g())/4294967296.<-expm1(-rate*z.probe[q])){
   if(arm=='R'){count++;continue;}
   if(arm=='P'&&guard[q]){guard[q]--;blocked++;}
   else{z.flip(q);w++;}
  }
  for(int j=0;j<count;j++){uniform_int_distribution<int> pick(j,pool.size()-1);swap(pool[j],pool[pick(loc)]);z.flip(pool[j]);w++;}
  return false;
 }
};

bool tgt(int y,int r){return y^(r/2)^(r%2);}
typedef bitset<N*18> BS;
int main(int c,char**v){method=0;rate=.0625;int seed=atoi(v[1]),inh=atoi(v[2]);
 for(int type:{0,5}){Net n(seed,N,16);
  if(inh!=2){mt19937 g(77890+seed);int p[N];iota(p,p+N,0);for(int i=0;i<N;i+=16)shuffle(p+i,p+i+16,g);for(int i=0;i<N;i++)n.sign[p[i]]=i%16<inh?-1:1;}
  wire(n,seed,type);if(!ports(n,seed,4)){cout<<"S,"<<seed<<endl;continue;}setup(n);Sim base(n);base.tune(n,seed);
  int P[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto a=n.pat[t][0];copy(a,a+8,P[0][t]);copy(a,a+8,P[1][t]);do{shuffle(P[1][t],P[1][t]+8,gen);}while(inner_product(a,a+8,P[1][t],0)!=2);}
  auto in=[&](int j){for(int t=0;t<2;t++)copy(P[j][t],P[j][t]+8,n.pat[t][0]);};
  auto act=[&](Learner&z,int j,int&cells,vector<char>&cell){BS s;cell.assign(N,0);in(j);for(int r=0;r<4;r++){z.run(r);for(int t=4;t<22;t++)for(int i=0;i<N;i++)if(z.s.x[t+3][i]&&n.in[i]<0&&n.out[i]<0)s[(t-4)*N+i]=1,cell[i]=1;}cells=accumulate(cell.begin(),cell.end(),0);return s;};
  for(int rev:{0,1}){in(0);Train a(n,base,seed);bool stop=false;int m128=-1;
   while(!stop&&a.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,a.ord);stop=true;for(int r:o)stop&=a.update(r,rev,'I');if(a.seen==128)m128=a.z.check(rev);}
   int ma=a.z.check(rev),yb=seed%2;string key=to_string(seed)+","+to_string(type)+","+to_string(rev)+","+to_string(inh);
   cout<<"A,"<<key<<','<<ma<<','<<a.w<<endl;if(ma!=15)continue;
   in(1);int b0=a.z.check(yb);if(b0==15)continue;
   int ca,cb;vector<char>xa,xb;BS sa=act(a.z,0,ca,xa),sb=act(a.z,1,cb,xb);int ci=0;for(int i=0;i<N;i++)ci+=xa[i]&&xb[i];
   // lines delivering a spike in A rows
   vector<char> used(M,0);in(0);for(int r=0;r<4;r++){a.z.run(r);for(int q:valid)if(a.z.active(q))used[q]=1;}
   // single edits drawn from the rule's own B proposals
   mt19937 g(seed*7+rev);int tot=0,hurt=0,totU=0,hurtU=0;double pu=0,pt=0;
   Train d=a;
   for(int r=0;r<4;r++)if(!(b0>>r&1)){in(1);d.z.run(r);d.z.change(-1);vector<int>q;vector<double>h;for(int k:valid)if(d.z.probe[k]>0){q.push_back(k);double e=-expm1(-rate*d.z.probe[k]);h.push_back(e);pt+=e;if(used[k])pu+=e;}
    if(q.empty())continue;discrete_distribution<int> D(h.begin(),h.end());
    for(int k=0;k<100;k++){int e=q[D(g)];d.z.flip(e);in(0);bool bad=d.z.check(rev)!=15;d.z.flip(e);tot++;hurt+=bad;}}
   // learn B
   Train b=a;b.w=b.seen=0;b.ord.seed(seed+102222);b.z.g.seed(seed+106666);int fl=-1;stop=false;in(1);
   while(!stop&&b.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,b.ord);stop=true;for(int r:o){int w0=b.w;stop&=b.update(r,yb,'I');if(fl<0&&b.w!=w0){in(0);if(b.z.check(rev)!=15)fl=b.w;in(1);}}}
   int mb=b.z.check(yb);in(0);int fa=b.z.check(rev);int ea,eb;BS ta=act(b.z,0,ea,xa),tb=act(b.z,1,eb,xb);in(0);
   cout<<"R,"<<key<<','<<b0<<','<<ca<<','<<cb<<','<<ci<<','<<sa.count()<<','<<sb.count()<<','<<(sa&sb).count()<<','<<tot<<','<<hurt<<','<<pu/max(pt,1e-9)<<','<<fa<<','<<mb<<','<<b.w<<','<<fl<<','<<ta.count()<<','<<tb.count()<<','<<(ta&tb).count()<<endl;
  } } }
