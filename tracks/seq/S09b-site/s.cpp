
#include "common2.h"
const int U=48,KM=24;
struct Arm{const char*nm;int K,step;bool dir;double mul;};
int K,Q,REF=0;double INC=0,DEC=0;double rate;bool dirn;
struct C{ // circuit
 int src[N][KM],del[N][KM],w[N][KM],lo,hi;float th[N];int TH[N];int x[31][N],v[31][N],te[31][N];float z[N];
};
int distOut[N];bool ok[N];int site[N],CT=0;
struct G{Net*n;C c;mt19937 g,ord;int W=0,seen=0;double tot=0;
 vector<float> su,sd;
 bool rf(int t,int i){for(int q=1;q<=REF;q++)if(c.x[t+3-q][i])return true;return false;}
 int run(int a,int end){auto&n=*this->n;memset(c.x,0,sizeof(int)*3*N);memset(c.z,0,sizeof c.z);
  for(int t=0;t<end;t++)for(int i=0;i<N;i++){int y=0;for(int k=0;k<K;k++)y+=c.w[i][k]*c.x[t+3-c.del[i][k]][c.src[i][k]];c.v[t+3][i]=y;c.te[t+3][i]=(int)ceil((c.TH[i]+c.z[i])/Q-1e-4)*Q;
   c.x[t+3][i]=n.in[i]>=0&&t<10?((site[i]==2||site[i]==CT)&&(n.pat[t<4][0][n.in[i]]^(t<4?a/2:a%2))):n.out[i]>=0&&t<4?0:(y>=c.te[t+3][i]&&!rf(t,i));c.z[i]=c.z[i]*DEC+INC*U*c.x[t+3][i];}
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

// argv: seed, fatigue(0/1), k(과제 수; 0이면 순차 A->B), cap rounds
int main(int ac,char**v){int seed=atoi(v[1]),fa=atoi(v[2]),k=atoi(v[3]),cap=atoi(v[4]);K=8;Q=48;dirn=false;rate=.0625;if(ac>5)rate/=atof(v[5]);if(fa){INC=1;DEC=exp(-1/16.);}
 Net n(seed,N,16*MUL);int D=atoi(v[6]);fill(site,site+N,-1);
 for(int i=0;i<16*MUL;i++){if(!(i%2))site[i]=D?0:2;if(D==-1&&i%2){site[i]=1;n.in[i]=(i/2)%8;}if(D>0&&!(i%2)){site[i+D*MUL]=1;n.in[i+D*MUL]=(i/2)%8;}}
 {int d[2][N];for(int q=0;q<2;q++){for(int i=0;i<N;i++)d[q][i]=site[i]==2||site[i]==q?0:999;bool ch=true;while(ch){ch=false;for(int i=0;i<N;i++)for(auto e:n.e[i])if(d[q][i]>1+d[q][e.j]){d[q][i]=1+d[q][e.j];ch=true;}}}
  for(int lo:{4,3}){int c=0;for(int i=0;i<N;i++){int a=min(d[0][i],d[1][i]),b=max(d[0][i],d[1][i]);n.dist[i]=n.in[i]<0&&a==lo&&b<=9?4:999;c+=n.dist[i]==4;}if(c>=8)break;}}
 if(!ports(n,seed,4)){cout<<"S,"<<seed<<endl;return 0;}
 static G a,z;a.n=&n;for(int i=0;i<N;i++)for(int q=0;q<8;q++){a.c.src[i][q]=n.e[i][q].j;a.c.del[i][q]=n.e[i][q].d;}
 for(int j=0;j<N;j++)distOut[j]=n.out[j]>=0?0:999;bool ch=true;while(ch){ch=false;for(int j=0;j<N;j++)for(int q=0;q<K;q++){int s=a.c.src[j][q];if(distOut[s]>distOut[j]+1){distOut[s]=distOut[j]+1;ch=true;}}}
 for(int i=0;i<N;i++)ok[i]=n.in[i]<0&&n.out[i]<0&&distOut[i]>=3&&distOut[i]<999;
 a.c.lo=U;a.c.hi=2*U;for(int i=0;i<N;i++){a.c.th[i]=n.th[i]-.5;for(int q=0;q<K;q++)a.c.w[i][q]=U*n.sign[a.c.src[i][q]];}
 int M=max(k,2);vector<array<array<int,8>,2>>P(M);mt19937 gen(seed+578654);
 for(int t=0;t<2;t++){array<int,8>p;copy(n.pat[t][0],n.pat[t][0]+8,p.begin());P[0][t]=p;for(int j=1;j<M;j++){bool good;do{shuffle(p.begin(),p.end(),gen);good=true;for(int l=0;l<j;l++){int ip=0;for(int b=0;b<8;b++)ip+=p[b]&&P[l][t][b];if(j==1?ip!=2:(ip==0||ip==4))good=false;}}while(!good);P[j][t]=p;}}
 auto in=[&](int j){CT=j;for(int t=0;t<2;t++)copy(P[j][t].begin(),P[j][t].end(),n.pat[t][0]);};
 {mt19937 g(seed+88800);int o[]={0,1,2,3,4,5,6,7};for(int b=0;b<4;b++){shuffle(o,o+8,g);for(int r:o){a.setTH();in(r/4);a.run(r%4,T);for(int i=0;i<N;i++){int s=0;for(int t=4;t<T;t++)s+=a.c.x[t+3][i];if(n.in[i]<0)a.c.th[i]=clamp(a.c.th[i]+.5f*(s/24.f-.15f),1.f,6.f);}}}a.setTH();}in(0);
 for(int rev:{0,1}){vector<int>y(M);y[0]=rev;y[1]=seed%2;for(int j=2;j<M;j++)y[j]=gen()%2;
  z=a;z.g.seed(seed+6666);z.ord.seed(seed+2222);cout<<"R,"<<seed<<','<<rev;
  auto acc=[&]{string s;for(int j=0;j<M;j++){in(j);s+=','+to_string(z.check(y[j]));}return s;};
  if(!k){for(int st=0;st<2;st++){in(st);if(st)z.ord.seed(seed+102222),z.g.seed(seed+106666);bool stop=false;int e=0;while(!stop&&e<cap){int o[]={0,1,2,3};shuffle(o,o+4,z.ord);stop=true;for(int r:o)stop&=z.upd(r,tgt(y[st],r));e++;}
     cout<<acc()<<','<<e<<','<<z.W;in(0);vector<char>u,q;bitset<N*18>e1,e2;if(!st){z.cells(u,e1);in(1);z.cells(q,e2);int I=0,J=0,A=0;for(int i=0;i<N;i++)I+=u[i]&&q[i],J+=u[i]||q[i],A+=u[i];cout<<','<<A<<','<<I/double(max(J,1));}}}
  else{vector<int>o(4*k);iota(o.begin(),o.end(),0);bool stop=false;int e=0;while(!stop&&e<cap){shuffle(o.begin(),o.end(),z.ord);stop=true;for(int q:o){in(q/4);stop&=z.upd(q%4,tgt(y[q/4],q%4));}e++;if(e==32||e==256)cout<<acc();}
   if(e<32)cout<<acc();if(e<256)cout<<acc();cout<<acc()<<','<<e<<','<<z.W;}
  cout<<endl;}
}
