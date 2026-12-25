// F7-N3. F7-N2에 자극 세포끼리 옆으로 이어지는 연결을 더했다(LAT). 나머지는 같다. 스위치는 methods.md
#include "../../bioF7L1/common.h"
#include <array>
map<string,double> P{{"WD",1},{"CAP",256},{"SEQ",0},{"GL",0},{"SIL",12},{"JIT",0},{"FLIP",0},{"JUNK",0},{"PRC",8},{"LEN",8},{"NH",4},{"ID",64},{"W",50},
 {"NM",1664},{"NS",128},{"TB",16},{"WIN",4},{"W0",.35},{"ETA",.1},{"BETA",.1},{"INH",1},{"REC",1},{"GAM",0},{"RT",5},{"PICK",1},{"LAT",0},{"HF",.4},{"SHF",0},{"WAV",0},{"BR",.1},{"RIN",1},{"TW",0},{"MUL",0},{"LTH",.04}};
typedef array<int,8> Pat;
struct Same{int on=0,m=0,c=0,j[32];float w[32],ww=0,A0=1,life=0,use=0;};                       // 알아보는 세포: 자극 하나
int main(int argc,char**a){
 int seed=atoi(a[1]);for(int i=2;i+1<argc;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 const int WD=P["WD"],CAP=P["CAP"],SEQ=P["SEQ"],GL=P["GL"],SIL=P["SIL"],PRC=P["PRC"],LEN=P["LEN"],NH=P["NH"],ID=P["ID"],NM=P["NM"],NS=P["NS"],TB=P["TB"],WIN=P["WIN"],INH=P["INH"],REC=P["REC"],PICK=P["PICK"];
 const float JIT=P["JIT"],FLIP=P["FLIP"],JUNK=P["JUNK"],W=P["W"],W0=P["W0"],ETA=P["ETA"],BETA=P["BETA"],GAM=P["GAM"],RT=P["RT"],LAT=P["LAT"],HF=P["HF"];const int SHF=P["SHF"],WAV=P["WAV"],RIN=P["RIN"],TW=P["TW"];const float BR=P["BR"];const int MUL=P["MUL"];
 // 모든 실험에서 그대로 둔 값
 const float LA=.3,BM=.8,IL=600,T0=4,DT=.01,LTH=P["LTH"],LE=.05,NOI=.02,GI=20,WR=.85;const int POOL=32,K=3,CAN=128,REACH=128,KS=32;
 for(int type:{0,5}){
  static Net*np;np=new Net(seed,N,16);Net&n=*np;wire(n,seed,type);if(!ports(n,seed,4))continue;fill(n.out,n.out+N,-1);
  Sim*bp=new Sim(n);{mt19937 g(seed+88800);int o[]={0,1,2,3};for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int r:o){bp->run(n,r,28);for(int i=0;i<N;i++){int k=0;for(int t=4;t<28;t++)k+=bp->x[t+3][i];if(n.in[i]<0)bp->th[i]=clamp(bp->th[i]+.5f*(k/24.f-.15f),1.f,6.f);}}}}
  for(int rev:{0,1}){
   // ---------- 세계 ----------
   const bool memo=WD==5,step=WD==6||WD==66,uw=WD==22||WD==33||WD==44||WD==45,halves=WD==3||WD==22;const int nB=uw&&WD==33?64:32;
   auto four=[](int*p,mt19937&g){for(int q=0;q<8;q++)p[q]=q<4;shuffle(p,p+8,g);};
   auto uniq=[&](int(*X)[8],int m,mt19937&g){for(int k=0;k<m;k++){bool ok;do{four(X[k],g);ok=1;for(int l=0;l<k;l++)ok&=!equal(X[k],X[k]+8,X[l]);}while(!ok);}};
   int nx[16][8],PA[8][8],PB[4][8],hA[8][4],hB[4][4],ga[8],gb[4],rl[32];bool held[64]={};
   {mt19937 g(seed+31337);uniq(nx,memo?16:2,g);}
   {mt19937 g(seed*2+rev+7070707);uniq(PA,8,g);uniq(PB,4,g);auto bal=[&](int*p,int m){for(int i=0;i<m;i++)p[i]=i<m/2;shuffle(p,p+m,g);};bal(ga,8);bal(gb,4);
    for(auto&x:hA)bal(x,4);for(auto&x:hB)bal(x,4);bal(rl,32);
    if(!memo){bool ok;do{fill(held,held+64,false);int s=0,cb[4]={};for(int i=0;i<8;i++){int c[4]={0,1,2,3};shuffle(c,c+4,g);held[i*4+c[0]]=1;s+=ga[i]^gb[c[0]];cb[c[0]]++;}ok=s==4;for(int v:cb)ok&=v==2;}while(!ok);}} // 첫 자극마다 둘째 하나를 뺀다. 답은 반반
   int pt[8][2][8],same[8]={},y5[8];if(memo){Net m(seed,N,16);wire(m,seed,type);ports(m,seed,4);mt19937 g(seed+578654); // F7-U1의 경험 32가지
    for(int t=0;t<2;t++){auto p=m.pat[t][0],alt=pt[1][t];copy(p,p+8,pt[0][t]);copy(p,p+8,alt);do shuffle(alt,alt+8,g);while(inner_product(p,p+8,alt,0)!=2);}
    for(int j=2;j<8;j++)for(int t=0;t<2;t++){bool ok;do{copy(pt[0][t],pt[0][t]+8,pt[j][t]);shuffle(pt[j][t],pt[j][t]+8,g);ok=1;for(int l=0;l<j;l++)ok&=!equal(pt[j][t],pt[j][t]+8,pt[l][t]);}while(!ok);}
    mt19937 h(seed+31337);int ix[8];iota(ix,ix+8,0);shuffle(ix,ix+8,h);for(int k=0;k<4;k++)same[ix[k]]=1;y5[0]=rev;y5[1]=seed%2;for(int j=2;j<8;j++)y5[j]=(seed*7+j*5+rev*(j%2))/2%2;}
   int PC[4][8],FS[2][8],gc[4];{mt19937 h(seed*5+rev+99);uniq(PC,4,h);for(int k=0;k<4;k++)gc[k]=k<2;shuffle(gc,gc+4,h);for(int k=0;k<2;k++){bool ok;do{four(FS[k],h);ok=!equal(FS[k],FS[k]+8,nx[0])&&!equal(FS[k],FS[k]+8,nx[1])&&(!k||!equal(FS[1],FS[1]+8,FS[0]));}while(!ok);}} // 두 단계: 셋째 자극과 끝 장면
   int PS[24][8],dur[3],uA[4][4],g5[12];if(uw){mt19937 g(seed*2+rev+8080808),h(seed*3+type+9090);uniq(PS,24,g);for(int&d:dur)d=WD!=33?3+h()%4:3+h()%2; // F7-U5의 두 세계
    for(auto&x:uA){int p[4]={0,0,1,1};shuffle(p,p+4,g);copy(p,p+4,x);}int pp[3][4];for(auto&p:pp){iota(p,p+4,0);shuffle(p,p+4,g);}for(int k=0;k<4;k++)g5[4+k]=g5[8+k]=k<2;shuffle(g5+4,g5+8,g);shuffle(g5+8,g5+12,g);
    if(WD==33)for(int b=0;b<64;b++)held[b]=(pp[0][b/16]+pp[1][b/4%4]+pp[2][b%4])%4==0;}
   vector<vector<Pat>> pr(WD==8?PRC:0);{mt19937 h(seed*7+rev+31);for(auto&p:pr)for(int k=0;k<LEN;k++){Pat x;do four(x.data(),h);while(k&&x==p[k-1]);p.push_back(x);}} // 무작위 과정
   auto scene=[&](int b,int*s){int A=b/4,B=b%4;if(memo){copy(nx[2*A+(y5[A]^(B/2)^(B%2))],nx[2*A+(y5[A]^(B/2)^(B%2))]+8,s);return;}
    if(WD==33){for(int q=0;q<8;q++)s[q]=q<4?uA[b/16][q]:q<6?(q&1)^g5[4+b/4%4]:(q&1)^g5[8+b%4];return;}
    int z=WD==4?rl[b]:ga[A]^gb[B];if(WD==45){for(int q=0;q<8;q++)s[q]=q<4?(q&1)^z:hA[A][q-4];return;}for(int q=0;q<8;q++)s[q]=halves?(q<4?hA[A][q]:hB[B][q-4]):nx[z][q];};
   // ---------- 회로 ----------
   mt19937 g(seed*31+rev*7+type);auto U=[&]{return g()/4294967296.f;};
   float act[N]={},th[N];int sl[N][2];{mt19937 q(seed+999);for(int i=0;i<N;i++){q();sl[i][0]=q()%8;sl[i][1]=q()%8;th[i]=ceil(bp->th[i]);}}
   vector<Same> rs(NH*ID);for(auto&y:rs)y.c=g()%N;
   struct Heard{int z;float age;};vector<vector<Heard>> al(NH);vector<long> last(NH*ID,-100000);long T=0,off=0;float sc[8],now=0; // al: 아직 자취가 남은 자극과 그 나이(로그)
   // 바탕: 배우지 않는 세포 512개. 이웃 32개에서 셋만 켜지고 자취가 남는다
   int cur[8]={};bool any0=false;auto tick=[&](const int*in){T++;if(in)off=T,copy(in,in+8,cur),any0=true;for(int b=0;b<N;b+=POOL){int id[8];float ky[8];int m=0;for(int i=b;i<b+POOL;i++){act[i]*=LA;if(in&&n.in[i]>=0){if(in[n.in[i]])act[i]+=1-LA;continue;}float v=in?2*(in[sl[i][0]]+in[sl[i][1]]-1):0;if(v<1)continue;float q=v-th[i]+i*1e-5f;
      if(m<K||q>ky[m-1]){int z=m<K?m++:K-1;while(z>0&&ky[z-1]<q)ky[z]=ky[z-1],id[z]=id[z-1],z--;ky[z]=q;id[z]=i;}}for(int z=0;z<m;z++)act[id[z]]+=1-LA;}};
   // REC 0: N1의 알아보기. 이웃마다 가장 닮은 하나만 켜진다. 닮은 것이 없으면 조용한 세포가 지금 활동을 담는다
   // REC 1: 만남 세포와 같은 세포와 규칙. 감각 줄의 켜짐 8, 꺼짐 8을 받고 이웃 64개에서 가장 먼저 문턱에 닿은 하나만 켜진다
   vector<float> wr(NH*ID*16);{mt19937 q(seed*43+rev+type);normal_distribution<float> G(0,1);for(float&v:wr)v=WR*(1+.05f*G(q));}
   auto kin=[&](bool L){for(int h=0;h<NH;h++){const int z0=h*ID;if(any0){vector<float> V(ID,0);bool done=false;vector<float> d(ID,0);for(int z=0;z<ID;z++)for(int k=0;k<8;k++)d[z]+=wr[(z0+z)*16+(cur[k]?k:k+8)];for(int t=0;t<200&&!done;t++)for(int z=0;z<ID;z++)if((V[z]+=.01f*d[z])>=1)done=true;
      if(done){int b=z0+(max_element(V.begin(),V.end())-V.begin());rs[b].on=1;last[b]=off;if(L)for(int k=0;k<8;k++)wr[b*16+k]+=.1f*((cur[k]>0)-wr[b*16+k]),wr[b*16+8+k]+=.1f*((cur[k]==0)-wr[b*16+8+k]);}}
     al[h].clear();for(int z=z0;z<z0+ID;z++)if(T-last[z]<=W&&rs[z].on)al[h].push_back({z,logf(T-last[z]+T0)});}};
   auto sense=[&](bool L){if(REC){kin(L);return;}static double ps[3*N+1];for(int i=0;i<3*N;i++)ps[i+1]=ps[i]+act[i%N]*act[i%N];auto field=[&](int c){return sqrtf(max(1e-30,ps[c+REACH+N+1]-ps[c-REACH+N]));};
    for(int h=0;h<NH;h++){int best=-1;float bm=BM;const int z0=h*ID,z1=z0+ID;for(int z=z0;z<z1;z++){auto&y=rs[z];if(!y.on)continue;float d=0;for(int q=0;q<y.m;q++)d+=y.w[q]*act[y.j[q]];d*=y.A0/field(y.c)/y.ww;d=min(d,1/max(d,1e-6f));if(d>bm)bm=d,best=z;}
     if(L){for(int z=z0;z<z1;z++){auto&y=rs[z];if(!y.on||z==best)continue;y.life-=1/(IL*(1+y.use));if(y.life<=0){y.on=0;last[z]=-100000;}}
      if(best>=0)rs[best].life=1,rs[best].use++;
      else for(int t=0;t<200;t++){int f=z0+g()%ID;auto&y=rs[f];if(y.on)continue;vector<pair<float,int>> v;static int st[N],stamp=0;stamp++;float fc=field(y.c);for(int q=0;q<CAN;q++){int j=((y.c+(int)(g()%(2*REACH+1))-REACH)%N+N)%N;if(st[j]!=stamp&&act[j]>.05f*fc)st[j]=stamp,v.push_back({act[j],j});}
       if(v.size()<3)break;sort(v.rbegin(),v.rend());y.m=min((int)v.size(),KS);y.ww=0;for(int q=0;q<y.m;q++)y.j[q]=v[q].second,y.w[q]=v[q].first,y.ww+=v[q].first*v[q].first;y.A0=fc;y.on=1;y.life=1;y.use=0;best=f;break;}}
     if(best>=0)last[best]=off;al[h].clear();for(int z=z0;z<z1;z++)if(T-last[z]<=W&&rs[z].on)al[h].push_back({z,logf(T-last[z]+T0)});}};
   // ---------- 만남: 세포 한 종류, 규칙 하나 ----------
   // 들어오는 선: 알아보는 세포 x 지나온 시간의 칸. 이웃마다 이어진 WIN칸만 듣는다. 나가는 선: 결과 줄의 켜짐 8, 꺼짐 8
   const int NX=NH*ID*TB;static vector<float> wi,wo; // wi[선][세포]
   wi.assign((size_t)NM*NX,0);wo.assign(NM*16,W0);auto tap=[&](int m,int b){int b0=(m/NS)%(TB-WIN+1);return b>=b0&&b<b0+WIN;};
   {mt19937 q(seed*41+rev*5+type+3);normal_distribution<float> G(0,1);for(int m=0;m<NM;m++){for(int i=0;i<NX;i++)if(tap(m,i%TB)){q();wi[(size_t)i*NM+m]=max(0.f,W0*(1+.2f*G(q)));}for(int k=0;k<8;k++)q();}}
   // 옆으로 이어지는 연결 side[z][j]: 알아보는 세포 z와 같은 이웃의 j. 온 자극(xb)이 이어진 자극도 약하게 켠다(xs). 배울 때는 온 것만 쓴다
   static vector<float> side;side.assign(NH*ID*ID,0);static vector<vector<int>> own;own.assign(NM,{});vector<int> used(NM,0);vector<pair<int,float>> x,xb;vector<int> won;normal_distribution<float> GN(0,1);float pre[16]={};auto look=[&]{x.clear();for(int h=0;h<NH;h++)for(auto&a:al[h])x.push_back({a.z*TB+min(TB-1,max(0,(int)((a.age-1.39f)/(2.7f/TB)))),1.f});xb=x;
    if(LAT>0)for(auto&a:xb){int z=a.first/TB,b=a.first%TB,h=z/ID;for(int j=0;j<ID;j++){float v=side[z*ID+j];if(v<=LTH)continue;int j2=j;if(SHF){vector<int> on;for(int q=0;q<ID;q++)if(rs[h*ID+q].on)on.push_back(q);j2=on[(find(on.begin(),on.end(),j)-on.begin()+SHF)%on.size()];}if(h*ID+j2!=z)x.push_back({(h*ID+j2)*TB+b,min(1.f,LAT*v)});}}};
   // 떠올리기: 온 것과 반쯤 맞고 결과도 맞은(HF 넘게) 세포가 제가 듣던 자극을 되짚어 켠다. 온 자극의 연결은 같은 규칙으로 바뀐다: 함께 켜진 자극 쪽은 세지고 나머지는 약해진다
   vector<int> lab(NH*ID,-1);int cb=-1;
   struct Sc{string n;int kind;float c,g,p,r;vector<float> sd,th,m1,m2;double cnt=0,ev=0;};vector<Sc> SS;auto add=[&](string n,int k,float c,float g,float p,float r){SS.push_back({n,k,c,g,p,r});};
   for(float c:{.2f,.4f})add("fixed",0,c,0,0,0);
   for(float c:{0.f,.1f,.2f,.3f})for(float gg:{.03f,.1f})add("pool",0,c,gg,0,0);
   for(float p:{.001f,.003f})for(float c:{.2f,.6f})add("own rate",1,c,0,p,.3);
   for(float p:{.001f,.003f})for(float c:{.2f,.6f})add("own rate+pool",1,c,.03,p,.3);
   for(float p:{1.f,2.f,4.f})for(float c:{.2f,.6f})add("layer rate",3,c,0,p,.003);
   for(float p:{1.f,2.f,4.f})for(float c:{.2f,.6f})add("layer rate+pool",3,c,.03,p,.003);
   for(auto&s:SS)s.sd.assign(NH*ID*ID,0),s.th.assign(NM,s.c),s.m1.assign(NM,.1),s.m2.assign(NM,.1*s.c/max(.1f,s.p));long evn=0;
   auto multi=[&](const int*l){for(int z=0;z<NH*ID;z++)if(last[z]==off&&rs[z].on)lab[z]=cb;static vector<char> hs;hs.assign(NX,0);for(auto&a:xb)hs[a.first]=1;vector<float> D(NM,0),a(NM,0),e(NM,0);for(auto&q:xb)for(int m=0;m<NM;m++)D[m]+=wi[(size_t)q.first*NM+m];
     float am=1e-6,em=1e-6;for(int m=0;m<NM;m++){if(!used[m])continue;float tt=0,f=0;for(int i:own[m])tt+=wi[(size_t)i*NM+m];if(tt<=0)continue;for(int k=0;k<8;k++)f+=(wo[m*16+k]-wo[m*16+8+k])*(l[k]?1:-1)/8;f=max(0.f,f);a[m]=min(1.f,D[m]/tt)*f;e[m]=D[m]*f;am=max(am,a[m]);em=max(em,e[m]);}
     vector<char> iw(NM,0);for(int m:won)iw[m]=1;vector<int> oa,oe;for(int m=0;m<NM;m++)if(!iw[m]&&a[m]>0)oa.push_back(m);oe=oa;sort(oa.begin(),oa.end(),[&](int p,int q){return a[p]>a[q];});sort(oe.begin(),oe.end(),[&](int p,int q){return e[p]>e[q];});
     evn++;static vector<float> td;for(auto&s:SS){td.assign(NX,0);auto put=[&](int m){for(int i:own[m])td[i]=max(td[i],wi[(size_t)i*NM+m]);};
      {vector<pair<float,int>> o;for(int m=0;m<NM;m++)if(used[m]){float e=a[m]-s.th[m];if(a[m]>0&&e>0)o.push_back({e,m});}sort(o.rbegin(),o.rend());vector<char> fi(NM,0);int k=0;for(auto&x:o){if(x.first<=s.g*k)break;k++;fi[x.second]=1;put(x.second);}if(evn>1024)s.cnt+=k,s.ev++;
       if(s.kind==3){float q=max(0.f,s.th[0]+s.r*(min<float>(k,3*s.p)-s.p)/s.p);fill(s.th.begin(),s.th.end(),q);}for(int m=0;m<NM;m++)if(used[m]){if(s.kind==1)s.th[m]=max(0.f,s.th[m]+s.r*(fi[m]-s.p));if(s.kind==2)s.m1[m]+=s.r*(a[m]-s.m1[m]),s.m2[m]+=s.r*(a[m]*a[m]-s.m2[m]),s.th[m]=s.p*s.m2[m]/max(1e-4f,s.m1[m]);}}
      for(auto&x:xb){int z=x.first/TB,b=x.first%TB,h=z/ID;for(int j=0;j<ID;j++)if(h*ID+j!=z){int q=(h*ID+j)*TB+b;s.sd[z*ID+j]+=LE*((hs[q]?0:td[q])-s.sd[z*ID+j]);}}}};
   auto recall=[&](const int*l){static vector<float> td;td.assign(NX,0);static vector<char> has;has.assign(NX,0);for(auto&a:xb)has[a.first]=1;
    vector<float> D(NM,0);for(auto&a:xb){const float*w=&wi[(size_t)a.first*NM];for(int m=0;m<NM;m++)D[m]+=w[m];}
    int nr=0;if(WAV){vector<char> tired(NM,0);for(int m:won)tired[m]=1;vector<float> E(NM);for(int m=0;m<NM;m++){float f=0;for(int k=0;k<8;k++)f+=(wo[m*16+k]-wo[m*16+8+k])*(l[k]?1:-1);E[m]=(MUL?D[m]*max(0.f,f/8):D[m]+BR*f)+NOI*W0*50*GN(g);}
     for(int b=0;b<NM;b+=NS)for(int v=0;v<WAV;v++){int q=-1;for(int m=b;m<b+NS;m++)if(!tired[m]&&E[m]*DT*60>=1&&(q<0||E[m]>E[q]))q=m;if(q<0)break;
      if(TW==2){tired[q]=1;nr++;if(used[q])for(auto&a:xb){int c=a.first%TB,h=a.first/TB/ID;if(!tap(q,c))continue;int j=-1;float bv=0;for(int z=h*ID;z<h*ID+ID;z++)if(float w=wi[(size_t)(z*TB+c)*NM+q];w>bv)bv=w,j=z;if(j>=0&&j*TB+c!=a.first)td[j*TB+c]+=1;}}else if(TW){tired[q]=1;const int b0=(q/NS)%(TB-WIN+1);if(used[q])for(int z=0;z<NH*ID;z++)for(int i=z*TB+b0;i<z*TB+b0+WIN;i++)td[i]+=wi[(size_t)i*NM+q];}else if(RIN){tired[q]=1;for(int i:own[q])td[i]=max(td[i],wi[(size_t)i*NM+q]);}else{for(int m=b;m<b+NS;m++)if(!tired[m]&&E[m]*DT*60>=1)for(int i:own[m])td[i]=max(td[i],wi[(size_t)i*NM+m]);break;}}}
    else for(int m=0;m<NM;m++){if(!used[m]||D[m]<1)continue;float d=D[m],t=0,f=0;auto w=[&](int i){return wi[(size_t)i*NM+m];};for(int i:own[m])t+=w(i);if(t<=0)continue;for(int k=0;k<8;k++)f+=(wo[m*16+k]-wo[m*16+8+k])*(l[k]?1:-1)/8;float a=min(1.f,d/t)*max(0.f,f);if(a>=HF)for(int i:own[m])td[i]=max(td[i],min(1.f,a*w(i)*2));}
    if(TW==2)for(float&v:td)v/=max(1,nr);if(TW==1){for(auto&a:xb){int z=a.first/TB,b=a.first%TB,h=z/ID,best=-1;float bv=0;for(int j=0;j<ID;j++)if(int q=(h*ID+j)*TB+b;h*ID+j!=z&&!(has[q]&1)&&(td[q]*(1+NOI*GN(g)))>bv)bv=td[q],best=j;for(int j=0;j<ID;j++)if(h*ID+j!=z)side[z*ID+j]+=LE*((j==best)-side[z*ID+j]);}return;}
    for(auto&a:xb){int z=a.first/TB,b=a.first%TB,h=z/ID;for(int j=0;j<ID;j++)if(h*ID+j!=z){int q=(h*ID+j)*TB+b;side[z*ID+j]+=LE*((has[q]?0:td[q])-side[z*ID+j]);}}};
   // 켜지기: 들어온 것이 쌓여 문턱 1을 넘으면 켜진다. 누가 켜지면 억제 세포가 다음 틱에 이웃을 누른다(INH). l이 있으면 결과가 되돌아온다
   // GAM: 예상(pre)이 결과 줄을 미리 누른다. 남은 줄(ev)만 되돌아오고, 남은 합이 RT보다 작을수록 억제가 덜 풀린다
   auto run=[&](const int*l){float ev[16],gate=0;if(l){float res=0;for(int k=0;k<16;k++){ev[k]=max(0.f,(k<8?l[k]>0:l[k-8]==0)-GAM*pre[k]);res+=ev[k];}if(GAM>0&&won.size())gate=GI*max(0.f,1-res/RT);}won.clear();
    vector<float> d(NM);for(auto&a:x){const float*w=&wi[(size_t)a.first*NM],v=a.second;for(int m=0;m<NM;m++)d[m]+=w[m]*v;}for(int m=0;m<NM;m++){if(l){float f=0;for(int k=0;k<8;k++)f+=(wo[m*16+k]-wo[m*16+8+k])*(ev[k]-ev[8+k]);d[m]+=BETA*f-gate;}d[m]+=NOI*W0*50*GN(g);}
    for(int b=0;b<NM;b+=NS){vector<float> V(NS,0);vector<char> on(NS,0);bool held=false;for(int t=0;t<60&&!held;t++){bool any=false;for(int i=0;i<NS;i++)if(!on[i]&&(V[i]+=DT*max(0.f,d[b+i]))>=1)on[i]=1,won.push_back(b+i),any=true;held=any&&INH;}}};
   auto say=[&]{look();run(0);fill(sc,sc+8,0.f);fill(pre,pre+16,0.f);for(int m:won)for(int k=0;k<16;k++)pre[k]+=wo[m*16+k]/won.size();for(int m:won)for(int k=0;k<8;k++)sc[k]+=wo[m*16+k]-wo[m*16+8+k];
    if(PICK){float lo=*min_element(sc,sc+8);bool any=false;for(int q=1;q<8;q++)any|=sc[q]!=sc[0];for(float&v:sc)v=any?v-lo+1e-3f:0;}};
   auto top=[&]{Pat u{};int ix[8];iota(ix,ix+8,0);stable_sort(ix,ix+8,[&](int p,int q){return sc[p]>sc[q];});for(int q=0;q<(PICK?4:8);q++)u[ix[q]]=sc[ix[q]]>0;return u;}; // PICK 1: 큰 순서로 넷. 0: 켜짐과 꺼짐이 서로 누름
   bool isS=false;double st[2][3]={}; // 답 장면에서 맞혔을 때와 틀렸을 때: 사건 수, 바뀐 양, 켜진 세포
   // 규칙: 켜진 세포의 연결은 상대가 켜졌으면 1 쪽으로, 아니면 0 쪽으로 ETA만큼 간다. 들어오는 연결과 나가는 연결에 똑같다
   auto learn=[&](const int*s){say();Pat u=top();const bool bad=!equal(u.begin(),u.end(),s);x=xb;run(s);multi(s);static vector<float> xv;xv.assign(NX,0);for(auto&a:xb)xv[a.first]=1;double dw=0;
    for(int m:won){used[m]++;float*o=&wo[m*16];const int b0=(m/NS)%(TB-WIN+1);for(int z=0;z<NH*ID;z++)for(int i=z*TB+b0;i<z*TB+b0+WIN;i++){float&w=wi[(size_t)i*NM+m];float e=ETA*(xv[i]-w);w+=e;dw+=fabs(e);}own[m].clear();for(int z=0;z<NH*ID;z++)for(int i=z*TB+b0;i<z*TB+b0+WIN;i++)if(wi[(size_t)i*NM+m]>.3f)own[m].push_back(i);for(int k=0;k<8;k++)o[k]+=ETA*((s[k]>0)-o[k]),o[8+k]+=ETA*((s[k]==0)-o[8+k]);}
    if(isS)st[bad][0]++,st[bad][1]+=dw,st[bad][2]+=won.size();};
   // ---------- 겪기 ----------
   auto event=[&](const int*s,bool L){sense(L);if(L)learn(s);};auto hold=[&](const int*s,int t){while(t-->0)tick(s);};
   auto J=[&](int t){return JIT>0?max(1,(int)lround(t*(1+JIT*(2*U()-1)))):t;};auto give=[&](const int*s,int t,bool L){event(s,L);hold(s,J(t));};
   auto guess=[&]{sense(0);say();return top();};
   auto cues=[&](int b,bool L){if(uw){int id[3]={WD==33?b/16:b/4,WD==33?8+b/4%4:8+b%4,16+b%4};for(int k=0;k<(WD==33?3:2);k++){event(PS[id[k]],L);if(k)for(int z=0;z<NH*ID;z++)if(last[z]==off&&rs[z].on)lab[z]=id[k-1];cb=id[k];hold(PS[id[k]],dur[k]);}hold(0,SIL);return;}
    int p[2][8];copy(PA[b/4],PA[b/4]+8,p[0]);copy(PB[b%4],PB[b%4]+8,p[1]);if(memo)for(int q=0;q<8;q++)p[0][q]=pt[b/4][0][q]^(b%4/2),p[1][q]=pt[b/4][1][q]^(b%4%2);
    if(FLIP>0)for(auto&x:p)if(U()<FLIP){int u,v;do u=g()%8,v=g()%8;while(x[u]==x[v]);swap(x[u],x[v]);}
    give(p[0],4,L);if(GL)give(same,GL,L);give(p[1],6,L);hold(0,SIL?J(SIL):0);};
   // 두 단계의 뒤쪽. mid 0 실제 중간, 1 비움, 2 스스로 떠올린 것, 3 틀린 중간
   auto rest=[&](int b,int c,int mid,bool L){int s[8];Pat m;scene(b,s);if(mid==2)m=guess();else copy(mid==3?nx[!(ga[b/4]^gb[b%4])]:s,(mid==3?nx[!(ga[b/4]^gb[b%4])]:s)+8,m.begin());if(mid!=1)event(m.data(),L);hold(mid==1?0:m.data(),4);event(PC[c],L);hold(PC[c],6);hold(0,SIL);};
   auto fin=[&](int b,int c){return FS[ga[b/4]^gb[b%4]^gc[c]];};
   auto test=[&](int lim){float sa[N];copy(act,act+N,sa);auto sh=al;auto sl2=last;long sT=T,so=off;int rc[8]={};auto back=[&]{copy(sa,sa+N,act);al=sh;last=sl2;T=sT;off=so;};
    int nu=0;for(int v:used)nu+=v>0;auto out=[&](const char*k,double x,double y){printf("%d,%d,%d,%d,%s,%.4f,%.4f,%d",seed,type,rev,lim,k,x,y,nu);for(auto&a:st)printf(",%.0f,%.3f,%.3f",a[0],a[1]/max(1.,a[0]),a[2]/max(1.,a[0]));double g2[2][2]={};if(uw)for(int a=0;a<8;a++)for(int b=0;b<8;b++)if(rc[a]!=rc[b])g2[ga[a]==ga[b]][0]+=side[rc[a]*ID+rc[b]],g2[ga[a]==ga[b]][1]++;printf(",%.4f,%.4f\n",g2[1][0]/max(1.,g2[1][1]),g2[0][0]/max(1.,g2[0][1]));};mt19937 tg(seed);int s[8];auto hit=[&](const int*s){Pat u=guess();return equal(u.begin(),u.end(),s);};
    if(WD==8){double w[2]={};for(auto&p:pr)for(int own=0;own<2;own++){bool ok=1;Pat x;for(int k=0;k<LEN;k++){if(k<2||!own)x=p[k];if(k>=2){Pat u=guess();bool e=u==p[k];ok=own?ok&&e:e;w[own]+=ok;if(own)x=u;}event(x.data(),0);hold(x.data(),4);}hold(0,SIL);}out("proc",w[0]/PRC/(LEN-2),w[1]/PRC/(LEN-2));back();return;}
    if(step){const char*nm[]={"real","none","own","wrong"};for(int mid=0;mid<4;mid++){if(WD==66&&mid!=1)continue;double w[2]={},m[2]={};vector<int> od(128);iota(od.begin(),od.end(),0);mt19937 tg(seed);shuffle(od.begin(),od.end(),tg);for(int k:od){int b=k/4;cues(b,0);rest(b,k%4,mid,0);int*f=fin(b,k%4);w[held[b]]+=hit(f);m[held[b]]++;hold(f,4);}out(nm[mid],w[0]/m[0],w[1]/m[1]);back();}return;}
    vector<int> od;for(int r=0;r<(uw?1:2);r++)for(int b=0;b<nB;b++)od.push_back(b);shuffle(od.begin(),od.end(),tg);double w[2]={},m[2]={},bl[8]={};
    for(int b:od){cues(b,0);bool e;{Pat u=guess();scene(b,s);e=equal(u.begin(),u.end(),s);if(uw){auto v=al[0];sort(v.begin(),v.end(),[](auto&p,auto&q){return p.age<q.age;});if(v.size()>1)rc[b/4]=v[1].z;}}w[held[b]]+=e;m[held[b]]++;if(SEQ)bl[b/(4*SEQ)]+=e;hold(s,4);}back();
    if(SEQ)for(int k=0;k<8/SEQ;k++)out(("block"+to_string(k+1)).c_str(),bl[k]/(8.*SEQ),0);else out("all",w[0]/m[0],memo?0:w[1]/m[1]);};
   long seen=0;for(int lim:{16,64,128,256,1024,4096}){if(lim>CAP)break;for(;seen<lim*8L;seen++){int s[8];
     if(JUNK>0&&U()<JUNK)for(int e=0;e<3;e++){four(s,g);event(s,1);hold(s,4);}
     if(WD==8){for(auto&x:pr[g()%PRC])event(x.data(),1),hold(x.data(),4);hold(0,SIL);continue;}
     int b;do b=g()%nB;while(held[b]);if(SEQ){int nb=8/SEQ,k=min<long>(nb-1,seen*nb/(CAP*8L));b=4*k*SEQ+g()%(4*SEQ);}cues(b,1);
     if(step){int c=g()%4;rest(b,c,WD==66,1);int*f=fin(b,c);event(f,1);hold(f,4);continue;}
     scene(b,s);isS=1;event(s,1);isS=0;hold(s,4);}test(lim);for(auto&a:st)fill(a,a+3,0.);}
   for(auto&s:SS){double v[2][2]={},n[2][2]={};for(int z=0;z<NH*ID;z++)for(int j=0;j<ID;j++){int q=z/ID*ID+j,a=lab[z],b=lab[q];if(q==z||a<0||b<0||a==b||(a<8)!=(b<8))continue;auto gp=[&](int s){return s<8?ga[s]:gb[s-8];};v[a>=8][gp(a)==gp(b)]+=s.sd[z*ID+j];n[a>=8][gp(a)==gp(b)]++;}
     double mt=0;int nt=0;for(int m=0;m<NM;m++)if(used[m])mt+=s.th[m],nt++;printf("SC %s start %g g %g p %g|%f %f %f %f %f %f\n",s.n.c_str(),s.c,s.g,s.p,v[0][1]/n[0][1],v[0][0]/n[0][0],v[1][1]/n[1][1],v[1][0]/n[1][0],s.cnt/max(1.,s.ev),mt/max(1,nt));}}delete bp;delete np;}}
