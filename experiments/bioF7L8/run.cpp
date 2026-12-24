// F7-L8. F7-L7의 회로에 덮어쓰기 진단(DG), 입구의 오래감(PI), 덜 맞는 자극에 양보(MB), 덜 맞는 자극에 덜 바뀜(ML)을 더했다. 뜻은 methods.md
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
int main(int ac,char**av){_mm_setcsr(_mm_getcsr()|0x8040);int seed=atoi(av[1]);map<string,double*>pm{{"BX",&BX},{"G0",G},{"G1",G+1},{"G2",G+2},{"GA",&GA},{"FZ",&FZ},{"PC",&PC},{"EI",&EI},{"YI",&YI},{"WD",&WD},{"RT",&RT},{"RS",&RS},{"RTT",&RTT},{"CT",&CT},{"TK",&TK},{"CR",&CR},{"KU",&KU},{"RP",&RP},{"DG",&DG},{"PI",&PI},{"MB",&MB},{"ML",&ML},{"SG",&SG},{"PD",&PD},{"RE",&RE},{"SE",&SE},{"EX",&EX},{"GP",&GP},{"IR",&IR},{"IS",&IS},{"SHF",&SHF},{"LT",&LT},{"IU",&IU}};map<string,int*>pi{{"NE",&NE},{"OV",&OV},{"NX",&NX},{"MA",&MA},{"KA",&KA},{"RF",&RF},{"VL",&VL},{"IW",&IW},{"PP",&PP},{"EP",&EP},{"EM",&EM},{"WM",&WM},{"VM",&VM},{"ZP",&ZP},{"RC",&RC},{"NV",&NV},{"DUMP",&DUMP},{"ONS",&ONS},{"LP",&LP},{"PW",&PW},{"REC",&REC},{"WS",&WS},{"MIX",&MIX},{"SGN",&SGN},{"TR",&TR},{"SH",&SH},{"CHG",&CHG},{"NR",&NR},{"IPW",&IPW},{"RK",&RK},{"MK",&MK},{"REF",&RS2},{"CK",&CK},{"LG",&LG},{"SC",&SC},{"HD",&HD},{"XF",&XF},{"CAP",&CAP},{"SP",&SP},{"HM",&HM},{"R0",&R0},{"GAP",&GAP},{"RV",&RV},{"SS",&SS},{"FR",&FR},{"FT",&FT},{"FU",&FU},{"LK",&LK},{"FL",&FL},{"DL",&DL},{"DH",&DH},{"TD",&TD}};
 for(int a=2;a+1<ac;a+=2){string k=av[a];if(pi.count(k))*pi[k]=atoi(av[a+1]);else *pm.at(k)=atof(av[a+1]);}
 vector<array<int,4>> PZ;vector<It> NP;mt19937 gen(seed+578654);
 if(!ZP){while((int)P.size()<6*NE){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),gen);bool ok=true;for(auto&q:P){int ip=0;for(int i=0;i<SN;i++)ip+=p[i]&&q[i];ok&=ip<=OV;}if(ok)P.push_back(p);}}
 else{vector<vector<array<int,2>>> bk(4);for(auto&b:bk){vector<array<int,2>> all;for(int x=0;x<8;x++)for(int y=0;y<x;y++)all.push_back({y,x});shuffle(all.begin(),all.end(),gen);b.assign(all.begin(),all.begin()+ZP);}
  int ov=OV,miss=0;while((int)P.size()<6*NE+NV){array<int,4>k;It p{};for(int z=0;z<4;z++){k[z]=gen()%ZP;for(int c:bk[z][k[z]])p[z*8+c]=1;}bool ok=true;for(auto&q:P){int ip=0;for(int c=0;c<SN;c++)ip+=p[c]&&q[c];ok&=ip<=ov;}if(ok)P.push_back(p),PZ.push_back(k);else if(++miss>300000)ov++,miss=0;}
  // 뒤의 NV개는 겪지 않은 조합
  NP.assign(P.begin()+6*NE,P.end());P.resize(6*NE);}
 if(!ZP){mt19937 g2(seed+4242);while((int)NP.size()<NV){It p;for(int i=0;i<SN;i++)p[i]=i<8;shuffle(p.begin(),p.end(),g2);NP.push_back(p);}}
 if(SH)for(int s=0;s<NE;s++){P[s*6+4]=P[s*6+1];if(ZP)PZ[s*6+4]=PZ[s*6+1];}
 Net n;n.init(seed);n.w.sp=SP>0;n.v.sp=SP>1;n.w.sg=n.v.sg=SG>0||PD!=1;n.w.pr=n.v.pr=PD;n.si.sg=PI!=1;n.si.pr=PI;mt19937 g(seed+5),gr(seed+77),gv(seed+55),gc(seed+66),gl(seed+88);n.gf.seed(seed+71);VI reps(NE);
 // 단서의 변형 k로 떠올리기. 읽는 자리 0 감각, 1 무리
 auto rec=[&](int a,int len,int k,bool grp){array<VI,2>L;n.still();It cue=vary(P[a],k,gc);for(int t=0;t<D;t++)n.tick(&cue,t,false);for(int t=0;t<12*len;t++){n.tick(0,0,false);for(int q=0;q<1+grp;q++){if((int)L[q].size()>=len)continue;int i=q?idc(n.on):id(n.out());if(i<0||i==(L[q].empty()?a:L[q].back()))continue;L[q].push_back(i);}}for(auto&l:L)l.resize(2,-9);return L;};
 auto test=[&](int m,int k,bool grp,double*o1,double*o2){for(int q=0;q<2;q++)o1[q]=o2[q]=0;for(int h=0;h<2;h++){int b=m*6+3*h;auto L=rec(b,2,k,grp),K=rec(b+1,1,k,grp);for(int q=0;q<2;q++){o1[q]+=(L[q][0]==b+1)/4.+(K[q][0]==b+2)/4.;o2[q]+=(L[q][0]==b+1&&L[q][1]==b+2)/2.;}}};
 printf("N,%d",seed);VF imm(NE);
 auto once=[&](int s){int b=s*6+3*(g()%2);n.still();for(int q=0;q<3;q++){It S=vary(P[b+q],VL,gv);for(int u=0,l=DL+(DH>DL?gl()%(DH-DL+1):0);u<l;u++)n.tick(&S,min(u,2),true);}n.fade();};
 vector<array<VI,2>> sg(NE);array<VI,3> hg;int hh=0;vector<double> iv(NE,1);VI la(NE,0),cn6(NE,0);int now=0;long jn=0,jd=0,jh=0,jk=0;mt19937 gh(seed+44);long JG=0,JB=0;double a1m[2]={},a3m[2]={};long J0=0,J1=0,J2=0;int cur=0,ch0=0;
 auto reh=[&](int m,int s){int h=gh()%2;if(sg[m][h].empty())h=1-h;int b=m*6+3*h;auto gl0=gl;n.still();
  if(RK==3){for(int q=0;q<3;q++){It S=vary(P[b+q],VL,gh);for(int u=0;u<D;u++)n.tick(&S,u,true);}n.fade();return;}
  if(HD&&m==s){It H[3];for(int q=0;q<3;q++){n.on=hg[q];H[q]=n.out();}n.on.clear();for(auto&S:H)for(int u=0;u<D;u++)n.tick(&S,u,true);jh++;for(int q=0;q<3;q++)jk+=id(H[q])==s*6+3*hh+q;n.fade();return;}
  n.on=sg[m][h];It S=n.out();n.on.clear();J0++;for(int q=0;q<3;q++){int k=0;for(char c:S)k+=c;if(k<4)break;for(int u=0;u<D;u++)n.tick(&S,u,true);if(!q&&RS2)sg[m][h]=n.on;if(q==2)break;
   // 다음을 스스로 떠올린다: 상태를 접어 두고 감각 없이 흘려, 그려지는 감각이 지금과 절반 넘게 달라지는 첫 모습을 다음으로 삼는다
   auto a1=n.on,a2=n.pre,a3=n.pp,a4=n.tr;auto z1=n.z;It T{};bool f=false;for(int t=0;t<8&&!f;t++){n.tick(0,0,false);T=n.out();int ov=0,nz=0;for(int c=0;c<SN;c++)ov+=T[c]&&S[c],nz+=T[c];f=nz&&ov<=4;}double c1=0,c2=0,c3=0,tt=0;if(f){for(int i:n.on){for(int j:a1)c1+=n.w.a[j*MA+i]/KA;for(int c=0;c<SN;c++){tt+=n.v.a[c*MA+i];if(T[c])c2+=n.v.a[c*MA+i],c3+=n.si.a[c*MA+i]/64;}}c2/=max(tt,1e-9);}
   n.on=a1;n.pre=a2;n.pp=a3;n.tr=a4;n.z=z1;if(!f)break;bool ok=P[b+q+1]==T||id(T)==b+q+1;(q?J2:J1)+=ok;if(LG)printf("R,%d,%d,%d,%.3f,%.3f,%.3f\n",seed,q,ok,c1,c2,c3);if(CK&&!ok)break;if(SE>0){bool go=(SE==2||c1>=a1m[q])&&(SE==3||c3>=a3m[q]);a1m[q]+=.02*(c1-a1m[q]);a3m[q]+=.02*(c3-a3m[q]);if(!go)break;(ok?JG:JB)++;}S=T;}
  n.fade();};
 auto post=[&](int s){for(int x=0;x<XF;x++)n.fade();now++;la[s]=now;if(!RK||gh()/4294967296.>=RP)return;VI cd;for(int m=0;m<=s;m++)if((RK==2||m%MK==0)&&(sg[m][0].size()||sg[m][1].size()))cd.push_back(m);if(cd.empty())return;if(RK==4){n.fade();return;}
  int m=cd[gh()%cd.size()];if(SC==3){double b=1;m=-1;for(int x:cd)if(x!=s&&cn6[x]<CAP){double u=(now-la[x])/(GP*pow(EX,cn6[x]));if(u>=b)b=u+1e-9,m=x;}if(m<0){n.fade();return;}cn6[m]++;}if(SC==1)m=cd.back();if(SC==2){double b=-1;for(int x:cd){double u=(now-la[x]+(x==s))/iv[x];if(u>b)b=u,m=x;}if(m!=s)iv[m]*=EX;}la[m]=now;jn++;jd+=s-m;reh(m,s);};

 if(HM){// 사람 실험의 틀. 0..HM-1을 섞어 R0번씩 배우고, SS번의 복습 사이마다 GAP번의 다른 경험, 마지막 복습 뒤 다른 경험을 겪으며 시험
  bool nofade=false;auto ex=[&](int s){int b=s*6+3*(g()%2);n.still();for(int q=0;q<3;q++){It S=vary(P[b+q],VL,gv);for(int u=0,l=DL+(DH>DL?gl()%(DH-DL+1):0);u<l;u++)n.tick(&S,min(u,2),true);if(!q)sg[s][(b/3)%2]=n.on;}if(!nofade){n.fade();n.fade();}};
  int fi=HM,fe=0;int ft=FT;auto fill=[&](int m){for(;m>0;m--){if(ft==1){n.fade();n.fade();continue;}nofade=ft==2;ex(fi);nofade=false;if(++fe==FR){fe=0;if(++fi==NE)fi=HM;}}};
  auto exam=[&](int ri){auto g0=n.g;auto gc0=gc;double x=0,y=0;for(int s=0;s<HM;s++)for(int h=0;h<2;h++)for(int r=0;r<8;r++)for(int w=0;w<2;w++){int b=s*6+3*h;n.still();for(int q=w;q<2;q++){It c=vary(P[b+q],VL,gc);for(int t=0;t<D;t++)n.tick(&c,t,false);}int k=-9;for(int t=0;t<12&&k<0;t++){n.tick(0,0,false);int i=id(n.out());if(i>=0&&P[i]!=P[b+1])k=i;}(w?y:x)+=k==b+2;}
   printf("M,%d,%d,%.2f,%.2f,%d\n",seed,ri,100*x/(HM*16),100*y/(HM*16),n.w.used());n.g=g0;gc=gc0;n.still();};
  puts("");VI od;for(int r=0;r<R0;r++)for(int s=0;s<HM;s++)od.push_back(s);mt19937 gm(seed+99);shuffle(od.begin(),od.end(),gm);for(int s:od)ex(s);exam(-1);
  for(int k=0;k<SS;k++){fill(GAP);if(RK)for(int r=0;r<RV;r++){VI o(HM);iota(o.begin(),o.end(),0);shuffle(o.begin(),o.end(),gm);for(int s:o){reh(s,s);n.fade();}}}
  ft=FU;Net S0=n;auto diag=[&](int ri){for(int c=0;c<8;c++){Net kp=n;if(c==1||c==5||c==7)n.si=S0.si;if(c==2||c==6||c==7)n.w=S0.w;if(c==3||c==6)n.v=S0.v;if(c==4||c==5||c==7)n.Q=S0.Q,n.e=S0.e;exam(ri*10+c);n=kp;}};int t=0;for(int ri:{0,16,64,128,256,512,1024}){fill(ri-t);t=ri;exam(ri);if(DG&&(ri==256||ri==1024))diag(ri);}
  printf("J,%d,%ld,%.3f,%.3f\n",seed,J0,J1/max(1.,(double)J0),J2/max(1.,(double)J0));return 0;}
 if(MIX){VI od;for(int s=0;s<NE;s++){reps[s]=NX?NX:lround(exp2(1+7*(gr()/4294967296.)));printf(",%d",reps[s]);for(int e=0;e<reps[s];e++)od.push_back(s);}mt19937 gm(seed+99);shuffle(od.begin(),od.end(),gm);for(int s:od){once(s);for(int x=0;x<XF;x++)n.fade();}}
 else for(int s=0;s<NE;s++){reps[s]=NX?NX:lround(exp2(1+7*(gr()/4294967296.)));printf(",%d",reps[s]);
  for(int e=0;e<reps[s];e++){int b=s*6+3*(g()%2);n.still();for(int q=0;q<3;q++){It S=vary(P[b+q],VL,gv);for(int u=0,l=DL+(DH>DL?gl()%(DH-DL+1):0);u<l;u++)n.tick(&S,min(u,2),true);if(!q)sg[s][(b/3)%2]=n.on;hg[q]=n.on;hh=(b/3)%2;}n.fade();post(s);}
  auto g0=n.g;auto gc0=gc;double a[2],b[2];test(s,VL,false,a,b);n.g=g0;gc=gc0;n.still();imm[s]=a[0];}
 printf("\nI,%d",seed);for(float a:imm)printf(",%.2f",a);puts("");
 // 무리의 원형
 FLON=false;CP.assign(6*NE,VF(MA));for(int a=0;a<6*NE;a++){n.still();for(int t=0;t<D;t++){n.tick(&P[a],t,false);for(int i:n.on)CP[a][i]++;}nrm(CP[a]);}
 FLON=true;{// 진단: 자주 겪은(32번 이상) 자극에서, 세포 하나가 몇 자극에 켜지나(켜진 세포만), 켜진 적 있는 세포 수, 자극마다 켜진 세포 가운데 그 자극에만 켜지는 비율
  VI cn(MA);int ns=0;for(int m=0;m<NE;m++)if(reps[m]>=32)for(int h=0;h<6;h++){ns++;for(int i=0;i<MA;i++)cn[i]+=CP[m*6+h][i]>0;}double t=0,u=0,o=0,k=0;for(int i=0;i<MA;i++)if(cn[i])t+=cn[i],u++;for(int m=0;m<NE;m++)if(reps[m]>=32)for(int h=0;h<6;h++)for(int i=0;i<MA;i++)if(CP[m*6+h][i]>0)k++,o+=cn[i]==1;printf("D,%d,%d,%.2f,%.0f,%.3f,%.1f\n",seed,ns,t/u,u,o/k,k/ns);}
 {auto sg0=n.g;auto gc1=gc;// 처음 보는 것(NP)을 무리로 가르는가: 변형 1개를 주고 제 원형을 처음 보는 것들 가운데서 찾는 비율. 조각 세포: 둘 이상의 자극에 켜지는 세포 가운데 그 자극들이 모두 같은 조각을 갖는 비율
  vector<VF> N0;auto code=[&](const It&x){VF v(MA);n.still();for(int t=0;t<D;t++){n.tick(&x,t,false);for(int i:n.on)v[i]++;}nrm(v);return v;};for(auto&p:NP)N0.push_back(code(p));int ok=0;double os=0;for(int a=0;a<(int)NP.size();a++){VF v=code(vary(NP[a],1,gc));double b=0;int bi=-1;for(int e=0;e<(int)N0.size();e++){double u=dot(v,N0[e]);if(u>b)b=u,bi=e;}ok+=bi==a;os+=dot(v,N0[a]);}
  double pc=0,mt=0;if(ZP)for(int i=0;i<MA;i++){VI l;for(int a=0;a<6*NE;a++)if(reps[a/6]>=32&&CP[a][i]>0)l.push_back(a);if(l.size()<2)continue;mt++;bool c=false;for(int z=0;z<4;z++){bool e=true;for(int a:l)e&=PZ[a][z]==PZ[l[0]][z];c|=e;}pc+=c;}
  printf("K,%d,%.3f,%.3f,%.3f,%.0f\n",seed,ok/double(NP.size()),os/NP.size(),mt?pc/mt:0,mt);n.g=sg0;gc=gc1;n.still();}
 for(int k=0;k<3;k++){vector<array<double,4>>r(NE);for(int m=0;m<NE;m++){double a[2],b[2];test(m,k,true,a,b);r[m]={a[0],b[0],a[1],b[1]};}for(int q=0;q<2;q++){printf("%c%d,%d",q?'C':'S',k,seed);for(auto&x:r)printf(",%.2f/%.1f",x[2*q],x[2*q+1]);puts("");}}
 // 변형 k에서: 틱마다 같은 자극끼리/다른 자극끼리 닮음, 세 틱을 합쳐 제 원형을 알아보는 비율과 같은 경험의 다른 자극으로 잘못 보는 비율
 for(int k=1;k<3;k++){double sm[4]={},df[4]={},ok=0,fr=0;int c=0,cf=0;vector<VF> last(4);for(int m=0;m<NE;m++)for(int h=0;h<6;h++){int a=m*6+h;vector<VF> v[2];for(int t=0;t<2;t++){v[t].assign(4,VF(MA));It x=vary(P[a],k,gc);n.still();for(int u=0;u<D;u++){n.tick(&x,u,false);for(int i:n.on)v[t][u][i]++,v[t][3][i]++;}for(auto&q:v[t])nrm(q);}
   double b=0;int bi=-1;for(int e=0;e<6*NE;e++){double u=dot(v[0][3],CP[e]);if(u>b)b=u,bi=e;}ok+=bi==a;if(reps[m]>=32)fr+=bi==a,cf++;for(int q=0;q<4;q++){sm[q]+=dot(v[0][q],v[1][q]);if(c)df[q]+=dot(v[0][q],last[q]);last[q]=v[0][q];}c++;}
  printf("G%d,%d",k,seed);for(double x:sm)printf(",%.3f",x/c);for(double x:df)printf(",%.3f",x/(c-1));printf(",%.3f,%.3f\n",ok/c,cf?fr/cf:-1);}
 if(DUMP){for(int a=0;a<6*NE;a++){printf("Q,%d,%d",seed,a);for(int c=0;c<SN;c++)printf(",%d",(int)P[a][c]);puts("");}for(int a=0;a<6*NE;a++)if(a%3<2)for(int r=0;r<DUMP;r++){n.still();It x=vary(P[a],VL,gc);for(int t=0;t<D;t++)n.tick(&x,t,false);VI o=n.on;VF dr(MA);for(int j:o)for(int i=0;i<MA;i++)dr[i]+=n.w.a[j*MA+i];double b=-1;int bi=-1;for(int e=0;e<6*NE;e++)if(e!=a){double u=dot(dr,CP[e]);if(u>b)b=u,bi=e;}
   int L[2]={-9,-9};for(int t=0;t<12;t++){n.tick(0,0,false);int i=idc(n.on),s=id(n.out());if(L[0]==-9&&i>=0&&i!=a)L[0]=i;if(L[1]==-9&&s>=0&&s!=a)L[1]=s;}
   printf("B,%d,%d,%d,%d,%d,%d",seed,a,reps[a/6],bi,L[0],L[1]);for(int i:o)printf(",%d",i);puts("");}}
 {// X: 앞 자극과 가운데를 차례로 주고(감각 VL개 변형) 다음을 떠올린다. 고른 다음(무리, 감각)과 켜진 무리
  for(int s=0;s<NE;s++)for(int h=0;h<2;h++)for(int r=0;r<max(DUMP,4);r++){int b=s*6+3*h;n.still();for(int q=0;q<2;q++){It x=vary(P[b+q],VL,gc);for(int t=0;t<D;t++)n.tick(&x,t,false);}VI o=n.on;int L[2]={-9,-9};for(int t=0;t<12;t++){n.tick(0,0,false);int i=idc(n.on),k=id(n.out());if(L[0]==-9&&i>=0&&P[i]!=P[b+1])L[0]=i;if(L[1]==-9&&k>=0&&P[k]!=P[b+1])L[1]=k;}
   printf("X,%d,%d,%d,%d,%d",seed,b+2,reps[s],L[0],L[1]);for(int i:o)printf(",%d",i);puts("");}}
 {double t=0;int lw=0;for(int i=0;i<MA&&EI>0;i++){double u=0;for(int c=0;c<SN;c++)u+=n.si.a[c*MA+i];t+=u;lw+=u<4;}printf("Z,%d,%.3f,%.3f\n",seed,t/MA,lw/double(MA));}
 printf("J,%d,%ld,%.3f,%.3f,%ld,%ld\n",seed,J0,J1/max(1.,(double)J0),J2/max(1.,(double)J0),JG,JB);
 printf("H,%d,%ld,%.2f,%ld,%.3f\n",seed,jn,jd/max(1.,(double)jn),jh,jk/max(1.,3.*jh));
 printf("V,%d,%.3f,%.3f\n",seed,n.lo,n.hi);printf("T,%d,%.4f,%.4f\n",seed,OH/max(1.,double(OT)),NF/max(1.,double(NT)));
 printf("U,%d,%d,%d,%ld,%d\n",seed,n.w.used(),n.v.used(),HIT,EI>0||IW?n.si.used():MA*RF);
}
