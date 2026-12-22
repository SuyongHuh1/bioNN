
#include "common.h"
const int U=48,KM=24;
struct Arm{const char*nm;int K,step;bool dir;double mul;};
int K,Q,REF=0;double INC=0,DEC=0;double rate;bool dirn;
struct C{ // circuit
 int src[N][KM],del[N][KM],w[N][KM],lo,hi;float th[N];int TH[N];int x[31][N],v[31][N],te[31][N];float z[N];
};
int distOut[N];bool ok[N];
struct G{Net*n;C c;mt19937 g,ord;int W=0,seen=0;double tot=0;
 vector<float> su,sd;
 bool rf(int t,int i){for(int q=1;q<=REF;q++)if(c.x[t+3-q][i])return true;return false;}
 int run(int a,int end){auto&n=*this->n;memset(c.x,0,sizeof(int)*3*N);memset(c.z,0,sizeof c.z);
  for(int t=0;t<end;t++)for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=c.w[i][k]*c.x[t+3-c.del[i][k]][c.src[i][k]];c.v[t+3][i]=y;c.te[t+3][i]=(int)ceil((c.TH[i]+c.z[i])/Q-1e-4)*Q;
   c.x[t+3][i]=n.in[i]>=0&&t<10?(n.pat[t<4][0][n.in[i]]^(t<4?a/2:a%2)):n.out[i]>=0&&t<4?0:(y>=c.te[t+3][i]&&!rf(t,i));c.z[i]=c.z[i]*DEC+INC*U*c.x[t+3][i];}
  int s=0;for(int t=14;t<22&&end==22;t++)for(int j=0;j<8;j++)s+=(2*c.x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);return s>0;}
 int check(int y){int m=0;for(int a=0;a<4;a++)m|=(run(a,22)==(y^(a/2)^(a%2)))<<a;return m;}
 // 입력을 끊고 200틱: 마지막 50틱 참여 세포 비율, 평균 발화율
 pair<double,double> flow(int r){run(r,22);vector<float>zf(c.z,c.z+N);vector<vector<char>>h;for(int t=22;t<25;t++){vector<char>x(N);for(int i=0;i<N;i++)x[i]=c.x[t][i];h.push_back(x);}vector<char>part(N,0);double m=0;
  for(int t=0;t<200;t++){vector<char>y(N,0);int L=h.size();for(int i=0;i<N;i++){int q=0;for(int k=0;k<K;k++)q+=c.w[i][k]*h[L-c.del[i][k]][c.src[i][k]];bool b=q>=(int)ceil((c.TH[i]+zf[i])/Q-1e-4)*Q;for(int d=1;d<=REF;d++)if(h[L-d][i])b=false;y[i]=b;zf[i]=zf[i]*DEC+INC*U*b;if(t>=150){part[i]|=b;m+=b/(50.*N);}}h.push_back(y);h.erase(h.begin());}
  return {accumulate(part.begin(),part.end(),0)/double(N),m};}
 void cells(vector<char>&c1,bitset<N*18>&e){c1.assign(N,0);e.reset();for(int r=0;r<4;r++){run(r,22);for(int t=4;t<22;t++)for(int i=0;i<N;i++)if(c.x[t+3][i]&&ok[i])c1[i]=1,e[(t-4)*N+i]=1;}}
 void setTH(){for(int i=0;i<N;i++)c.TH[i]=(int)ceil(c.th[i]*U/Q-1e-4)*Q;}
 // proposals: list of (line, new magnitude change, score)
 void probe(vector<array<int,2>>&L,vector<double>&H){auto&n=*this->n;const int end=22;static float back[25][N];memset(back,0,sizeof back);
  su.assign(N*KM,0);sd.assign(N*KM,0);auto mg=[](float x,float y){return x+(1.f-x)*y;};
  for(int t=14;t<22;t++)for(int j=0;j<8;j++)back[t+3][n.idx[j]]=1;
  for(int t=21;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];if(!a||(t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0)||rf(t,i))continue;
   int v=c.v[t+3][i],y=c.x[t+3][i];float m=y?(v-c.te[t+3][i])/float(U):(c.te[t+3][i]-Q-v)/float(U);float soft=a/((1+m)*(1+m));
   for(int k=0;k<K;k++){int j=c.src[i][k],p=t+3-c.del[i][k],q=i*KM+k,b=c.x[p][j],w=c.w[i][k];
    bool hit=(v+(1-2*b)*w>=c.te[t+3][i])!=y;float r=hit?a:soft*.25f;if(p>=3&&w)back[p][j]=mg(back[p][j],r);
    if(!b||!ok[i])continue;int s=n.sign[j],mag=abs(w),d;
    if(dirn){d=(y?-1:1)*s*Q;if(mag+d<c.lo||mag+d>c.hi)continue;}
    else d=mag==c.lo?Q:-Q;
    float u=((v+d*s>=c.te[t+3][i])!=y)?a:soft*.25f;
    auto&S=d>0?su:sd;if(u>0)S[q]=mg(S[q],u);}}
  L.clear();H.clear();for(int i=0;i<N;i++)if(ok[i])for(int k=0;k<K;k++){int q=i*KM+k;float h=max(su[q],sd[q]);if(h>0){L.push_back({q,su[q]>=sd[q]?Q:-Q});H.push_back(h);}}}
 void apply(int q,int d){int&w=c.w[q/KM][q%KM];int s=w>0?1:-1;w=s*(abs(w)+d);}
 bool upd(int r,bool t){seen++;if(run(r,22)==t)return true;static vector<array<int,2>>L;static vector<double>H;probe(L,H);
  for(size_t e=0;e<L.size();e++)if(double(g())/4294967296.<-expm1(-rate*H[e])){apply(L[e][0],L[e][1]);W++;tot+=Q/double(U);}return false;}
};
bool tgt(int y,int r){return y^(r/2)^(r%2);}
int main(int ac,char**v){int seed=atoi(v[1]),ai=atoi(v[2]);
 Arm A[]={{"O",8,48,false,1},{"B",8,48,true,1},{"F",8,12,true,4},{"M",24,16,true,1},{"T",24,4,true,4}};{double I[]={0,.5,1,.5,1,0},T_[]={1,4,4,16,16,1};INC=I[ai];DEC=exp(-1/T_[ai]);REF=ai==5;}Arm m=A[0];K=m.K;Q=m.step;dirn=m.dir;rate=.0625*m.mul;
 for(int type:{0,5}){Net n(seed,N,16);wire(n,seed,type);static G a;a=G();a.n=&n;
  if(K==8)for(int i=0;i<N;i++)for(int k=0;k<8;k++){a.c.src[i][k]=n.e[i][k].j;a.c.del[i][k]=n.e[i][k].d;}
  else{mt19937 g(4400000+seed*10+type);for(int i=0;i<N;i++)for(int k=0;k<K;k++){int j;bool good;do{
     if(type==5&&k>=21){do j=g()%N;while(min(abs(i-j),N-abs(i-j))<=16);}
     else if(type==5)j=(N+(i/16-(k>=12))*16+int(g()%32))%N;
     else j=(int(g()%33)-16+i+N)%N;
     good=j!=i;for(int l=0;l<k;l++)if(a.c.src[i][l]==j)good=false;}while(!good);a.c.src[i][k]=j;a.c.del[i][k]=1+g()%3;}
   for(int i=0;i<N;i++)n.dist[i]=n.in[i]>=0?0:999;bool ch=true;while(ch){ch=false;for(int i=0;i<N;i++)for(int k=0;k<K;k++){int j=a.c.src[i][k];if(n.dist[i]>1+n.dist[j]){n.dist[i]=1+n.dist[j];ch=true;}}}}
  if(!ports(n,seed,4)){cout<<"S,"<<seed<<','<<type<<endl;continue;}
  for(int j=0;j<N;j++)distOut[j]=n.out[j]>=0?0:999;bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(int k=0;k<K;k++){int s=a.c.src[j][k];if(distOut[s]>distOut[j]+1){distOut[s]=distOut[j]+1;ch=true;}}}
  int nv=0;for(int i=0;i<N;i++){ok[i]=n.in[i]<0&&n.out[i]<0&&distOut[i]>=3&&distOut[i]<999;nv+=ok[i];}
  a.c.lo=U*8/K;a.c.hi=2*a.c.lo;for(int i=0;i<N;i++){a.c.th[i]=n.th[i]-.5;for(int k=0;k<K;k++)a.c.w[i][k]=a.c.lo*n.sign[a.c.src[i][k]];}
  {mt19937 g(seed+88800);int o[]={0,1,2,3};for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int r:o){a.setTH();a.run(r,T);for(int i=0;i<N;i++){int s=0;for(int t=4;t<T;t++)s+=a.c.x[t+3][i];if(n.in[i]<0)a.c.th[i]=clamp(a.c.th[i]+.5f*(s/24.f-.15f),1.f,6.f);}}}a.setTH();}
  int P[2][2][8];mt19937 gen(seed+578654);
  for(int t=0;t<2;t++){auto p=n.pat[t][0];copy(p,p+8,P[0][t]);copy(p,p+8,P[1][t]);do{shuffle(P[1][t],P[1][t]+8,gen);}while(inner_product(p,p+8,P[1][t],0)!=2);}
  auto in=[&](int j){for(int t=0;t<2;t++)copy(P[j][t],P[j][t]+8,n.pat[t][0]);};
  static G z,b,d;
  for(int rev:{0,1}){in(0);z=a;z.g.seed(seed+6666);z.ord.seed(seed+2222);bool stop=false;int m128=-1,m0=z.check(rev);
   while(!stop&&z.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,z.ord);stop=true;for(int r:o)stop&=z.upd(r,tgt(rev,r));if(z.seen==128)m128=z.check(rev);}
   int ma=z.check(rev),yb=seed%2;if(ma==15)for(int r=0;r<4;r++){auto f0=a.flow(r),f1=z.flow(r);cout<<"F,"<<seed<<","<<type<<","<<rev<<","<<f0.first<<","<<f0.second<<","<<f1.first<<","<<f1.second<<endl;}
   if(m128<0)m128=ma;string key=to_string(seed)+","+to_string(type)+","+to_string(rev)+","+m.nm;
   int act=0;for(int t=4;t<22;t++)for(int i=0;i<N;i++)act+=z.c.x[t+3][i];
   cout<<"A,"<<key<<','<<m0<<','<<m128<<','<<ma<<','<<z.W<<','<<z.tot<<','<<nv<<','<<act/(18.*N)<<','<<z.seen<<endl;if(ma!=15)continue;
   in(1);int b0=z.check(yb);if(b0==15)continue;
   mt19937 g(seed*7+rev);vector<array<int,2>>L;vector<double>H;int t1=0,h1=0,t4=0,h4=0;d=z;
   for(int r=0;r<4;r++)if(!(b0>>r&1)){in(1);d.run(r,22);d.probe(L,H);if(L.empty())continue;for(double&h:H)h=-expm1(-rate*h);discrete_distribution<int>D(H.begin(),H.end());in(0);
     for(int k=0;k<50;k++){int e=D(g);d.apply(L[e][0],L[e][1]);t1++;h1+=d.check(rev)!=15;d.apply(L[e][0],-L[e][1]);}
     int need=2*U/Q;if((int)L.size()>=need)for(int k=0;k<50;k++){set<int>s;while((int)s.size()<need)s.insert(D(g));for(int e:s)d.apply(L[e][0],L[e][1]);t4++;h4+=d.check(rev)!=15;for(int e:s)d.apply(L[e][0],-L[e][1]);}}
   b=z;b.W=b.seen=0;b.tot=0;b.ord.seed(seed+102222);b.g.seed(seed+106666);int fl=-1;double ft=-1;stop=false;in(1);int a128=-1,b128=-1;
   while(!stop&&b.seen<4096){int o[]={0,1,2,3};shuffle(o,o+4,b.ord);stop=true;for(int r:o){int w0=b.W;stop&=b.upd(r,tgt(yb,r));if(fl<0&&b.W!=w0){in(0);if(b.check(rev)!=15)fl=b.W,ft=b.tot;in(1);}}if(b.seen==128){b128=b.check(yb);in(0);a128=b.check(rev);in(1);}}
   int mb=b.check(yb);in(0);int fa=b.check(rev);if(a128<0)a128=fa,b128=mb;
   cout<<"R,"<<key<<','<<b0<<','<<t1<<','<<h1<<','<<t4<<','<<h4<<','<<fa<<','<<mb<<','<<b.W<<','<<b.tot<<','<<fl<<','<<ft<<','<<a128<<','<<b128<<','<<b.seen;{vector<char>u,v;bitset<N*18>e,f;in(0);z.cells(u,e);in(1);z.cells(v,f);in(0);int I=0,J=0;for(int i=0;i<N;i++)I+=u[i]&&v[i],J+=u[i]||v[i];cout<<','<<I/double(max(J,1))<<','<<(e&f).count()/double(max<size_t>(1,(e|f).count()))<<endl;}
  } } }
