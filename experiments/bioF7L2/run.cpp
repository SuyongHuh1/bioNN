// F7-L2. F7-L1에 이웃끼리의 경주(RACE)를 더했다. 스위치 뜻은 methods.md

#include "../bioF7L1/common.h"
#include <climits>
const int M=N*8;typedef vector<float> VF;
// 가설 스위치
int DIR=1,NET=0,WIDE=0,LO=1,HI=2,KEEP=0,TRC=0,ORC=0,LAG=0,DEP=4,CAP=4096,END=22,WAVE=6,KT=2,RACE=0,POOL=32,OUTR=0,JIT=0,DIAG=0,FAR=3;double RF=.15,RT=.0625,KA=.5,KF=0,GF=.25;
struct Z{Net&n;Sim s;int th[N],dout[N],tie[N];int te[T+3][N];bool ok[N];vector<int> valid;VF up,dn,ku,kd;
 Z(Net&n,Sim&b):n(n),s(b),up(M),dn(M),ku(M),kd(M){iota(tie,tie+N,0);{mt19937 tg(4242);shuffle(tie,tie+N,tg);}for(int i=0;i<N;i++)th[i]=ceil(s.th[i]),dout[i]=n.out[i]>=0?0:999;
  bool ch=1;while(ch){ch=0;for(int j=0;j<N;j++)for(auto e:n.e[j])if(dout[e.j]>dout[j]+1)dout[e.j]=dout[j]+1,ch=1;}
  for(int i=0;i<N;i++){ok[i]=n.in[i]<0&&dout[i]<999&&(WIDE==1?true:WIDE==2?n.out[i]>=0:WIDE==3?n.out[i]<0:n.out[i]<0&&dout[i]>=FAR);if(ok[i])for(int k=0;k<8;k++)valid.push_back(i*8+k);}}
 int vote(int t,int j){return (2*s.x[t+3][n.idx[j]]-1)*(1-2*n.pat[0][1][j]);}
 int score(){int c=0;for(int t=END-8;t<END;t++)for(int j=0;j<8;j++)c+=vote(t,j);return c;}
 // RACE 0 문턱. 1 경주: 이웃 POOL개 중 문턱까지의 여유가 큰 RF 비율만 켜진다. 2 문턱도 넘고 경주도 이겨야(넘침만 막음). 3 둘 중 하나(조용함만 깨움). 입력이 하나도 없으면(V<1) 켜지지 않는다
 int run(int a){if(!RACE){s.run(n,a,END);for(int t=0;t<END;t++)copy(th,th+N,te[t+3]);return score()>0;}
  static int key[N];int K=max(1,(int)lround(RF*POOL));
  for(int t=0;t<END;t++){for(int i=0;i<N;i++){int y=0;for(int k=0;k<8;k++){auto e=n.e[i][k];y+=s.w[i][k]*s.x[t+3-e.d][e.j];}s.v[t+3][i]=y;key[i]=(y-th[i])*1024+tie[i];}
   for(int b=0;b<N;b+=POOL){static int v[N];int c=0;for(int i=b;i<b+POOL;i++)if(!(n.in[i]>=0&&t<10)&&(OUTR||n.out[i]<0))v[c++]=key[i];int cut=INT_MIN/2;if(c>K){nth_element(v,v+K-1,v+c,greater<int>());cut=v[K-1];}
    for(int i=b;i<b+POOL;i++){int r=cut==INT_MIN/2?-99:th[i]+(int)ceil((cut-tie[i])/1024.);if(!OUTR&&n.out[i]>=0)r=th[i];else r=RACE==1?max(1,r):RACE==2?max(th[i],r):min(th[i],max(1,r));te[t+3][i]=r;
     s.x[t+3][i]=n.in[i]>=0&&t<10?(n.pat[t<4][0][n.in[i]]^(t<4?a/2:a%2)):n.out[i]>=0&&t<4?0:s.v[t+3][i]>=r;}}}
  return score()>0;}
 bool forced(int t,int i){return (t<10&&n.in[i]>=0)||(t<4&&n.out[i]>=0);}
 mt19937 jg{777};static void mg(float&a,float b){a+=(1.f-a)*b;}
 // side 1: 틀린 쪽에 투표한 출력을 바꾸려면, side 0: 맞는 쪽에 투표한 출력을 깨려면, side 2: 모든 출력(기존)
 void sig(int want,int side,VF&U,VF&D){fill(U.begin(),U.end(),0);fill(D.begin(),D.end(),0);if(TRC){trace(want,side,U,D);return;}
  static float back[T+3][N];memset(back,0,sizeof back);
  for(int t=END-8;t<END;t++)for(int j=0;j<8;j++){int c=vote(t,j)*want;if(side==2||(side==1?c<0:c>0))back[t+3][n.idx[j]]=1;}
  for(int t=END-1;t>=0;t--)for(int i=0;i<N;i++){float a=back[t+3][i];if(!a||forced(t,i))continue;int V=s.v[t+3][i],y=s.x[t+3][i],m=y?V-te[t+3][i]:te[t+3][i]-1-V,d=y?-1:1;float so=a*float(GF)/((1+m)*(1+m));
   for(int k=0;k<8;k++){auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=s.x[p][e.j],w=s.w[i][k],dx=(1-2*b)*w;
    if(p>=3&&w){bool hit=(V+dx>=te[t+3][i])!=y;float r=hit?a:(DIR&&dx*d<=0)?0:so;if(r>0){int pp=p;if(JIT)pp=min(p+(int)(jg()%(2*JIT+1))-JIT,t+2);if(pp>=3)mg(back[pp][e.j],r);}}
    if(!b||!ok[i])continue;
    if(!DIR){int o=abs(w)==2?-1:1,de=o*n.sign[e.j];float u=((V+de>=te[t+3][i])!=y)?a:so;mg(o>0?U[q]:D[q],u);continue;}
    float u=((V+d>=te[t+3][i])!=y)?a:so;mg(d*n.sign[e.j]>0?U[q]:D[q],u);}}}
 // 시간을 거꾸로 되짚지 않는다. 세포는 "더 켜져야/덜 켜져야"만 받고, 연결은 겪는 동안 남긴 네 흔적으로 고친다
 void trace(int want,int side,VF&U,VF&D){static float E[2][M],Mg[2][2][M];memset(E,0,sizeof E);memset(Mg,0,sizeof Mg);
  for(int t=0;t<END;t++)for(int i=0;i<N;i++){if(forced(t,i)||dout[i]>=999)continue;int V=s.v[t+3][i],y=s.x[t+3][i],m=y?V-th[i]:th[i]-1-V,d=y?-1:1;float so=float(GF)/((1+m)*(1+m));
   for(int k=0;k<8;k++){auto e=n.e[i][k];int p=t+3-e.d,q=i*8+k,b=p>=3?s.x[p][e.j]:0,w=s.w[i][k],dx=(1-2*b)*w;if(b)mg(E[y][q],((V+d>=th[i])!=y)?1:so);if(p>=3&&w&&dx*d>0)mg(Mg[y][b][q],((V+dx>=th[i])!=y)?1:so);}}
  static float Rr[2][N],Q[2][N];memset(Rr,0,sizeof Rr);float sd[2][N]={};for(int j=0;j<8;j++){int i=n.idx[j],c[2]={};for(int t=END-8;t<END;t++){int v=vote(t,j)*want;if(side==2||(side==1?v<0:v>0))c[s.x[t+3][i]]++;}for(int y=0;y<2;y++)sd[y][i]=c[y]/8.f;}
  memcpy(Rr,sd,sizeof sd); // [0] 더 켜져야, [1] 덜 켜져야
  for(int h=0;h<WAVE;h++){memcpy(Q,sd,sizeof sd);for(int i=0;i<N;i++)for(int y=0;y<2;y++)if(Rr[y][i]>1e-5f)for(int k=0;k<8;k++){int q=i*8+k,j=n.e[i][k].j;for(int b=0;b<2;b++)if(Mg[y][b][q]>0)mg(Q[b][j],Rr[y][i]*Mg[y][b][q]);}memcpy(Rr,Q,sizeof Q);}
  for(int q:valid){int i=q/8,g=n.sign[n.e[i][q%8].j];for(int y=0;y<2;y++){float u=Rr[y][i]*E[y][q];if(u>0)mg((y?-1:1)*g>0?U[q]:D[q],u);}}}
 int mag(int q){return abs(s.w[q/8][q%8]);}
 void bump(int q,int o){int&w=s.w[q/8][q%8];w=n.sign[n.e[q/8][q%8].j]*(abs(w)+o);}
};
int pc(int x){return __builtin_popcount(x);}
int main(int c,char**a){int seed=atoi(a[1]);map<string,int*>pi{{"DIR",&DIR},{"NET",&NET},{"WIDE",&WIDE},{"LO",&LO},{"HI",&HI},{"KEEP",&KEEP},{"TRC",&TRC},{"ORC",&ORC},{"DEP",&DEP},{"CAP",&CAP},{"END",&END},{"WAVE",&WAVE},{"KT",&KT},{"RACE",&RACE},{"POOL",&POOL},{"OUTR",&OUTR},{"JIT",&JIT},{"DIAG",&DIAG},{"FAR",&FAR}};map<string,double*>pd{{"RT",&RT},{"KA",&KA},{"KF",&KF},{"GF",&GF},{"RF",&RF}};
 for(int i=2;i+1<c;i+=2){string k=a[i];if(pi.count(k))*pi[k]=atoi(a[i+1]);else *pd.at(k)=atof(a[i+1]);}
 for(int type:{0,5}){static Net*np;np=new Net(seed,N,16);Net&n=*np;wire(n,seed,type);if(!ports(n,seed,DEP)){printf("SKIP,%d,%d\n",seed,type);continue;}
  static Sim*bp;bp=new Sim(n);
  // 문턱 보정 틱은 기존과 같은 28
  {mt19937 g(seed+88800);int o[]={0,1,2,3};for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int r:o){bp->run(n,r,28);for(int i=0;i<N;i++){int k=0;for(int t=4;t<28;t++)k+=bp->x[t+3][i];if(n.in[i]<0)bp->th[i]=clamp(bp->th[i]+.5f*(k/24.f-.15f),1.f,6.f);}}}}
  static int pat[8][2][8];mt19937 gen(seed+578654);for(int t=0;t<2;t++){auto p=n.pat[t][0],alt=pat[1][t];copy(p,p+8,pat[0][t]);copy(p,p+8,alt);do shuffle(alt,alt+8,gen);while(inner_product(p,p+8,alt,0)!=2);}
  for(int j=2;j<KT;j++)for(int t=0;t<2;t++){bool ok;do{copy(pat[0][t],pat[0][t]+8,pat[j][t]);shuffle(pat[j][t],pat[j][t]+8,gen);ok=1;for(int l=0;l<j;l++)ok&=!equal(pat[j][t],pat[j][t]+8,pat[l][t]);}while(!ok);}
  auto input=[&](int j){for(int t=0;t<2;t++)copy(pat[j][t],pat[j][t]+8,n.pat[t][0]);};
  for(int rev:{0,1}){int y[8]={rev,seed%2};for(int j=2;j<KT;j++)y[j]=(seed*7+j*5+rev*(j%2))/2%2;static Z*zp;zp=new Z(n,*bp);Z&z=*zp;VF bu(M),bd(M);
   auto mask=[&](){unsigned m=0;for(int j=0;j<KT;j++){input(j);for(int r=0;r<4;r++)m|=unsigned(z.run(r)==(y[j]^(r/2)^(r%2)))<<(4*j+r);}return m;};
   mt19937 ord[8],prop[8],mix(seed+13000000);for(int j=0;j<KT;j++)ord[j].seed(seed+100000*j+2222),prop[j].seed(seed+100000*j+6666);
   long W=0,err=0,cure=0,gain=0,loss=0,empty=0,dead=0,rej=0;int seen=0;unsigned cur=mask();bool done=false;
   for(int lim:{0,128,1024,4096}){if(lim>CAP)break;
    while(!done&&seen<lim){int row[8][4],ix[8]={},sq[32];for(int j=0;j<KT;j++){iota(row[j],row[j]+4,0);shuffle(row[j],row[j]+4,ord[j]);fill(sq+4*j,sq+4*j+4,j);}shuffle(sq,sq+4*KT,mix);done=true;
     for(int h=0;h<4*KT;h++){int j=sq[h],r=row[j][ix[j]++];input(j);int tg=y[j]^(r/2)^(r%2),w=tg?1:-1;bool good=z.run(r)==tg;
      if(good){if(KEEP){z.sig(w,0,z.up,z.dn);for(int q:z.valid){z.ku[q]*=1-KF;z.kd[q]*=1-KF;if(z.up[q]>0)Z::mg(z.ku[q],KA*z.up[q]);if(z.dn[q]>0)Z::mg(z.kd[q],KA*z.dn[q]);}}continue;}
      done=false;err++;z.sig(w,DIR?1:2,z.up,z.dn);if(NET==2)z.sig(w,0,bu,bd);
      vector<pair<int,int>> ed;double tot=0;
      for(int q:z.valid){float u=z.up[q],d=z.dn[q];if(!u&&!d)continue;float U=u,D=d;if(NET){U=u-d;D=d-u;}if(NET==2){U-=bu[q];D-=bd[q];}
       int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;int o=U>=D?1:-1;float H=max(U,D);if(H<=0)continue;tot+=H;
       double p=-expm1(-RT*H);if(double(prop[j]())/4294967296.<p){if(KEEP){float&k=o>0?z.ku[q]:z.kd[q];if(k>0&&double(prop[j]())/4294967296.<k){k*=.5;rej++;continue;}}ed.push_back({q,o});}}
      empty+=ed.empty();dead+=tot<=0;if(ed.empty())continue;for(auto&e:ed)z.bump(e.first,e.second);unsigned nw=mask();
      if(ORC&&(cur&~nw)){for(auto&e:ed)z.bump(e.first,-e.second);rej+=ed.size();continue;}
      W+=ed.size();unsigned b=1u<<(4*j+r);cure+=!!(nw&b);gain+=pc(nw&~cur&~b);loss+=pc(cur&~nw);cur=nw;}
     seen+=4;}
    printf("L,%d,%d,%d,%d,%d,%d,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%ld,%d\n",seed,type,rev,lim,pc(cur),4*KT,W,err,cure,gain,loss,empty,dead,rej,(int)z.valid.size());
    // 거리별: 신호가 고른 한 선이 답을 필요한 쪽으로 옮기는가
    if(DIAG){map<int,set<vector<char>>> pt;map<int,array<double,2>> rt;for(int j=0;j<KT;j++){input(j);for(int r=0;r<4;r++){z.run(r);map<int,vector<char>> v;for(int i=0;i<N;i++)if(n.in[i]<0&&z.dout[i]<=9)for(int t=4;t<END;t++){int x=z.s.x[t+3][i];v[z.dout[i]].push_back(x);rt[z.dout[i]][0]+=x;rt[z.dout[i]][1]++;}for(auto&e:v)pt[e.first].insert(e.second);}}
     for(auto&e:pt)printf("S,%d,%d,%d,%d,%d,%d,%.4f\n",seed,type,rev,lim,e.first,(int)e.second.size(),rt[e.first][0]/rt[e.first][1]);}
    if(DIAG)for(int rr=0;rr<4*KT;rr++){int j=rr/4,r=rr%4;input(j);int tg=y[j]^(r/2)^(r%2),w=tg?1:-1;if(z.run(r)==tg)continue;int s0=z.score();z.sig(w,DIR?1:2,z.up,z.dn);mt19937 dg(seed+lim*8+rr);
      map<int,vector<pair<int,int>>> C;map<int,vector<double>>P;for(int q:z.valid){float U=z.up[q],D=z.dn[q];int m=z.mag(q);if(m>=HI)U=0;if(m<=LO)D=0;float H=max(U,D);if(H>0){int d=min(z.dout[q/8],9);C[d].push_back({q,U>=D?1:-1});P[d].push_back(H);}}
      for(auto&kv:C){auto&p=P[kv.first];discrete_distribution<int>D(p.begin(),p.end());int k[4]={};for(int h=0;h<20;h++){auto e=kv.second[D(dg)];z.bump(e.first,e.second);int g=z.run(r),ds=(z.score()-s0)*w;k[ds>0?0:ds<0?1:2]++;k[3]+=g==tg;z.bump(e.first,-e.second);}
       printf("H,%d,%d,%d,%d,%d,%d,%.4f,%d,%d,%d,%d,%d\n",seed,type,rev,lim,rr,kv.first,accumulate(p.begin(),p.end(),0.),(int)p.size(),k[0],k[1],k[2],k[3]);}}
   }
   delete zp;}
  delete bp;delete np;}}
