// 한 회로, 같은 시간표, 다른 필요. ./run 시드 GT [이름 값 ...]
// 묶기: A(0) g(GT) B(GT+7) -> Y(GT+16). 답은 g와 B의 xor라 A가 무엇이었는지는 쓸모없다. A와 B의 짝 여덟은 배우지 않고 남긴다
// 가르기: P(0) h(GT) k(GT+7) -> Z(GT+16). h와 k는 늘 같고 P만 답을 안다
#include "model.hpp"
struct Ep{array<int,4> c;int grp;};
int main(int c,char**v){int seed=stoi(v[1]),GT=stoi(v[2]);for(int i=3;i+1<c;i+=2){if(!P.count(v[i])){puts(v[i]);return 1;}P[v[i]]=atof(v[i+1]);}
 mt19937 q(seed*2+7070707);auto shuf=[&](auto&x){shuffle(x.begin(),x.end(),q);};vector<int> ga{0,0,0,0,1,1,1,1},gb{0,0,1,1},pb(8);shuf(ga);shuf(gb);
 bool ok;do{for(int i=0;i<8;i++)pb[i]=i%4;shuf(pb);int z=0;for(int a=0;a<8;a++)z+=ga[a]^gb[pb[a]];ok=z==4;}while(!ok);
 vector<Ep> W,H,Q;for(int a=0;a<8;a++)for(int b=0;b<4;b++)(pb[a]==b?H:W).push_back({{a,12+ga[a],8+b,18+(ga[a]^gb[b])},0});for(int x=0;x<2;x++)Q.push_back({{14+x,16,17,20+x},1});
 vector<int> role(22,0);for(int i=18;i<22;i++)role[i]=1;Net C(seed,22,role);State s=C.s0;vector<int> f;mt19937 ord(seed+714);const int T[4]={0,GT,GT+7,GT+16};
 auto sig=[&](const Ep&e,int t,int upto){u64 x=0;for(int k=0;k<upto;k++)if(t>=T[k]&&t<T[k]+3)x|=1ull<<e.c[k];return x;};
 auto test=[&](const vector<Ep>&E,const char*nm,int rep){mt19937 tg(seed+991);double ok=0,sil=0,m=0;const bool cont=P["CONT"]>=0;const int warm=cont?P["CONT"]:0,rest=P["REST"];State z;bool st=false;mt19937 so(seed+5555);vector<Ep> O=E;for(int r=0;r<rep+warm;r++){if(cont)shuffle(O.begin(),O.end(),so);for(auto&e:O){if(!cont||!st){z=s;z.g.seed(tg());st=true;}if(P["FA0"])for(auto&x:z.fa)x=0;for(int t=0;t<rest;t++)C.step(z,0,false,f);int n[2]={};const int lo=18+2*e.grp;for(int t=0;t<T[3]+6;t++){C.step(z,sig(e,t,3),false,f);if(t>=T[3]-4)for(int i:f){int k=i/C.SZ-lo;if(k==0||k==1)n[k]++;}}int y=e.c[3]-lo;if(r>=warm)ok+=n[y]>n[1-y],sil+=n[0]+n[1]==0,m++;}}
  printf("%d,%s,%.4f,%.4f,0\n",seed,nm,ok/m,sil/m);};
 try{for(int j=0;j<200;j++)C.step(s,0,true,f);vector<Ep> V=W;for(int k=0;k<(int)P["PN"];k++)V.insert(V.end(),Q.begin(),Q.end());
  for(int r=0;r<(int)P["RD"];r++){shuffle(V.begin(),V.end(),ord);for(auto&e:V){int L=T[3]+30+ord()%60;for(int t=0;t<L;t++)C.step(s,sig(e,t,4),true,f);}}
  test(W,"seen",4);test(H,"new",8);test(Q,"path",30);
  // 듣는 거리로 세 몫을 나눔. 자극 g,h,k,B의 세포에서 가장 가까운 3분의 1과 먼 3분의 1, 견줄 아무 3분의 1
  auto cells=[&](int ch){vector<int> o;for(int i=0;i<C.SZ;i++)o.push_back(ch*C.SZ+i);mt19937 tq(seed+ch);shuffle(o.begin(),o.end(),tq);return o;};
  bool mix=false;for(int i=1;i<C.N;i++)mix|=C.rch[i]!=C.rch[0];const int K=C.SZ/3;vector<char> part(C.N,0);
  if(mix){vector<char> M[3];for(auto&m:M)m.assign(C.N,0);for(int ch:{8,9,10,11,12,13,16,17}){auto o=cells(ch);for(int k=0;k<K;k++)M[2][o[k]]=1;stable_sort(o.begin(),o.end(),[&](int a,int b){return C.rch[a]<C.rch[b];});for(int k=0;k<K;k++)M[0][o[k]]=1,M[1][o[C.SZ-1-k]]=1;}
   for(int i=0;i<C.N;i++)part[i]=M[0][i]?1:M[1][i]?2:0;const char*nm[3][2]={{"new_nonear","path_nonear"},{"new_nofar","path_nofar"},{"new_norand","path_norand"}};for(int k=0;k<3;k++){C.mute=&M[k];test(H,nm[k][0],8);test(Q,nm[k][1],30);}C.mute=nullptr;}
  // 갈라진 정도: 같은 g를 부르는 A끼리 켜진 g 세포의 겹침, P 둘에서 켜진 h 세포의 겹침
  auto ov=[&](vector<Ep> E,const char*nm){mt19937 tg(seed+5);int n=E.size();vector<vector<double>> M(n,vector<double>(C.N,0));for(int j=0;j<n;j++)for(int r=0;r<10;r++){State z=s;z.g.seed(tg());for(int t=0;t<50;t++)C.step(z,0,false,f);for(int t=0;t<GT+7;t++){C.step(z,sig(E[j],t,2),false,f);if(t>=GT)for(int i:f)if(i/C.SZ==E[j].c[1])M[j][i]++;}}
   for(int w=0;w<(mix?3:1);w++){double S=0,m=0;for(int a=0;a<n;a++)for(int b=0;b<a;b++)if(E[a].c[1]==E[b].c[1]){double xy=0,x=0,y=0;for(int i=0;i<C.N;i++)if(!w||part[i]==w)xy+=M[a][i]*M[b][i],x+=M[a][i]*M[a][i],y+=M[b][i]*M[b][i];if(x*y>0)S+=xy/sqrt(x*y),m++;}printf("%d,%s%s,%.4f,0,0\n",seed,nm,w==1?"_near":w==2?"_far":"",m?S/m:0);}};
  ov(H,"ov_g");ov(Q,"ov_h");
 }catch(Burst&){printf("%d,burst,0,0,1\n",seed);}
}
