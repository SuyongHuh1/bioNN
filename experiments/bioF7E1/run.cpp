// F7-N1. 알아보는 세포, 자취, 외우는 무리와 넓히는 무리.
// 활동 기록, 되감기, 거꾸로 가는 신호, 두 번 겪기가 없다. 겪는 동안 활동을 지우지 않고 경험의 시작과 끝을 알려 주지 않는다.
// 회로는 F7-N1의 run.cpp 그대로다. 시험지(exam.h)를 읽는 WD 9와 줄을 나눠 세는 채점만 더했다
#include "../bioF7L1/common.h"
#include <array>
#include "exam.h"
map<string,double> P{{"WD",1},{"CAP",256},{"SEQ",0},{"GL",0},{"SIL",12},{"JIT",0},{"FLIP",0},{"JUNK",0},{"PRC",8},{"LEN",8},
 {"NH",8},{"ID",64},{"MC",128},{"DUO",1},{"EXT",1},{"ML",1000},{"W",50},{"TAU",15},{"TOL",.3},{"TG",.4},{"P1",.4},{"P3",0},{"XW",1},{"XM",2},{"XD",3},{"XG",0}};
typedef array<int,8> Pat;
struct Same{int on=0,m=0,c=0,j[32];float w[32],ww=0,A0=1,life=0,use=0;};                       // 알아보는 세포: 자극 하나
struct Arm{int z;float s;};                                                                       // 가지에 붙은 연결: 어느 알아보는 세포, 세기
struct Meet{int on=0,q=0,neg=0,nb=0;vector<Arm> br[3];float c[3]={},c0=0,ok=0,no=0,life=0;}; // 만남 세포: q번 줄이 켜질지(neg면 꺼질지)를 말함
int main(int argc,char**a){
 int seed=atoi(a[1]);for(int i=2;i+1<argc;i+=2){if(!P.count(a[i])){puts(a[i]);return 1;}P[a[i]]=atof(a[i+1]);}
 const int WD=P["WD"],CAP=P["CAP"],SEQ=P["SEQ"],GL=P["GL"],SIL=P["SIL"],PRC=P["PRC"],LEN=P["LEN"],NH=P["NH"],ID=P["ID"],MC=P["MC"],DUO=P["DUO"],EXT=P["EXT"];
 const float JIT=P["JIT"],FLIP=P["FLIP"],JUNK=P["JUNK"],ML=P["ML"],W=P["W"],TAU=P["TAU"],TOL=P["TOL"],TG=P["TG"],P1=P["P1"],P3=P["P3"];
 // 모든 실험에서 그대로 둔 값
 const float LA=.3,RF=.1,BM=.8,IL=600,BP=.3,SMAX=8,KC=.7,DROP=2,TS=3,FADE=.03,LL=10,RX=.85,CV=.8,T0=4;const int POOL=32,K=3,CAN=128,REACH=128,KS=32,KN=8,RN=3;
 for(int type:{0,5}){
  static Net*np;np=new Net(seed,N,16);Net&n=*np;wire(n,seed,type);if(!ports(n,seed,4))continue;fill(n.out,n.out+N,-1);
  Sim*bp=new Sim(n);{mt19937 g(seed+88800);int o[]={0,1,2,3};for(int b=0;b<8;b++){shuffle(o,o+4,g);for(int r:o){bp->run(n,r,28);for(int i=0;i<N;i++){int k=0;for(int t=4;t<28;t++)k+=bp->x[t+3][i];if(n.in[i]<0)bp->th[i]=clamp(bp->th[i]+.5f*(k/24.f-.15f),1.f,6.f);}}}}
  for(int rev:{0,1}){
   // ---------- 세계 ----------
   const bool memo=WD==5,step=WD==6||WD==66,uw=WD==22||WD==33,halves=WD==3||WD==22;Exam ex(seed,type,rev,P["XW"],P["XM"],P["XD"],P["XG"]);const bool X=WD==9;const int nB=X?ex.n:uw&&WD==33?64:32;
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
   int PS[24][8],dur[3],uA[4][4],g5[12];if(uw){mt19937 g(seed*2+rev+8080808),h(seed*3+type+9090);uniq(PS,24,g);for(int&d:dur)d=WD==22?3+h()%4:3+h()%2; // F7-U5의 두 세계
    for(auto&x:uA){int p[4]={0,0,1,1};shuffle(p,p+4,g);copy(p,p+4,x);}int pp[3][4];for(auto&p:pp){iota(p,p+4,0);shuffle(p,p+4,g);}for(int k=0;k<4;k++)g5[4+k]=g5[8+k]=k<2;shuffle(g5+4,g5+8,g);shuffle(g5+8,g5+12,g);
    if(WD==33)for(int b=0;b<64;b++)held[b]=(pp[0][b/16]+pp[1][b/4%4]+pp[2][b%4])%4==0;}
   if(X)copy(ex.held,ex.held+64,held);
   vector<vector<Pat>> pr(WD==8?PRC:0);{mt19937 h(seed*7+rev+31);for(auto&p:pr)for(int k=0;k<LEN;k++){Pat x;do four(x.data(),h);while(k&&x==p[k-1]);p.push_back(x);}} // 무작위 과정
   auto scene=[&](int b,int*s){if(X){ex.answer(b,s);return;}int A=b/4,B=b%4;if(memo){copy(nx[2*A+(y5[A]^(B/2)^(B%2))],nx[2*A+(y5[A]^(B/2)^(B%2))]+8,s);return;}
    if(WD==33){for(int q=0;q<8;q++)s[q]=q<4?uA[b/16][q]:q<6?(q&1)^g5[4+b/4%4]:(q&1)^g5[8+b%4];return;}
    int z=WD==4?rl[b]:ga[A]^gb[B];for(int q=0;q<8;q++)s[q]=halves?(q<4?hA[A][q]:hB[B][q-4]):nx[z][q];};
   // ---------- 회로 ----------
   mt19937 g(seed*31+rev*7+type);auto U=[&]{return g()/4294967296.f;};
   float act[N]={},th[N];int sl[N][2];{mt19937 q(seed+999);for(int i=0;i<N;i++){q();sl[i][0]=q()%8;sl[i][1]=q()%8;th[i]=ceil(bp->th[i]);}}
   vector<Same> rs(NH*ID);for(auto&y:rs)y.c=g()%N;vector<Meet> ms(NH*MC);
   struct Heard{int z;float age;};vector<vector<Heard>> al(NH);vector<long> last(NH*ID,-100000);long T=0,off=0;float sc[8],now=0; // al: 아직 자취가 남은 자극과 그 나이(로그)
   // 바탕: 배우지 않는 세포 512개. 이웃 32개에서 셋만 켜지고 자취가 남는다
   auto tick=[&](const int*in){T++;if(in)off=T;for(int b=0;b<N;b+=POOL){int id[8];float ky[8];int m=0;for(int i=b;i<b+POOL;i++){act[i]*=LA;if(in&&n.in[i]>=0){if(in[n.in[i]])act[i]+=1-LA;continue;}float v=in?2*(in[sl[i][0]]+in[sl[i][1]]-1):0;if(v<1)continue;float q=v-th[i]+i*1e-5f;
      if(m<K||q>ky[m-1]){int z=m<K?m++:K-1;while(z>0&&ky[z-1]<q)ky[z]=ky[z-1],id[z]=id[z-1],z--;ky[z]=q;id[z]=i;}}for(int z=0;z<m;z++)act[id[z]]+=1-LA;}};
   // 알아보기: 이웃마다 가장 닮은 하나만 켜진다. 닮은 것이 없으면 조용한 세포가 지금 활동을 담는다
   auto sense=[&](bool L){static double ps[3*N+1];for(int i=0;i<3*N;i++)ps[i+1]=ps[i]+act[i%N]*act[i%N];auto field=[&](int c){return sqrtf(max(1e-30,ps[c+REACH+N+1]-ps[c-REACH+N]));};
    for(int h=0;h<NH;h++){int best=-1;float bm=BM;const int z0=h*ID,z1=z0+ID;for(int z=z0;z<z1;z++){auto&y=rs[z];if(!y.on)continue;float d=0;for(int q=0;q<y.m;q++)d+=y.w[q]*act[y.j[q]];d*=y.A0/field(y.c)/y.ww;d=min(d,1/max(d,1e-6f));if(d>bm)bm=d,best=z;}
     if(L){for(int z=z0;z<z1;z++){auto&y=rs[z];if(!y.on||z==best)continue;y.life-=1/(IL*(1+y.use));if(y.life<=0){y.on=0;last[z]=-100000;for(int m=h*MC;m<(h+1)*MC;m++)for(auto&b:ms[m].br)for(size_t q=0;q<b.size();)if(b[q].z==z)b[q]=b.back(),b.pop_back();else q++;}}
      if(best>=0)rs[best].life=1,rs[best].use++;
      else for(int t=0;t<200;t++){int f=z0+g()%ID;auto&y=rs[f];if(y.on)continue;vector<pair<float,int>> v;static int st[N],stamp=0;stamp++;float fc=field(y.c);for(int q=0;q<CAN;q++){int j=((y.c+(int)(g()%(2*REACH+1))-REACH)%N+N)%N;if(st[j]!=stamp&&act[j]>.05f*fc)st[j]=stamp,v.push_back({act[j],j});}
       if(v.size()<3)break;sort(v.rbegin(),v.rend());y.m=min((int)v.size(),KS);y.ww=0;for(int q=0;q<y.m;q++)y.j[q]=v[q].second,y.w[q]=v[q].first,y.ww+=v[q].first*v[q].first;y.A0=fc;y.on=1;y.life=1;y.use=0;best=f;break;}}
     if(best>=0)last[best]=off;al[h].clear();for(int z=z0;z<z1;z++)if(T-last[z]<=W&&rs[z].on)al[h].push_back({z,logf(T-last[z]+T0)});}};
   // 가지 k가 기다리는 나이에 맞는 자극이면 켜진다. 가지 안은 아무나 하나, 가지끼리는 모두
   auto near=[&](Meet&y,int k,Heard&x){return fabs(x.age-y.c[k])<TOL;};
   auto fit=[&](Meet&y,int k,int h){for(auto&e:y.br[k])if(e.s>=TS)for(auto&x:al[h])if(x.z==e.z&&near(y,k,x))return true;return false;};
   auto miss=[&](Meet&y,int h,int&bad){if(fabs(now-y.c0)>TG)return 9;int k=0;for(int b=0;b<y.nb;b++)if(!fit(y,b,h))k++,bad=b;return k;}; // 맞지 않은 가지의 수. 고요함이 다르면 9
   auto sure=[&](Meet&y){return y.ok>=RN&&y.ok>=RX*(y.ok+y.no);};
   auto say=[&]{now=logf(T-off+T0);fill(sc,sc+8,0.f);for(int h=0;h<NH;h++){float mx[8]={},mn[8]={};for(int m=h*MC;m<(h+1)*MC;m++){auto&y=ms[m];int b;if(y.on&&!miss(y,h,b)){float cf=(y.ok+.5f)/(y.ok+y.no+1.5f);float&v=(y.neg?mn:mx)[y.q];v=max(v,cf);}}for(int q=0;q<8;q++)sc[q]+=max(0.f,mx[q]-mn[q])/NH;}};
   auto learn=[&](const int*s){now=logf(T-off+T0);for(int h=0;h<NH;h++){if(al[h].size()<2)continue;const int m0=h*MC,m1=m0+MC;bool cov[2][8]={},told[8]={};int wn[2][8];fill(wn[0],wn[0]+16,-1);vector<int> k0(MC),bb(MC);
     for(int m=m0;m<m1;m++){auto&y=ms[m];if(!y.on)continue;if(k0[m-m0]=miss(y,h,bb[m-m0]))continue;if(!y.neg&&y.ok>=RN)told[y.q]=1;int&w=wn[y.neg][y.q];if(w<0||y.ok-4*y.no>ms[w].ok-4*ms[w].no)w=m;}
     for(int m=m0;m<m1;m++){auto&y=ms[m];if(!y.on)continue;const bool hit=y.neg?!s[y.q]:s[y.q];
      if(int k=k0[m-m0]){y.life-=1/(ML*(1+y.ok));if(k==1){int b=bb[m-m0];auto&B=y.br[b];for(size_t e=0;e<B.size();e++){bool here=0;for(auto&x:al[h])here|=x.z==B[e].z&&near(y,b,x);if(!here)continue;B[e].s+=hit?1:-DROP;if(B[e].s<=0)B[e]=B.back(),B.pop_back(),e--;}}if(y.life<=0)y.on=0;continue;} // 조용했던 세포: 새로 뻗은 약한 연결만 시험한다
      if(wn[y.neg][y.q]==m)y.life=1;else if((y.life-=1/LL)<=0){y.on=0;continue;} // 경주
      y.ok*=1-FADE;y.no*=1-FADE;(hit?y.ok:y.no)++;
      for(int k=0;k<y.nb;k++){auto&B=y.br[k];for(auto&e:B)for(auto&x:al[h])if(x.z==e.z&&near(y,k,x)){e.s=min(SMAX,e.s+(hit?1:-DROP));if(hit)y.c[k]+=.05f*(x.age-y.c[k]);}for(size_t e=0;e<B.size();)if(B[e].s<=0)B[e]=B.back(),B.pop_back();else e++;if(B.empty())y.on=0;}
      if(y.ok+y.no>=KN&&y.ok<KC*(y.ok+y.no))y.on=0;if(hit&&y.on&&y.ok>=CV*(y.ok+y.no))cov[y.neg][y.q]=1;}
     for(int neg=0;neg<2;neg++)for(int q=0;q<8;q++)if(neg?!s[q]&&told[q]:s[q]){
      // 팔 뻗기: 가지 하나만 빈 믿을 만한 세포가 그 자리의 자극과 새로 이어 본다. 외우는 무리(짝수 이웃)는 뻗지 않는다
      if(EXT&&!(DUO&&h%2==0)){int best=-1,bz=0,bk=0;for(int m=m0;m<m1;m++){auto&y=ms[m];int b;if(!y.on||y.q!=q||y.neg!=neg||!sure(y)||(best>=0&&y.ok-2*y.no<=ms[best].ok-2*ms[best].no)||miss(y,h,b)!=1)continue;
        float bd=TOL;int z=-1;for(auto&x:al[h])if(fabs(x.age-y.c[b])<bd)bd=fabs(x.age-y.c[b]),z=x.z;bool have=0;for(auto&e:y.br[b])have|=e.z==z;if(z>=0&&!have)best=m,bz=z,bk=b;}if(best>=0)ms[best].br[bk].push_back({bz,1});}
      // 태어나기: 아무도 맞히지 못한 줄이면 최근 자극 하나나 둘을 골라 새 세포가 난다. 자리가 없으면 못 맞히는 세포가 비킨다
      if(!cov[neg][q]&&U()<BP){int f=-1;for(int t=0;t<60&&f<0;t++){int m=m0+g()%MC;if(!ms[m].on)f=m;}if(f<0){float w=1e9;for(int t=0;t<12;t++){int m=m0+g()%MC;auto&z=ms[m];float v=sure(z)?1e9:(z.ok+1)/(z.ok+z.no+1.5f)*z.life;if(v<w)w=v,f=m;}}if(f<0)continue;
       auto&y=ms[f];y=Meet();y.on=1;y.q=q;y.neg=neg;y.life=1;y.c0=now;float u=U();int want=u<P1?1:u<P1+P3?3:2;auto pool=al[h];
       while(y.nb<want&&pool.size()){double tot=0;for(auto&x:pool)tot+=exp(-exp(x.age)/TAU);double x=U()*tot;size_t p=0;for(;p+1<pool.size();p++){x-=exp(-exp(pool[p].age)/TAU);if(x<=0)break;}y.br[y.nb]={{pool[p].z,TS}};y.c[y.nb++]=pool[p].age;pool.erase(pool.begin()+p);}}}}};
   // ---------- 겪기 ----------
   auto event=[&](const int*s,bool L){sense(L);if(L)learn(s);};auto hold=[&](const int*s,int t){while(t-->0)tick(s);};
   auto J=[&](int t){return JIT>0?max(1,(int)lround(t*(1+JIT*(2*U()-1)))):t;};auto give=[&](const int*s,int t,bool L){event(s,L);hold(s,J(t));};
   auto top=[&]{Pat u{};int ix[8];iota(ix,ix+8,0);stable_sort(ix,ix+8,[&](int p,int q){return sc[p]>sc[q];});for(int q=0;q<4;q++)u[ix[q]]=sc[ix[q]]>0;return u;};auto guess=[&]{sense(0);say();return top();};
   auto cues=[&](int b,bool L){if(X){for(auto&x:ex.cue(b)){if(x.s)event(x.s,L);hold(x.s,x.t);}return;}if(uw){int id[3]={WD==33?b/16:b/4,WD==33?8+b/4%4:8+b%4,16+b%4};for(int k=0;k<(WD==33?3:2);k++)event(PS[id[k]],L),hold(PS[id[k]],dur[k]);hold(0,SIL);return;}
    int p[2][8];copy(PA[b/4],PA[b/4]+8,p[0]);copy(PB[b%4],PB[b%4]+8,p[1]);if(memo)for(int q=0;q<8;q++)p[0][q]=pt[b/4][0][q]^(b%4/2),p[1][q]=pt[b/4][1][q]^(b%4%2);
    if(FLIP>0)for(auto&x:p)if(U()<FLIP){int u,v;do u=g()%8,v=g()%8;while(x[u]==x[v]);swap(x[u],x[v]);}
    give(p[0],4,L);if(GL)give(same,GL,L);give(p[1],6,L);hold(0,SIL?J(SIL):0);};
   // 두 단계의 뒤쪽. mid 0 실제 중간, 1 비움, 2 스스로 떠올린 것, 3 틀린 중간
   auto rest=[&](int b,int c,int mid,bool L){int s[8];Pat m;scene(b,s);if(mid==2)m=guess();else copy(mid==3?nx[!(ga[b/4]^gb[b%4])]:s,(mid==3?nx[!(ga[b/4]^gb[b%4])]:s)+8,m.begin());if(mid!=1)event(m.data(),L);hold(mid==1?0:m.data(),4);event(PC[c],L);hold(PC[c],6);hold(0,SIL);};
   auto fin=[&](int b,int c){return FS[ga[b/4]^gb[b%4]^gc[c]];};
   auto test=[&](int lim){float sa[N];copy(act,act+N,sa);auto sh=al;auto sl2=last;long sT=T,so=off;auto back=[&]{copy(sa,sa+N,act);al=sh;last=sl2;T=sT;off=so;};
    int id=0,idl=0,mc=0,ln=0,good=0;for(auto&y:rs)id+=y.on,idl+=y.on*y.m;for(auto&y:ms)if(y.on){mc++;for(auto&b:y.br)ln+=b.size();good+=y.ok>=5&&y.ok>.9*(y.ok+y.no);}
    auto out=[&](const char*k,double x,double y){printf("%d,%d,%d,%d,%s,%.4f,%.4f,%d,%d,%d,%d,%d\n",seed,type,rev,lim,k,x,y,id,idl,mc,ln,good);};mt19937 tg(seed);int s[8];auto hit=[&](const int*s){Pat u=guess();return equal(u.begin(),u.end(),s);};
    if(WD==8){double w[2]={};for(auto&p:pr)for(int own=0;own<2;own++){bool ok=1;Pat x;for(int k=0;k<LEN;k++){if(k<2||!own)x=p[k];if(k>=2){Pat u=guess();bool e=u==p[k];ok=own?ok&&e:e;w[own]+=ok;if(own)x=u;}event(x.data(),0);hold(x.data(),4);}hold(0,SIL);}out("proc",w[0]/PRC/(LEN-2),w[1]/PRC/(LEN-2));back();return;}
    if(step){const char*nm[]={"real","none","own","wrong"};for(int mid=0;mid<4;mid++){if(WD==66&&mid!=1)continue;double w[2]={},m[2]={};vector<int> od(128);iota(od.begin(),od.end(),0);mt19937 tg(seed);shuffle(od.begin(),od.end(),tg);for(int k:od){int b=k/4;cues(b,0);rest(b,k%4,mid,0);int*f=fin(b,k%4);w[held[b]]+=hit(f);m[held[b]]++;hold(f,4);}out(nm[mid],w[0]/m[0],w[1]/m[1]);back();}return;}
    vector<int> od;for(int r=0;r<(uw||(X&&ex.W<=Exam::THREE)?1:2);r++)for(int b=0;b<nB;b++)od.push_back(b);shuffle(od.begin(),od.end(),tg);double w[2]={},m[2]={},bl[8]={},ul[2][2]={};
    for(int b:od){cues(b,0);bool e;{Pat u=guess();scene(b,s);e=equal(u.begin(),u.end(),s);ul[0][held[b]]+=equal(s,s+4,u.begin());ul[1][held[b]]+=equal(s+4,s+8,u.begin()+4);}w[held[b]]+=e;m[held[b]]++;if(SEQ)bl[b/(4*SEQ)]+=e;hold(s,4);}back();
    if(SEQ)for(int k=0;k<8/SEQ;k++)out(("block"+to_string(k+1)).c_str(),bl[k]/(8.*SEQ),0);else out("all",w[0]/m[0],memo?0:w[1]/m[1]);if(X)for(int k=0;k<2;k++)out(k?"low":"up",ul[k][0]/m[0],ul[k][1]/m[1]);};
   long seen=0;for(int lim:{16,64,128,256,1024,4096}){if(lim>CAP)break;for(;seen<lim*8L;seen++){int s[8];
     if(JUNK>0&&U()<JUNK)for(int e=0;e<3;e++){four(s,g);event(s,1);hold(s,4);}
     if(WD==8){for(auto&x:pr[g()%PRC])event(x.data(),1),hold(x.data(),4);hold(0,SIL);continue;}
     int b;do b=g()%nB;while(held[b]);if(SEQ){int nb=8/SEQ,k=min<long>(nb-1,seen*nb/(CAP*8L));b=4*k*SEQ+g()%(4*SEQ);}cues(b,1);
     if(step){int c=g()%4;rest(b,c,WD==66,1);int*f=fin(b,c);event(f,1);hold(f,4);continue;}
     scene(b,s);event(s,1);hold(s,4);}test(lim);}
  }delete bp;delete np;}}
