// F7-L9. 메모리 회로(F7-L8의 Net)가 내보내는 신호를 단순한 받는 회로가 읽는다. 뜻은 methods.md
// F7-P5R. P5Q의 한 무리 회로에 조각으로 된 자극(ZP), 세포가 닿는 범위(RC), 켜질 때의 어긋남(RS), 처음 보는 자극과 조각 세포의 진단을 더했다
#include <bits/stdc++.h>
#include <xmmintrin.h>
using namespace std;
const int SN=32,D=3;typedef array<char,SN> It;typedef vector<int> VI;typedef vector<float> VF;
int NE=32,OV=4,NX=0,MA=512,KA=8,RF=8,VL=0,IW=0,PP=1,EP=0,EM=0,WM=0,VM=0,ZP=0,RC=32,NV=96,DUMP=0,ONS=1,LP=0,PW=1,REC=1,WS=1,MIX=0,SGN=0,TR=0,SH=0,TD=0,CHG=0,NR=0,IPW=0,RK=0,MK=4,RS2=0,CK=0,LG=0,SC=0,HD=0,XF=0,CAP=0,SP=0,HM=0,R0=8,GAP=0,RV=1,SS=4,FR=16,FT=0,FU=0,LK=0,FL=0,DL=3,DH=3;bool FLON=true;long OT=0,OH=0,NT=0,NF=0;double CT=.5,TK=.8,CR=.02,KU=0,RP=0,PI=1,MB=0,ML=0,DG=0,SG=0,PD=1,RE=0,SE=0,EX=2,GP=4, RTT=4,IR=0,IS=0,SHF=0,LT=0,IU=0, WD=.1,RT=2,RS=0;double ETA=.3,DEL=.02,GA=.3,CD=.1,KD=.1,BX=.03,PC=1,EI=0,YI=0,FZ=1,FD=.95,ED=.05,G[3]={5,5,5};long HIT=0,WRONG=0;
vector<It> P;
struct Pr{int R,C;bool sp=false;bool sg=false;float pr=1;VF a,p,k,m,y;void init(int r,int c){R=r;C=c;a.assign(r*c,0);p=k=m=y=a;}
 void hit(int r,int c){int q=r*C+c;float x=a[q],f=1;if(RE>0){f=1-y[q];y[q]=1;}a[q]+=ETA*f*(1-x);k[q]=sp?max(k[q],4*x*(1-x)):RE>0?max(k[q],f):1;if(sg){if(m[q]>x&&x>0){float r=1-x/m[q];p[q]+=f*SG*4*r*(1-r)*(1-p[q]);}m[q]=a[q];}HIT++;}
 void fade(const VF&h){float g=GA,d=DEL,pd=pr*DEL,kd=1-KD;const float*H=h.data();for(int j=0;j<R;j++){float*A=&a[j*C],*Q=&p[j*C],*K=&k[j*C];for(int i=0;i<C;i++){Q[i]+=min(1.f,g*H[i])*K[i]*(1-Q[i]);float q=1-d*(1-Q[i]);A[i]*=q;Q[i]*=sg?1-pd*(1-Q[i]):q;K[i]*=kd;if(RE>0)y[j*C+i]*=RE;}}}
 int used(){int n=0;for(float x:a)n+=x>.1;return n;}
 VF load(){VF q(C,0);for(int j=0;j<R;j++)for(int i=0;i<C;i++)q[i]+=p[j*C+i];return q;}};
struct Net{VF e,z,c,n,Q,d,du,mt;VI on,pre,pp,tr;VF mp,st;mt19937 gf{31};float lo=0,hi=1,ul=1;It px{},lx{};Pr v,w,si;VF ck;vector<VI> in;vector<char> mk;VI z0;bool reach(int i,int c){return RC>=32||((c/8-z0[i]+4)%4)<RC/8;}mt19937 g,gsh{99};
 void init(int seed){ck.assign(SN*MA,0);g.seed(seed*31+106);e.assign(MA,0);z=c=n=Q=d=e;v.init(SN,MA);w.init(MA,MA);mt19937 h(seed*31+7);in.assign(MA,{});z0.assign(MA,0);if(RC<32)for(auto&a:z0)a=h()%4;for(int i=0;i<MA;i++){VI o;for(int c=0;c<SN;c++)if(reach(i,c))o.push_back(c);shuffle(o.begin(),o.end(),h);in[i].assign(o.begin(),o.begin()+RF);}
  // 입구의 세기. 처음에는 고른 1(IW 0) 또는 합이 RF인 무작위(IW 1)
  if(EI>0||IW){si.init(SN,MA);for(int i=0;i<MA;i++){float t=0;for(int c:in[i])t+=si.a[c*MA+i]=IW?h()/4294967296.:1;for(int c:in[i])si.a[c*MA+i]*=RF/t;}}
  // 세포끼리 이어질 수 있는 자리. PC는 그 비율이고, 받는 힘은 1/PC배로 맞춘다
  if(PC<1){mk.assign(MA*MA,0);for(auto&m:mk)m=h()/4294967296.<PC;}}
 void still(){fill(z.begin(),z.end(),0);on.clear();mp.assign(MA,0);st.assign(MA,0);pre.clear();pp.clear();tr.clear();}
 // u: 자극이 머문 틱(0~2). 켜지는 수나 보는 감각 수를 바꿔도 다 맞을 때의 힘은 같게 맞춘다
 void tick(const It*ext,int u,bool learn){It fx;if(ext&&FL&&FLON){fx=*ext;for(int f=0;f<FL;f++){int a,b;do a=gf()%SN;while(!fx[a]);do b=gf()%SN;while(fx[b]);fx[a]=0;fx[b]=1;}ext=&fx;}
  bool ch=ext&&u==0;VF mn;if(ext&&(CHG==1||CHG==3||CHG==4)){if(on.empty())ch=true,ul=1;else{float ex=0;for(int c=0;c<SN;c++)if((*ext)[c]){float p=0;for(int i:on)p+=si.a[c*MA+i]/KA;ex+=min(1.f,p)/8;}float U=1-ex;if(CHG==1)ch=U>CT;else if(CHG==4){ch=U-ul>CT;ul=U;}else{ch=U>(lo+hi)/2;if(learn)(ch?hi:lo)+=CR*(U-(ch?hi:lo));}}}
  if(ext&&CHG==2){mn.assign(MA,0);for(int c=0;c<SN;c++)if((*ext)[c]){const float*a=&si.a[c*MA];for(int i=0;i<MA;i++)mn[i]+=a[i]/RF;}for(auto&s:st)s*=TK;for(int j:on)if(mp[j]-mn[j]>CT)st[j]=1;}
  if(learn&&ext&&CHG!=2){(u==0?OT:NT)++;(u==0?OH:NF)+=ch;}
  VI old=on;if(TD&&ext&&CHG!=2){if(ch)tr=on;old=tr;}VI now=on;if(CHG==2&&ext)old.clear();const float ws=8./KA/PC,gs=ext?G[u]*8/RF:0,bx=BX*8/KA/PC;fill(d.begin(),d.end(),0);for(int j:old){const float*a=&w.a[j*MA];for(int i=0;i<MA;i++)d[i]+=ws*a[i];}if(CHG==2&&ext)for(int j=0;j<MA;j++)if(st[j]>.05f){const float*a=&w.a[j*MA];float s=ws*st[j];for(int i=0;i<MA;i++)d[i]+=s*a[i];}VF rc;if(learn&&WM)rc=d;if(ext){if(EI>0||IW){for(int c=0;c<SN;c++)if((*ext)[c]){const float*a=&si.a[c*MA];for(int i=0;i<MA;i++)d[i]+=gs*a[i];}}else for(int i=0;i<MA;i++)for(int s:in[i])d[i]+=gs*(*ext)[s];}
  if(ext&&(MB>0||ML>0)){if(du.empty())du.assign(MA,0);mt.assign(MA,0);for(int c=0;c<SN;c++)if((*ext)[c]){const float*a=&si.a[c*MA];for(int i=0;i<MA;i++)mt[i]+=a[i]/RF;}if(MB>0)for(int i=0;i<MA;i++)d[i]-=MB*du[i]*max(0.f,1-mt[i]);}
  static vector<pair<float,int>> s;s.resize(MA);for(int i=0;i<MA;i++)s[i]={d[i]+float(e[i]-z[i]+g()/4294967296.-bx*Q[i]),i};if(RS>0&&ext&&EI+IW>0){on.clear();vector<float> v0(MA),dr(SN,0);for(int i=0;i<MA;i++)v0[i]=s[i].first;for(int q=0;q<KA;q++){int b=0;for(int i=1;i<MA;i++)if(v0[i]>v0[b])b=i;on.push_back(b);v0[b]=-1e9;for(int c=0;c<SN;c++)if((*ext)[c]){float w=si.a[c*MA+b]*RS/KA,p=min(1.f,dr[c]+w)-dr[c];if(p<=0)continue;dr[c]+=p;const float*A=&si.a[c*MA];for(int i=0;i<MA;i++)v0[i]-=gs*p*A[i];}}}else{nth_element(s.begin(),s.begin()+KA,s.end(),greater<>());on.resize(KA);for(int q=0;q<KA;q++)on[q]=s[q].second;}for(auto&a:z)a*=FD;for(int i:on)z[i]+=FZ;
  if(learn){for(int i:on)n[i]++;
   // 세포끼리의 어긋남. 예상: 이어진 연결에서 받은 힘이 RT 이상이고 그중 가장 센 KA개
   vector<char> pd,fr;VI pr;if(WM&&WM<3&&old.size()){pd.assign(MA,0);fr.assign(MA,0);for(int i:on)fr[i]=1;vector<pair<float,int>> t(MA);for(int i=0;i<MA;i++)t[i]={rc[i],i};nth_element(t.begin(),t.begin()+KA,t.end(),greater<>());for(int q=0;q<KA;q++)if(t[q].first>=RT)pr.push_back(t[q].second),pd[t[q].second]=1;}
   if(CHG==2){if(ext)for(int i:on){bool up=mn[i]-mp[i]>CT;(u==0?OT:NT)++;(u==0?OH:NF)+=up;if(up)for(int j=0;j<MA;j++)if(st[j]>.05f&&j!=i){int q=j*MA+i;w.a[q]+=ETA*st[j]*(1-w.a[q]);w.k[q]=max(w.k[q],st[j]);HIT++;}}old.clear();}
   if(TR&&CHG!=2){if(ch){pp=pre;pre=now;}old=pre;if(TR==1&&!ch)old.clear();if(WM==3&&TR==2&&u){fill(rc.begin(),rc.end(),0);for(int j:old)for(int i=0;i<MA;i++)rc[i]+=ws*w.a[j*MA+i];}}
   if(ext&&ch)px=lx;if(ext)lx=*ext;
   bool L3=WM==3&&old.size()&&ext&&(!ONS||ch);
   if(L3){vector<float> wr(MA,0);for(int i=0;i<MA;i++)if(rc[i]>0&&!(REC&&z[i]>.12f)){bool f=false;for(int o:on)f|=o==i;if(f)continue;float m=0;if(WS)for(int c=0;c<SN;c++)if((*ext)[c])m+=si.a[c*MA+i]/RF;wr[i]=min(1.f,rc[i]/float(RTT))*(WS?min(1.f,max(0.f,1.5f-2*m)):1.f);}
    if(IU>0&&pp.size()){static vector<pair<float,int>> cd;cd.clear();vector<char> ip(MA,0);for(int j:pre)ip[j]=1;for(int j=0;j<MA;j++)if(!ip[j]){float good=0;const float*A=&w.a[j*MA];for(int i:on)good+=A[i];if(good<1)continue;float bad=0;for(int i=0;i<MA;i++)bad+=wr[i]*A[i];float m=0;for(int c=0;c<SN;c++)if(px[c])m+=si.a[c*MA+j]/RF;float v=(good-bad)/(good+bad)*max(0.f,2*m-1);if(v>0)cd.push_back({v,j});}
     int kk=min<int>(cd.size(),KA);partial_sort(cd.begin(),cd.begin()+kk,cd.end(),greater<>());if(SHF>0){static vector<int> al;al.clear();for(int j=0;j<MA;j++)if(!ip[j]){float m=0;for(int c=0;c<SN;c++)if(px[c])m+=si.a[c*MA+j]/RF;if(m>.5f)al.push_back(j);}shuffle(al.begin(),al.end(),gsh);for(int t=0;t<kk&&t<(int)al.size();t++)cd[t].second=al[t];}
     for(int t=0;t<kk;t++)for(int k:pp){int q=k*MA+cd[t].second;w.a[q]+=IU*cd[t].first*(1-w.a[q]);w.k[q]=1;}}
    VI to=pre;if(SHF>0)shuffle(to.begin(),to.end(),gsh);int tq=0;
    if(IR>0||IS>0)for(int j:pre){int j2=to[tq++];float bad=0,good=0;const float*A=&w.a[j*MA];for(int i=0;i<MA;i++)bad+=wr[i]*A[i];for(int i:on)good+=A[i];if(KU>0&&bad+good>.5){float r=max(0.f,(good-bad)/(good+bad));if(r>0)for(int c=0;c<SN;c++)if(px[c]){float&x=ck[c*MA+j];x+=KU*r*(1-x);}}float l=bad+good>.5?max(0.,(bad/(bad+good)-LT)/(1-LT)):0;if(l<=0)continue;for(int k:pp){int q=k*MA+j2;w.a[q]*=1-IR*l*(PW?1-w.p[q]:1);}if(IS>0&&EI>0){float cut=0,ot=0;int no=0;for(int c=0;c<SN;c++){int q=c*MA+j2;if(px[c]){float x=si.a[q]*IS*l*((PW||IPW)?1-si.p[q]:1)*(KU>0?1-ck[q]:1);si.a[q]-=x;cut+=x;}else ot+=si.a[q],no++;}if(NR&&cut>0)for(int c=0;c<SN;c++)if(!px[c]){int q=c*MA+j2;si.a[q]+=NR==1||ot<1e-3f?cut/no:cut*si.a[q]/ot;}}}
    for(int j:old){float*a=&w.a[j*MA],*p=&w.p[j*MA];for(int i=0;i<MA;i++)if(wr[i]>0){if(SGN)a[i]=max(-1.f,a[i]-float(WD)*wr[i]*(PW?1-p[i]:1));else a[i]*=1-WD*wr[i]*(PW?1-p[i]:1);}}}
   for(int j:old)for(int i:on)if(i!=j&&(PC>=1||mk[j*MA+i])){if(L3&&LP){int q=j*MA+i;w.a[q]+=ETA*(1-w.a[q])*max(0.f,1-rc[i]/float(RTT*1.5));w.k[q]=1;HIT++;}else if(WM==2&&pd.size()&&pd[i])w.k[j*MA+i]=1;else w.hit(j,i);}
   // 예상했는데 켜지지 않은 세포로 가는 연결은 약해진다. 오래가는 연결은 덜
   for(int i:pr)if(!fr[i])for(int j:old){int q=j*MA+i;w.a[q]*=1-WD*(1-w.p[q]);WRONG++;}
   VF pe(SN,0),pv(SN,0);if(ext)for(int c=0;c<SN;c++)for(int i:on){if(EI>0)pe[c]+=si.a[c*MA+i]/KA;pv[c]+=v.a[c*MA+i]/KA;}
   if(ext)for(int i:on){for(int c=0;c<SN;c++){if(VM){int q=c*MA+i;v.a[q]=min(1.f,max(0.f,v.a[q]+float(ETA)*((*ext)[c]-pv[c])*((*ext)[c]?1:1-v.p[q])));if((*ext)[c])v.k[q]=1;}else if((*ext)[c])v.hit(c,i);}e[i]=1;
    // 켜진 세포의 입구는 방금 본 감각 쪽으로 옮겨간다. 오래가는 입구일수록 덜(PP 1)
    if(EI>0)for(int c=0;c<SN;c++)if(reach(i,c)){int q=c*MA+i;si.a[q]+=EI*(ML>0?1-float(ML)*du[i]*max(0.f,1-mt[i]):1)*(PP?1-si.p[q]:1)*((*ext)[c]*RF/8.f-(EM?pe[c]:si.a[q]));if(si.a[q]<0)si.a[q]=0;if((*ext)[c])si.k[q]=1;}}} if(CHG==2&&ext)mp=mn;}
 void fade(){for(int i=0;i<MA;i++)c[i]+=CD*(n[i]-c[i]),n[i]=0;v.fade(c);w.fade(c);Q=w.load();if(EI>0){VF t=si.a;si.fade(c);si.a=t;if(MB>0||ML>0){du.assign(MA,0);VF w8(MA,1e-6f);for(int c=0;c<SN;c++)for(int i=0;i<MA;i++){float a=si.a[c*MA+i];du[i]+=a*si.p[c*MA+i];w8[i]+=a;}for(int i=0;i<MA;i++)du[i]/=w8[i];}if(YI>0){VF b=si.load();for(int i=0;i<MA;i++)Q[i]+=YI/BX*KA/8*PC*b[i];}}for(auto&a:e)a*=1-ED;}
 It out(){float s[SN]={},t[SN];It o{};if(on.empty())return o;for(int c=0;c<SN;c++)for(int i:on)s[c]+=v.a[c*MA+i];copy(s,s+SN,t);nth_element(t,t+7,t+SN,greater<>());for(int c=0;c<SN;c++)o[c]=s[c]>=t[7]&&s[c]>0;return o;}};
It vary(It p,int k,mt19937&g){for(int q=0;q<k;q++){int a,b;do a=g()%SN;while(!p[a]);do b=g()%SN;while(p[b]);p[a]=0;p[b]=1;}return p;}
int id(const It&o){int na=0;for(char b:o)na+=b;if(!na)return -1;double b=0;int bi=-1;for(size_t e=0;e<P.size();e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]&&P[e][c];u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;}
vector<VF> CP;double dot(const VF&a,const VF&b){double u=0;for(size_t i=0;i<a.size();i++)u+=a[i]*b[i];return u;}void nrm(VF&a){double l=sqrt(dot(a,a));if(l)for(float&b:a)b/=l;}
int idc(const VI&on){double b=0;int bi=-1;for(size_t a=0;a<CP.size();a++){double u=0;for(int i:on)u+=CP[a][i];u/=sqrt(KA);if(u>b)b=u,bi=a;}return b<.35?-1:bi;}

// ---- 보내는 회로(메모리)와 받는 회로 ----
int NC=32,NB=16,NLT=64,RX=32,RF2=32,MT=1024,REP=4,NTE=16,VZ=8;double LR=1;const float LRS[4]={.1f,.3f,1.f,3.f};
struct Sig{vector<float> f[6],c2;float s1=0,s2=0;};// 0 답, 1 지금 세포, 2 다음 후보 세포, 3 다음 후보 감각, 4 모두, 5 뒤섞은 모두
struct Rcv{int D;vector<float> W;void init(int d){D=d+1;W.assign(32*D,0);}
 void lin(const vector<float>&x,float*o){for(int k=0;k<32;k++){const float*w=&W[k*D];float u=w[D-1];for(int i=0;i<D-1;i++)if(x[i]!=0)u+=w[i]*x[i];o[k]=u;}}
 void prob(const vector<float>&x,float*o){lin(x,o);for(int z=0;z<4;z++){float m=*max_element(o+z*8,o+z*8+8),t=0;for(int k=z*8;k<z*8+8;k++)t+=o[k]=exp(o[k]-m);for(int k=z*8;k<z*8+8;k++)o[k]/=t;}}
 void learn(const vector<float>&x,const array<int,4>&y,float lr){float o[32];prob(x,o);for(int z=0;z<4;z++)for(int k=0;k<8;k++){float e=(k==y[z])-o[z*8+k];float*w=&W[(z*8+k)*D];for(int i=0;i<D-1;i++)if(x[i]!=0)w[i]+=lr*e*x[i];w[D-1]+=lr*e*.1f;}}
 array<int,4> say(const vector<float>&x){float o[32];lin(x,o);array<int,4> r;for(int z=0;z<4;z++)r[z]=max_element(o+z*8,o+z*8+8)-o-z*8;return r;}};
void unit(vector<float>&x){double t=0;for(float a:x)t+=a*a;t=sqrt(t);if(t>0)for(float&a:x)a/=t;}
int main(int ac,char**av){_mm_setcsr(_mm_getcsr()|0x8040);int seed=atoi(av[1]);map<string,double*>pm{{"BX",&BX},{"G0",G},{"G1",G+1},{"G2",G+2},{"GA",&GA},{"FZ",&FZ},{"PC",&PC},{"EI",&EI},{"YI",&YI},{"WD",&WD},{"RT",&RT},{"RS",&RS},{"RTT",&RTT},{"CT",&CT},{"TK",&TK},{"CR",&CR},{"KU",&KU},{"RP",&RP},{"DG",&DG},{"PI",&PI},{"MB",&MB},{"ML",&ML},{"SG",&SG},{"PD",&PD},{"RE",&RE},{"SE",&SE},{"EX",&EX},{"GP",&GP},{"IR",&IR},{"IS",&IS},{"SHF",&SHF},{"LT",&LT},{"IU",&IU}};map<string,int*>pi{{"NE",&NE},{"OV",&OV},{"NX",&NX},{"MA",&MA},{"KA",&KA},{"RF",&RF},{"VL",&VL},{"IW",&IW},{"PP",&PP},{"EP",&EP},{"EM",&EM},{"WM",&WM},{"VM",&VM},{"ZP",&ZP},{"RC",&RC},{"NV",&NV},{"DUMP",&DUMP},{"ONS",&ONS},{"LP",&LP},{"PW",&PW},{"REC",&REC},{"WS",&WS},{"MIX",&MIX},{"SGN",&SGN},{"TR",&TR},{"SH",&SH},{"CHG",&CHG},{"NR",&NR},{"IPW",&IPW},{"RK",&RK},{"MK",&MK},{"REF",&RS2},{"CK",&CK},{"LG",&LG},{"SC",&SC},{"HD",&HD},{"XF",&XF},{"CAP",&CAP},{"SP",&SP},{"HM",&HM},{"R0",&R0},{"GAP",&GAP},{"RV",&RV},{"SS",&SS},{"FR",&FR},{"FT",&FT},{"FU",&FU},{"LK",&LK},{"FL",&FL},{"DL",&DL},{"DH",&DH},{"TD",&TD}};

 pi["NC"]=&NC;pi["NB"]=&NB;pi["NLT"]=&NLT;pi["RX"]=&RX;pi["RF2"]=&RF2;pi["MT"]=&MT;pi["REP"]=&REP;pi["NTE"]=&NTE;pi["VZ"]=&VZ;pm["LR"]=&LR;
 for(int a=2;a+1<ac;a+=2){string k=av[a];if(pi.count(k))*pi[k]=atoi(av[a+1]);else *pm.at(k)=atof(av[a+1]);}
 mt19937 gen(seed+578654);vector<array<int,4>> PZ;vector<vector<array<int,2>>> bk(4);for(auto&b:bk){vector<array<int,2>> all;for(int x=0;x<8;x++)for(int y=0;y<x;y++)all.push_back({y,x});shuffle(all.begin(),all.end(),gen);if(VZ>4)b.assign(all.begin(),all.begin()+8);else{VI o(8);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),gen);for(int x=0;x<4;x++)b.push_back({o[2*x],o[2*x+1]});}}
 auto make=[&](const array<int,4>&k){It p{};for(int z=0;z<4;z++)for(int c:bk[z][k[z]])p[z*8+c]=1;return p;};
 int NS=3*NC+5*NB+2*NLT,ov=VZ>4?5:4,miss=0;while((int)P.size()<NS){array<int,4>k;for(int z=0;z<4;z++)k[z]=gen()%VZ;It p=make(k);bool ok=true;for(auto&q:P){int ip=0;for(int c=0;c<SN;c++)ip+=p[c]&&q[c];ok&=ip<=ov;}if(ok)P.push_back(p),PZ.push_back(k);else if(++miss>300000)ov++,miss=0;}
 // 과정: 사슬 A-B, B-C. 갈림 A-B1, A-B2, B1-C1, B2-C2. 나중에 배우는 것 X-Y
 typedef array<int,2> Tr;vector<Tr> ch,br,later;for(int i=0;i<NC;i++){int a=3*i;ch.push_back({a,a+1});ch.push_back({a+1,a+2});}for(int i=0;i<NB;i++){int a=3*NC+5*i;br.push_back({a,a+1});br.push_back({a,a+2});br.push_back({a+1,a+3});br.push_back({a+2,a+4});}for(int i=0;i<NLT;i++)later.push_back({3*NC+5*NB+2*i,3*NC+5*NB+2*i+1});
 vector<char> br_a(NS,0);for(int i=0;i<NB;i++)br_a[3*NC+5*i]=1;
 Net n;n.init(seed);n.w.sp=SP>0;n.v.sp=SP>1;n.w.sg=n.v.sg=SG>0||PD!=1;n.w.pr=n.v.pr=PD;n.si.sg=PI!=1;n.si.pr=PI;
 mt19937 gv(seed+55),gl(seed+88),gm(seed+99),gc(seed+66),gs2(seed+123);
 auto live=[&](vector<Tr> L,int R){vector<Tr> o;for(auto&t:L)for(int r=0;r<R;r++)o.push_back(t);shuffle(o.begin(),o.end(),gm);for(auto&t:o){n.still();for(int q=0;q<2;q++){It S=vary(P[t[q]],VL,gv);for(int u=0,l=DL+gl()%(DH-DL+1);u<l;u++)n.tick(&S,min(u,2),true);}n.fade();n.fade();}};
 vector<Tr> all=ch;all.insert(all.end(),br.begin(),br.end());live(all,RX);
 // 자극을 3틱 준 뒤 메모리가 내보내는 신호
 auto emit=[&](const It&cue,Sig&s){n.still();for(int t=0;t<D;t++)n.tick(&cue,t,false);for(auto&f:s.f)f.clear();VI on=n.on;vector<float> now(MA,0),d(MA,0),se(SN,0);for(int i:on)now[i]=1;for(int j:on)for(int i=0;i<MA;i++)d[i]+=n.w.a[j*MA+i];for(int i:on)d[i]=0;
  for(int i=0;i<MA;i++)if(d[i]>.05f)for(int c=0;c<SN;c++)se[c]+=d[i]*n.v.a[c*MA+i];vector<float> top=d;sort(top.rbegin(),top.rend());float c1=0,c2=0;for(int q=0;q<KA;q++)c1+=top[q]/KA/KA,c2+=top[KA+q]/KA/KA;
  It S=n.out(),T{};bool f=false;for(int t=0;t<8&&!f;t++){n.tick(0,0,false);T=n.out();int o=0,nz=0;for(int c=0;c<SN;c++)o+=T[c]&&S[c],nz+=T[c];f=nz&&o<=4;}vector<float> an(SN,0);if(f)for(int c=0;c<SN;c++)an[c]=T[c];
  unit(an);
  // 차례로: 가장 세게 당겨진 세포를 고르고, 읽기가 그 세포와 닮은 세포들로 무리를 이룬다. 감각으로 읽어 내보낸 뒤, 그것과 닮은 세포를 누르고 한 번 더
  {vector<float> r=d,nv(MA,1e-6f);for(int c=0;c<SN;c++)for(int i=0;i<MA;i++){float a=n.v.a[c*MA+i];nv[i]+=a*a;}auto like=[&](const vector<float>&x,vector<float>&o){float t=1e-9;for(float a:x)t+=a*a;o.assign(MA,0);for(int c=0;c<SN;c++)if(x[c]>0)for(int i=0;i<MA;i++)o[i]+=x[c]*n.v.a[c*MA+i];for(int i=0;i<MA;i++)o[i]/=sqrt(t*nv[i]);};
   for(int h=0;h<2;h++){int b=max_element(r.begin(),r.end())-r.begin();vector<float> x(SN),o;for(int c=0;c<SN;c++)x[c]=n.v.a[c*MA+b];like(x,o);vector<pair<float,int>> v(MA);for(int i=0;i<MA;i++)v[i]={r[i]*max(0.f,o[i]),i};partial_sort(v.begin(),v.begin()+KA,v.end(),greater<>());float st=0;fill(x.begin(),x.end(),0);for(int k=0;k<KA;k++)if(v[k].first>0){int i=v[k].second;st+=d[i]/KA/KA;for(int c=0;c<SN;c++)x[c]+=r[i]*n.v.a[c*MA+i];}
    vector<float> y=x;nth_element(y.begin(),y.begin()+7,y.end(),greater<>());float th=y[7];vector<float> w(SN);for(int c=0;c<SN;c++)w[c]=x[c]>=th&&x[c]>0;(h?s.s2:s.s1)=st;like(w,o);for(int i=0;i<MA;i++)r[i]*=pow(max(0.f,1-o[i]),2);unit(w);(h?s.c2:s.f[4])=w;}}
  unit(now);unit(d);unit(se);s.f[0]=an;s.f[1]=now;s.f[2]=d;s.f[3]=se;s.f[5]=s.f[4];};
 // 받는 회로는 앞 절반의 과정만 배운다
 vector<Tr> tr,te;for(int i=0;i<(int)ch.size();i++)(i/2<NC-NTE?tr:te).push_back(ch[i]);
 vector<Sig> XS(MT);vector<int> yt(MT);for(int k=0;k<MT;k++){Tr t=tr[gs2()%tr.size()];emit(vary(P[t[0]],VL,gc),XS[k]);yt[k]=t[1];}{VI o(MT);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),gs2);for(int k=0;k<MT;k++)XS[k].f[5]=XS[o[k]].f[4];}
 VI ns;for(int k=8;k<=MT;k*=2)ns.push_back(k);vector<vector<Rcv>> RC(24);for(int ql=0;ql<24;ql++){int q=ql/4;LR=LRS[ql%4];Rcv r;r.init(XS[0].f[q].size());int k=0;for(int N:ns){for(;k<N;k++)r.learn(XS[k].f[q],PZ[yt[k]],LR);RC[ql].push_back(r);}}
 auto exam=[&](int phase){
  auto one=[&](const vector<Tr>&L,int q,Rcv&r,vector<vector<Sig>>&S){int ok=0,c=0;for(int i=0;i<(int)L.size();i++)for(auto&s:S[i]){auto g=r.say(s.f[q]);for(int z=0;z<4;z++)ok+=g[z]==PZ[L[i][1]][z],c++;}return 100.*ok/c;};
  auto grab=[&](const vector<Tr>&L){vector<vector<Sig>> S(L.size(),vector<Sig>(REP));for(int i=0;i<(int)L.size();i++)for(auto&s:S[i])emit(vary(P[L[i][0]],VL,gc),s);return S;};
  {vector<float> kn,un,gd,bd;for(auto&t:ch)for(int r=0;r<2;r++){Sig s;emit(vary(P[t[0]],VL,gc),s);kn.push_back(s.s1);int o=0;for(int c=0;c<SN;c++)o+=s.f[4][c]>0&&P[t[1]][c];(o>=6?gd:bd).push_back(s.s1);}mt19937 gx(seed+777);for(int k=0;k<128;k++){array<int,4>q;for(;;){for(int z=0;z<4;z++)q[z]=gx()%VZ;It p=make(q);bool ok=true;for(auto&e:P){int ip=0;for(int c=0;c<SN;c++)ip+=p[c]&&e[c];ok&=ip<=6;}if(ok)break;}Sig s;emit(make(q),s);un.push_back(s.s1);}
   auto auc=[&](vector<float>&a,vector<float>&b){double t=0;for(float x:a)for(float y:b)t+=x>y?1:x==y?.5:0;return a.size()&&b.size()?100*t/a.size()/b.size():-1;};printf("K,%d,%d,%.1f,%.1f,%.1f\n",seed,phase,auc(kn,un),auc(gd,bd),100.*gd.size()/kn.size());}
  auto Sa=grab(tr),Sb=grab(te);vector<Tr> ab;for(int i=0;i<(int)te.size();i+=2)ab.push_back(te[i]);auto Sc=grab(ab);vector<Tr> ba;for(int i=0;i<NB;i++)ba.push_back(br[4*i]);auto Sd=grab(ba);
  {// 메모리 혼자: 한 걸음, 두 걸음
   int o1=0,o2=0,c=0;for(auto&t:ab)for(int r=0;r<REP;r++){It cue=vary(P[t[0]],VL,gc);n.still();for(int u=0;u<D;u++)n.tick(&cue,u,false);VI L;for(int u=0;u<24&&L.size()<2;u++){n.tick(0,0,false);int i=id(n.out());if(i>=0&&i!=t[0]&&(L.empty()||L.back()!=i))L.push_back(i);}c++;o1+=L.size()>0&&L[0]==t[0]+1;o2+=L.size()>1&&L[0]==t[0]+1&&L[1]==t[0]+2;}printf("A,%d,%d,%.2f,%.2f\n",seed,phase,100.*o1/c,100.*o2/c);}
  for(int ql=0;ql<24;ql++)for(int k=0;k<(int)ns.size();k++){int q=ql/4;Rcv&r=RC[ql][k];double seen=one(tr,q,r,Sa),un=one(te,q,r,Sb);int two=0,c=0;if(q!=5)for(int i=0;i<(int)ab.size();i++)for(auto&s:Sc[i]){auto b=r.say(s.f[q]);Sig s2;emit(make(b),s2);auto g=r.say(s2.f[q]);for(int z=0;z<4;z++)two+=g[z]==PZ[ab[i][0]+2][z],c++;}
   // 갈림: 읽은 것을 가장 가까운 자극으로 바꾼다. 차례로는 두 후보를 각각, 나머지는 점수가 높은 둘
   int both=0,any=0,cb=0,goal=0,cg=0;auto rank=[&](const vector<float>&x){float o[32];r.prob(x,o);vector<pair<float,int>> v;for(int e=0;e<NS;e++){float u=0;for(int z=0;z<4;z++)u+=log(o[z*8+PZ[e][z]]+1e-6f);v.push_back({u,e});}partial_sort(v.begin(),v.begin()+3,v.end(),greater<>());return v;};
   for(int tw=0;tw<(q==0?2:1);tw++){both=any=cb=goal=cg=0;if(q!=5)for(int i=0;i<NB;i++)for(int ri=0;ri<REP;ri++){auto&s=Sd[i][ri];int a=ba[i][0];auto v=rank(s.f[q]);int x=v[0].second==a?v[1].second:v[0].second,y=v[0].second==a||v[1].second==a?v[2].second:v[1].second;if(q==4)y=rank(s.c2)[0].second;if(tw)y=rank(Sd[i][(ri+1)%REP].f[0])[0].second;bool p=x==a+1||x==a+2,w=y==a+1||y==a+2;both+=p&&w&&x!=y;any+=p;cb++;
     // 목표 찾기: 읽은 후보를 메모리에 되밀어 그 다음을 읽고, 목표와 더 닮은 쪽을 고른다
     vector<int> op={x};if(q==4)op.push_back(y);else if(q==3||tw)op.push_back(y);for(int g=0;g<2;g++){int bs=-1,bo=-1;for(int o:op){Sig s2;emit(P[o],s2);auto z=r.say(s2.f[q]);int m=0;for(int k=0;k<4;k++)m+=z[k]==PZ[a+3+g][k];if(m>bs)bs=m,bo=o;}goal+=bo==a+1+g;cg++;}}
   printf("S,%d,%d,%d,%d,%.2f,%.2f,%.2f,%.2f,%.2f\n",seed,phase,tw?24+ql:ql,ns[k],seen,un,c?100.*two/c:0,cb?100.*both/cb:0,cg?100.*goal/cg:0);}}};
 exam(0);live(later,RF2);exam(1);printf("U,%d,%d,%d\n",seed,n.w.used(),ov);}
