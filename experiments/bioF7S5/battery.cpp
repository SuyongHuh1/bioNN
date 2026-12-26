// S1과 W1의 문제 한 벌. 코드는 W1의 run.cpp 그대로. ./battery 시드 과제 [값 ...]
#include "model.hpp"
typedef array<int,3> E;struct Ep{vector<E> e;int ask=0;/*맞혀야 할 사건의 번호*/int grp=0;}; // e: 시각, 통로, 머묾
int main(int c,char**v){int seed=stoi(v[1]);string task=v[2];for(int i=3;i+1<c;i+=2){if(!P.count(v[i])){puts(v[i]);return 1;}P[v[i]]=atof(v[i+1]);}
 mt19937 q(seed*2+7070707);auto shuf=[&](auto&x){shuffle(x.begin(),x.end(),q);};vector<Ep> W,H;vector<int> role;int nS=0,nY=0,rounds=120,blocks=1;string say;
 auto conj=[&](int A,int B,int gapY,bool rnd,int outs,bool hold,int distract){vector<int> ga(A),gb(B);for(int i=0;i<A;i++)ga[i]=i<A/2;for(int i=0;i<B;i++)gb[i]=i<B/2;shuf(ga);shuf(gb);vector<int> y(A*B);for(int i=0;i<A*B;i++)y[i]=rnd?i%outs:ga[i/B]^gb[i%B];if(rnd)shuf(y);
  nS=A+B+distract;nY=outs;vector<char> h(A*B,0);if(hold){vector<int> pb(A);bool ok;do{for(int i=0;i<A;i++)pb[i]=i%B;shuf(pb);int z=0;for(int i=0;i<A;i++)z+=y[i*B+pb[i]];ok=z==A/2;}while(!ok);for(int i=0;i<A;i++)h[i*B+pb[i]]=1;}
  for(int i=0;i<A*B;i++){Ep e{{{0,i/B,3},{7,A+i%B,3},{16+gapY,nS+y[i],3}},2,0};(h[i]?H:W).push_back(e);}};
 int dist=0;
 if(task=="xor44")conj(4,4,0,0,2,0,0);if(task=="xor24")conj(2,4,0,0,2,0,0);if(task=="xor84")conj(8,4,0,0,2,0,0);if(task=="hold84")conj(8,4,0,0,2,1,0);if(task=="mem32")conj(8,4,0,1,8,0,0);
 if(task=="seq32"){conj(8,4,0,1,8,0,0);blocks=4;shuf(W);for(int i=0;i<32;i++)W[i].grp=i/8;}
 if(task.substr(0,4)=="late")conj(4,4,stoi(task.substr(4)),0,2,0,0);
 // 자극 하나, 빈 시간, 답. cueN은 자극이 끝난 뒤 N틱의 침묵. 자극 넷에 답 둘
 if(task.substr(0,3)=="cue"){int n=stoi(task.substr(3));nS=4;nY=2;vector<int> y{0,0,1,1};shuf(y);for(int a=0;a<4;a++){Ep e{{{0,a,3},{3+n,4+y[a],3}},1,0};for(int k=0;k<3;k++)W.push_back(e);}}
 if(task=="noise"){conj(4,4,0,0,2,0,4);dist=4;}
 if(task=="joint"){conj(4,4,0,0,2,0,0);auto V=W;for(auto e:V){swap(e.e[0][1],e.e[1][1]);e.e[2][1]=nS+1-(e.e[2][1]-nS);e.grp=1;W.push_back(e);}}
 // 상황 g. sit0 없음, sitE 늘 밖에서 옴, sitI A->g를 따로 겪고 문제에서는 오지 않음, sitR 따로 겪되 g가 무리와 상관없음
 if(task.substr(0,3)=="sit"){conj(8,4,0,0,2,1,0);char m=task[3];const int g0=nS;for(auto*V:{&W,&H})for(auto&e:*V){e.e[1][0]=14;e.e[2][0]=23;e.e[2][1]+=2;}nS+=2;
  map<int,int> ga;for(auto*V:{&W,&H})for(auto&e:*V)if(e.e[1][1]==8)ga[e.e[0][1]]=e.e[2][1]-nS;vector<int> rg{0,0,0,0,1,1,1,1};shuf(rg);
  if(m=='N')for(auto*V:{&W,&H})for(auto&e:*V){e.e[0]=E{7,g0+ga[e.e[0][1]],3};}
  if(m=='E')for(auto*V:{&W,&H})for(auto&e:*V){e.e.insert(e.e.begin()+1,E{7,g0+ga[e.e[0][1]],3});e.ask=3;}
  if(m=='I'||m=='R')for(int k=0;k<3;k++)for(int a=0;a<8;a++){Ep e{{{0,a,3},{7,g0+(m=='I'?ga[a]:rg[a]),3}},1,9};W.push_back(e);}}
 if(P["GT"]>7)for(auto*V:{&W,&H})for(auto&e:*V)for(auto&x:e.e)if(x[0]>0)x[0]+=(int)P["GT"]-7; // g부터 모두 늦춤
 if(task=="time"){nS=5;nY=6;W={{{{0,0,3},{7,1,3},{16,5,3}},2,0},{{{0,1,3},{7,0,3},{16,6,3}},2,0},{{{0,2,3},{6,3,3},{15,7,3}},2,1},{{{0,2,3},{14,3,3},{23,8,3}},2,1},{{{0,4,2},{8,9,3}},1,2},{{{0,4,9},{15,10,3}},1,2}};}
 if(task.substr(0,4)=="path"){int k=stoi(task.substr(4));nS=2+k;nY=2;for(int x=0;x<2;x++){Ep e;e.e.push_back({0,x,3});for(int j=0;j<k;j++)e.e.push_back({9*(j+1),2+j,3});e.e.push_back({9*(k+1),2+k+x,3});e.ask=k+1;W.push_back(e);}rounds=240;}
 bool chain=task=="chain";if(chain){nS=21;nY=0;for(int s=0;s<3;s++){Ep e;for(int k=0;k<7;k++)e.e.push_back({9*k,s*7+k,3});e.ask=1;W.push_back(e);}rounds=240;}
 if(task=="time")rounds=240;
 role.assign(nS+nY,0);for(int i=nS;i<nS+nY;i++)role[i]=1;Net C(seed,nS+nY,role);State s=C.s0;vector<int> f;mt19937 ord(seed+714);
 auto sig=[&](const Ep&e,int t,int upto,int dc,int dt){u64 x=0;for(int k=0;k<upto;k++)if(t>=e.e[k][0]&&t<e.e[k][0]+e.e[k][2])x|=1ull<<e.e[k][1];if(dc>=0&&t>=dt&&t<dt+3)x|=1ull<<dc;return x;};
 double act=0,tk=0;const int JT=P["JT"];auto jit=[&](Ep e,mt19937&g){if(JT)for(int k=1;k<(int)e.e.size();k++){int r=(int)(g()%(2*JT+1))-JT;for(int j=k;j<(int)e.e.size();j++)e.e[j][0]+=r;}return e;};
 auto test=[&](const vector<Ep>&Q,string nm,int g){mt19937 tg(seed+991);if(chain){double ok[6]={},m=0;for(int r=0;r<5;r++)for(auto&e:Q){State z=s;z.g.seed(tg());for(int t=0;t<50;t++)C.step(z,0,false,f);vector<vector<int>> L(70,vector<int>(nS,0));for(int t=0;t<64;t++){C.step(z,sig(e,t,1,-1,0),false,f);for(int i:f)if(i/C.SZ<nS)L[t][i/C.SZ]++;}m++;bool all=1;for(int k=1;k<7;k++){vector<int> n(nS,0);for(int t=9*k-4;t<9*k+5;t++)for(int j=0;j<nS;j++)n[j]+=L[t][j];int y=e.e[k][1],mx=0;for(int j=0;j<nS;j++)if(j!=y)mx=max(mx,n[j]);all&=n[y]>mx;ok[k-1]+=all;}}for(int k:{0,1,2,5})printf("%d,%s,step%d,%.4f,0,0\n",seed,task.c_str(),k+1,ok[k]/m);return;}
  double ok=0,sil=0,m=0;const bool cont=P["CONT"]>=0;const int warm=cont?P["CONT"]:0,rest=P["REST"];State z;bool st=false;mt19937 so(seed+5555);vector<Ep> O=Q;for(int r=0;r<(Q.size()<8?20:5)+warm;r++){if(cont)shuffle(O.begin(),O.end(),so);for(auto&e0:O){if(g>=0&&e0.grp!=g)continue;const Ep e=jit(e0,tg);if(!cont||!st){z=s;z.g.seed(tg());st=true;}if(P["FA0"])for(auto&x:z.fa)x=0;for(int t=0;t<rest;t++)C.step(z,0,false,f);int T=e.e[e.ask][0];vector<int> n(nS+nY+64,0);int dc=dist?nS-dist+tg()%dist:-1;for(int t=0;t<T+6;t++){C.step(z,sig(e,t,e.ask,dc,11),false,f);if(t>=T-4)for(int i:f)n[i/C.SZ]++;}int y=e.e[e.ask][1],mx=0,all=0;int lo=nS,hi=nS+nY;if(task=="time"){lo=5+2*e.grp;hi=lo+2;}for(int j=lo;j<hi;j++){all+=n[j];if(j!=y)mx=max(mx,n[j]);}if(r>=warm)ok+=n[y]>mx,sil+=all==0,m++;}}
  printf("%d,%s,%s,%.4f,%.4f,0\n",seed,task.c_str(),nm.c_str(),ok/m,sil/m);};
 try{for(int j=0;j<200;j++)C.step(s,0,true,f);
  for(int b=0;b<blocks;b++){vector<int> id;for(int i=0;i<(int)W.size();i++)if(blocks==1||W[i].grp==b)id.push_back(i);for(int r=0;r<rounds;r++){shuffle(id.begin(),id.end(),ord);for(int j:id){const Ep e=jit(W[j],ord);int L=e.e.back()[0]+30+ord()%60,dc=dist?nS-dist+ord()%dist:-1;for(int t=0;t<L;t++){C.step(s,sig(e,t,e.e.size(),dc,11),true,f);act+=f.size();tk++;}}}if(blocks>1&&b==0)test(W,"first",0);}
  if(task=="hold84"){ // 안쪽이 담은 것: B 세포(와 결과 전까지의 A 세포)가 두 A에서 겹치는 정도. 같은 무리, 다른 무리
   vector<vector<double>> M(32,vector<double>(C.N,0));mt19937 tg(seed+5);auto all=W;all.insert(all.end(),H.begin(),H.end());map<int,int> ga;for(auto&e:all)for(int r=0;r<6;r++){State z=s;z.g.seed(tg());for(int t=0;t<50;t++)C.step(z,0,false,f);int id=e.e[0][1]*4+e.e[1][1]-8;for(int t=0;t<16;t++){C.step(z,sig(e,t,2,-1,0),false,f);for(int i:f)M[id][i]++;}if(e.e[1][1]==8)ga[e.e[0][1]]=e.e[2][1];}
   double S1=0,S0=0;int n1=0,n0=0;for(int b=0;b<4;b++)for(int a=0;a<8;a++)for(int k=0;k<a;k++){double xy=0,x=0,y=0;for(int i=(8+b)*C.SZ;i<(9+b)*C.SZ;i++){double p=M[a*4+b][i],q=M[k*4+b][i];xy+=p*q;x+=p*p;y+=q*q;}double v=xy/sqrt(max(1e-9,x*y));if(ga[a]==ga[k])S1+=v,n1++;else S0+=v,n0++;}
   printf("%d,%s,overlap_same,%.4f,0,0\n%d,%s,overlap_other,%.4f,0,0\n",seed,task.c_str(),S1/n1,seed,task.c_str(),S0/n0);}
  if(blocks>1)test(W,"first_end",0),test(W,"last",3);else if(task=="time")test(W,"order",0),test(W,"gap",1),test(W,"length",2);else if(task=="joint")test(W,"fwd",0),test(W,"rev",1);else test(W,"seen",task.substr(0,3)=="sit"?0:-1);if(H.size())test(H,"new",-1);
  if(task.substr(0,3)=="sit"){ // g 세포가 앞의 A에 따라 갈리나. 같은 g를 부르는 두 A에서 켜진 g 세포의 겹침
   vector<vector<double>> M(8,vector<double>(C.N,0));vector<int> gg(8,-1);mt19937 tg(seed+5);for(auto&e:W)if(e.e[1][1]>=12&&e.e[1][1]<14)if(e.e[0][1]<8)gg[e.e[0][1]]=e.e[1][1];for(auto&e:H)if(e.e[0][1]<8&&gg[e.e[0][1]]>=0)for(int r=0;r<8;r++){State z=s;z.g.seed(tg());for(int t=0;t<50;t++)C.step(z,0,false,f);const int gt=max(7,(int)P["GT"]);Ep x{{{0,e.e[0][1],3},{gt,gg[e.e[0][1]],3}},1,0};for(int t=0;t<gt+7;t++){C.step(z,sig(x,t,2,-1,0),false,f);for(int i:f)M[e.e[0][1]][i]++;}}
   double S=0;int n=0;for(int a=0;a<8;a++)for(int k=0;k<a;k++)if(gg[a]>=0&&gg[a]==gg[k]){double xy=0,x=0,y=0;for(int i=gg[a]*C.SZ;i<(gg[a]+1)*C.SZ;i++){double p=M[a][i],q=M[k][i];xy+=p*q;x+=p*p;y+=q*q;}S+=xy/sqrt(max(1e-9,x*y));n++;}if(n)printf("%d,%s,g_overlap,%.4f,0,0\n",seed,task.c_str(),S/n);}
  if(P["LOOK"]>0){ // 첫 자극 뒤 안쪽 세포가 얼마나 오래, 얼마나 다르게 켜지나. 배우기 전과 뒤
   for(int k=0;k<2;k++){const State&b=k?s:C.s0;const int n0=(nS+nY)*C.SZ,NA=4;mt19937 tg(seed+77);vector<vector<vector<double>>> M(NA,vector<vector<double>>(8,vector<double>(C.N,0))),K=M;double cnt[8]={};for(int a=0;a<NA;a++)for(int r=0;r<10;r++){State z=b;z.g.seed(tg());for(int t=0;t<50;t++)C.step(z,0,false,f);Ep x{{{0,a,3}},0,0};for(int t=0;t<64;t++){C.step(z,sig(x,t,1,-1,0),false,f);for(int i:f)if(i>=n0)(r%2?M:K)[a][t/8][i]++,cnt[t/8]++;}}
    printf("%d,%s,look%d",seed,task.c_str(),k);for(int w=0;w<8;w++){int ok=0;for(int a=0;a<NA;a++){double bs=-1;int bi=-1;for(int c=0;c<NA;c++){double xy=0,x=1e-9,y=1e-9;for(int i=n0;i<C.N;i++)xy+=M[a][w][i]*K[c][w][i],x+=M[a][w][i]*M[a][w][i],y+=K[c][w][i]*K[c][w][i];double v=xy/sqrt(x*y);if(v>bs+1e-12)bs=v,bi=c;}ok+=bi==a&&bs>1e-6;}printf(" | %d틱 켜짐 %.1f 가림 %d/4",w*8,cnt[w]/40,ok);}puts("");}}
 }catch(Burst&){printf("%d,%s,burst,0,0,1\n",seed,task.c_str());}
}
