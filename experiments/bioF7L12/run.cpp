// F7-L12. F7-L11에 세포가 굳는 규칙(AE 입구, AG 깎임)과 방금 꺼진 무리의 밀기(TB, s2)를 더했다. L11은 F7-L10에 읽는 연결의 새 규칙(VR)과 과정의 끝(re, he, RU)을 더했다. L10의 회로는 F7-L8의 Net에 지친 정도(ft)와 넘어갈 때의 지친 정도(hm 연결, hc 세포)를 더한 것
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
double FR_=.15;double ET_=.5,ER_=.1;double VR_=0;double AG_=0,AE_=0;double TB_=0,SR_=.1;int S1_=0,MX_=0;struct Net{VF ag,ae;VF s1,s2;VF ft,hm,hc,re,he;VF e,z,c,n,Q,d,du,mt;VI on,pre,pp,tr;VF mp,st;mt19937 gf{31};float lo=0,hi=1,ul=1;It px{},lx{};Pr v,w,si;VF ck;vector<VI> in;vector<char> mk;VI z0;bool reach(int i,int c){return RC>=32||((c/8-z0[i]+4)%4)<RC/8;}mt19937 g,gsh{99};
 void init(int seed){ck.assign(SN*MA,0);g.seed(seed*31+106);e.assign(MA,0);z=c=n=Q=d=e;v.init(SN,MA);w.init(MA,MA);mt19937 h(seed*31+7);in.assign(MA,{});z0.assign(MA,0);if(RC<32)for(auto&a:z0)a=h()%4;for(int i=0;i<MA;i++){VI o;for(int c=0;c<SN;c++)if(reach(i,c))o.push_back(c);shuffle(o.begin(),o.end(),h);in[i].assign(o.begin(),o.begin()+RF);}
  // 입구의 세기. 처음에는 고른 1(IW 0) 또는 합이 RF인 무작위(IW 1)
  if(EI>0||IW){si.init(SN,MA);for(int i=0;i<MA;i++){float t=0;for(int c:in[i])t+=si.a[c*MA+i]=IW?h()/4294967296.:1;for(int c:in[i])si.a[c*MA+i]*=RF/t;}}
  // 세포끼리 이어질 수 있는 자리. PC는 그 비율이고, 받는 힘은 1/PC배로 맞춘다
  if(PC<1){mk.assign(MA*MA,0);for(auto&m:mk)m=h()/4294967296.<PC;}}
 void still(){ft.assign(MA,0);if(hm.empty())hm.assign(MA*MA,-1),hc.assign(MA,-1),re.assign(MA,0),he.assign(MA,-1),ag.assign(MA,0),ae.assign(MA,0),s1.assign(MA*MA,0),s2.assign(MA*MA,0);fill(z.begin(),z.end(),0);on.clear();mp.assign(MA,0);st.assign(MA,0);pre.clear();pp.clear();tr.clear();}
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
    if(IR>0||IS>0)for(int j:pre){int j2=to[tq++];float bad=0,good=0;const float*A=&w.a[j*MA];for(int i=0;i<MA;i++)bad+=wr[i]*A[i];for(int i:on)good+=A[i];if(KU>0&&bad+good>.5){float r=max(0.f,(good-bad)/(good+bad));if(r>0)for(int c=0;c<SN;c++)if(px[c]){float&x=ck[c*MA+j];x+=KU*r*(1-x);}}float l=bad+good>.5?max(0.,(bad/(bad+good)-LT)/(1-LT)):0;if(l<=0)continue;if(AG_>0){ag[j]+=l;l/=1+ag[j]/float(AG_);}for(int k:pp){int q=k*MA+j2;w.a[q]*=1-IR*l*(PW?1-w.p[q]:1);}if(IS>0&&EI>0){float cut=0,ot=0;int no=0;for(int c=0;c<SN;c++){int q=c*MA+j2;if(px[c]){float x=si.a[q]*IS*l*((PW||IPW)?1-si.p[q]:1)*(KU>0?1-ck[q]:1);si.a[q]-=x;cut+=x;}else ot+=si.a[q],no++;}if(NR&&cut>0)for(int c=0;c<SN;c++)if(!px[c]){int q=c*MA+j2;si.a[q]+=NR==1||ot<1e-3f?cut/no:cut*si.a[q]/ot;}}}
    for(int j:old){float*a=&w.a[j*MA],*p=&w.p[j*MA];for(int i=0;i<MA;i++)if(wr[i]>0){if(SGN)a[i]=max(-1.f,a[i]-float(WD)*wr[i]*(PW?1-p[i]:1));else a[i]*=1-WD*wr[i]*(PW?1-p[i]:1);}}}
   if(learn&&ext&&old.size()){VF t(MA,0);for(int i:on)t[i]=1;for(int j:old)for(int i=0;i<MA;i++){float&x=s1[j*MA+i];x+=float(SR_)*(t[i]-x);}for(int j:pp)for(int i=0;i<MA;i++){float&x=s2[j*MA+i];x+=float(SR_)*(t[i]-x);}}
   if(learn&&ext){for(int j:old){for(int i:on)if(i!=j){float&x=hm[j*MA+i];x=x<0?ft[j]:x+.3f*(ft[j]-x);}re[j]*=1-ER_;float&y=hc[j];y=y<0?ft[j]:y+.3f*(ft[j]-y);}VF nf(MA,0);for(int i:on)nf[i]=ft[i]+float(FR_)*(1-ft[i]);ft=nf;}
   for(int j:old)for(int i:on)if(i!=j&&(PC>=1||mk[j*MA+i])){if(L3&&LP){int q=j*MA+i;w.a[q]+=ETA*(1-w.a[q])*max(0.f,1-rc[i]/float(RTT*1.5));w.k[q]=1;HIT++;}else if(WM==2&&pd.size()&&pd[i])w.k[j*MA+i]=1;else w.hit(j,i);}
   // 예상했는데 켜지지 않은 세포로 가는 연결은 약해진다. 오래가는 연결은 덜
   for(int i:pr)if(!fr[i])for(int j:old){int q=j*MA+i;w.a[q]*=1-WD*(1-w.p[q]);WRONG++;}
   if(ext)for(int i:on)ae[i]++;
   VF pe(SN,0),pv(SN,0);if(ext)for(int c=0;c<SN;c++)for(int i:on){if(EI>0)pe[c]+=si.a[c*MA+i]/KA;pv[c]+=v.a[c*MA+i]/KA;}
   if(ext)for(int i:on){for(int c=0;c<SN;c++){if(VR_>0){float&x=v.a[c*MA+i];x+=float(VR_)*((*ext)[c]-x);}else if(VM){int q=c*MA+i;v.a[q]=min(1.f,max(0.f,v.a[q]+float(ETA)*((*ext)[c]-pv[c])*((*ext)[c]?1:1-v.p[q])));if((*ext)[c])v.k[q]=1;}else if((*ext)[c])v.hit(c,i);}e[i]=1;
    // 켜진 세포의 입구는 방금 본 감각 쪽으로 옮겨간다. 오래가는 입구일수록 덜(PP 1)
    if(EI>0)for(int c=0;c<SN;c++)if(reach(i,c)){int q=c*MA+i;si.a[q]+=EI*(AE_>0?1/(1+ae[i]/float(AE_)):1)*(ML>0?1-float(ML)*du[i]*max(0.f,1-mt[i]):1)*(PP?1-si.p[q]:1)*((*ext)[c]*RF/8.f-(EM?pe[c]:si.a[q]));if(si.a[q]<0)si.a[q]=0;if((*ext)[c])si.k[q]=1;}}} if(CHG==2&&ext)mp=mn;}
 void fade(){for(int i=0;i<MA;i++)c[i]+=CD*(n[i]-c[i]),n[i]=0;if(VR_<=0)v.fade(c);w.fade(c);Q=w.load();if(EI>0){VF t=si.a;si.fade(c);si.a=t;if(MB>0||ML>0){du.assign(MA,0);VF w8(MA,1e-6f);for(int c=0;c<SN;c++)for(int i=0;i<MA;i++){float a=si.a[c*MA+i];du[i]+=a*si.p[c*MA+i];w8[i]+=a;}for(int i=0;i<MA;i++)du[i]/=w8[i];}if(YI>0){VF b=si.load();for(int i=0;i<MA;i++)Q[i]+=YI/BX*KA/8*PC*b[i];}}for(auto&a:e)a*=1-ED;}
 // 과정이 끝나면 켜져 있던 세포가 "아무것도 아님"으로 가는 힘과, 그때의 지친 정도를 새긴다
 void close(){for(int j:on){re[j]+=ER_*(1-re[j]);he[j]=he[j]<0?ft[j]:he[j]+.3f*(ft[j]-he[j]);}}
 It out(){float s[SN]={},t[SN];It o{};if(on.empty())return o;for(int c=0;c<SN;c++)for(int i:on)s[c]+=v.a[c*MA+i];copy(s,s+SN,t);nth_element(t,t+7,t+SN,greater<>());for(int c=0;c<SN;c++)o[c]=s[c]>=t[7]&&s[c]>0;return o;}};
It vary(It p,int k,mt19937&g){int na=0;for(char b:p)na+=b;if(na<1||na>=SN)return p;for(int q=0;q<k;q++){int a,b;do a=g()%SN;while(!p[a]);do b=g()%SN;while(p[b]);p[a]=0;p[b]=1;}return p;}
int id(const It&o){int na=0;for(char b:o)na+=b;if(!na)return -1;double b=0;int bi=-1;for(size_t e=0;e<P.size();e++){double u=0;for(int c=0;c<SN;c++)u+=o[c]&&P[e][c];u/=sqrt(na*8.);if(u>b)b=u,bi=e;}return b<.7?-1:bi;}
vector<VF> CP;double dot(const VF&a,const VF&b){double u=0;for(size_t i=0;i<a.size();i++)u+=a[i]*b[i];return u;}void nrm(VF&a){double l=sqrt(dot(a,a));if(l)for(float&b:a)b/=l;}
int idc(const VI&on){double b=0;int bi=-1;for(size_t a=0;a<CP.size();a++){double u=0;for(int i:on)u+=CP[a][i];u/=sqrt(KA);if(u>b)b=u,bi=a;}return b<.35?-1:bi;}


int NP_=8,LEN=12,RX=64,JT=0,GENR=1,SHR=0,LMIN=2,LMAX=9;double TH_=.15;
struct Play{vector<It> s;VI t;bool end=false;};int SEQ=0,P0=0,P1=0;int RU_=0;bool ENDS=true;int NOIS=1,SNAP=0;
int main(int ac,char**av){_mm_setcsr(_mm_getcsr()|0x8040);int seed=atoi(av[1]);map<string,double*>pm{{"BX",&BX},{"G0",G},{"G1",G+1},{"G2",G+2},{"GA",&GA},{"FZ",&FZ},{"PC",&PC},{"EI",&EI},{"YI",&YI},{"WD",&WD},{"RT",&RT},{"RS",&RS},{"RTT",&RTT},{"CT",&CT},{"TK",&TK},{"CR",&CR},{"KU",&KU},{"RP",&RP},{"DG",&DG},{"PI",&PI},{"MB",&MB},{"ML",&ML},{"SG",&SG},{"PD",&PD},{"RE",&RE},{"SE",&SE},{"EX",&EX},{"GP",&GP},{"IR",&IR},{"IS",&IS},{"SHF",&SHF},{"LT",&LT},{"IU",&IU}};map<string,int*>pi{{"NE",&NE},{"OV",&OV},{"NX",&NX},{"MA",&MA},{"KA",&KA},{"RF",&RF},{"VL",&VL},{"IW",&IW},{"PP",&PP},{"EP",&EP},{"EM",&EM},{"WM",&WM},{"VM",&VM},{"ZP",&ZP},{"RC",&RC},{"NV",&NV},{"DUMP",&DUMP},{"ONS",&ONS},{"LP",&LP},{"PW",&PW},{"REC",&REC},{"WS",&WS},{"MIX",&MIX},{"SGN",&SGN},{"TR",&TR},{"SH",&SH},{"CHG",&CHG},{"NR",&NR},{"IPW",&IPW},{"RK",&RK},{"MK",&MK},{"REF",&RS2},{"CK",&CK},{"LG",&LG},{"SC",&SC},{"HD",&HD},{"XF",&XF},{"CAP",&CAP},{"SP",&SP},{"HM",&HM},{"R0",&R0},{"GAP",&GAP},{"RV",&RV},{"SS",&SS},{"FR",&FR},{"FT",&FT},{"FU",&FU},{"LK",&LK},{"FL",&FL},{"DL",&DL},{"DH",&DH},{"TD",&TD}};


 pi["NP"]=&NP_;pi["LEN"]=&LEN;pi["RX"]=&RX;pi["JT"]=&JT;pi["GENR"]=&GENR;pi["SHR"]=&SHR;pi["LMIN"]=&LMIN;pi["LMAX"]=&LMAX;pm["FRT"]=&FR_;pm["TH"]=&TH_;pm["ET"]=&ET_;pi["RU"]=&RU_;pi["SEQ"]=&SEQ;pm["TB"]=&TB_;pm["AG"]=&AG_;pm["AE"]=&AE_;pm["SR"]=&SR_;pi["S1"]=&S1_;pi["NOIS"]=&NOIS;pi["SNAP"]=&SNAP;pm["VR"]=&VR_;pm["ER"]=&ER_;
 for(int a=2;a+1<ac;a+=2){string k=av[a];if(pi.count(k))*pi[k]=atoi(av[a+1]);else *pm.at(k)=atof(av[a+1]);}
 mt19937 gen(seed+578654);vector<vector<array<int,2>>> bk(4);for(auto&b:bk){vector<array<int,2>> all;for(int x=0;x<8;x++)for(int y=0;y<x;y++)all.push_back({y,x});shuffle(all.begin(),all.end(),gen);b.assign(all.begin(),all.begin()+8);}
 int NS=NP_*LEN,ov=5,miss=0;while((int)P.size()<NS){It p{};for(int z=0;z<4;z++){int k=gen()%8;for(int c:bk[z][k])p[z*8+c]=1;}bool ok=true;for(auto&q:P){int ip=0;for(int c=0;c<SN;c++)ip+=p[c]&&q[c];ok&=ip<=ov;}if(ok)P.push_back(p);else if(++miss>300000)ov++,miss=0;}
 vector<VI> st(NP_),du(NP_);for(int p=0;p<NP_;p++)for(int k=0;k<LEN;k++)st[p].push_back(p*LEN+k),du[p].push_back(LMIN+gen()%(LMAX-LMIN+1));
 if(SHR)for(int p=0;p+1<NP_;p+=2)st[p+1][LEN/2]=st[p][LEN/2];// 두 과정이 가운데서 같은 자극을 지난다
 mt19937 gv(seed+55),gl(seed+88),gm(seed+99),gc(seed+66),gx(seed+123);
 typedef function<Play(int)> Src;
 auto learn=[&](Net&n,int sd,Src src,int noise,bool jit=false){n.init(sd);n.w.sp=SP>0;n.v.sp=SP>1;n.w.sg=n.v.sg=SG>0||PD!=1;n.w.pr=n.v.pr=PD;n.si.sg=PI!=1;n.si.pr=PI;VI o;for(int p=0;p<NP_;p++)for(int r=0;r<RX;r++)o.push_back(p);if(SEQ){shuffle(o.begin(),o.begin()+o.size()/2,gm);shuffle(o.begin()+o.size()/2,o.end(),gm);}else shuffle(o.begin(),o.end(),gm);
  for(int p:o){Play y=src(p);n.still();for(size_t k=0;k<y.s.size();k++){It S=vary(y.s[k],noise,gv);int l=y.t[k];if(JT&&jit)l=max(1,l+int(gl()%3)-1);for(int u=0;u<l;u++)n.tick(&S,min(u,2),true);}if(y.end)n.close();n.fade();n.fade();}};
 // 떠올리기. mode 0 순서만(머묾 고정), 1 연결에 새긴 시간, 2 세포에 새긴 시간, 3 연결의 시간을 뒤섞음. clean 다음을 감각으로 그려 다시 느낌
 VI perm(MA);iota(perm.begin(),perm.end(),0);shuffle(perm.begin(),perm.end(),gx);
 auto play=[&](Net&n,It cue,int mode,bool clean,double rate,int cut){Play y;n.still();for(int t=0;t<3;t++)n.tick(&cue,t,false);VI pv;VI on=n.on;It S=clean?cue:n.out();{VI k=n.on;S=n.out();n.on=k;}int t=2;// 단서 3틱째가 막 지났다
  float f=1-pow(1-rate,2);for(int step=0;step<LEN+6;step++){bool go=false;VI nx;float E=0,H=0;for(int j:on)E+=n.re[j]/KA,H+=max(0.f,n.he[j])/KA;if(RU_){VF a(MA,0);VF&w0=S1_?n.s1:n.w.a;for(int j:on)for(int i=0;i<MA;i++)a[i]+=w0[j*MA+i];for(int i:on)a[i]=0;nth_element(a.begin(),a.begin()+KA,a.end(),greater<>());float u=0;for(int k=0;k<KA;k++)u+=a[k]/KA/KA;E=E/(E+u+1e-6);}bool fin=ENDS&&E>ET_;for(;t<60;){t++;f+=rate*(1-f);if(fin){if(mode==0?t>=6:f>=H-.01f){y.end=true;break;}continue;}VF a(MA,0),b(MA,0);for(int j:on){const float*w=S1_?&n.s1[j*MA]:&n.w.a[j*MA];for(int i=0;i<MA;i++)if(w[i]>.02f){a[i]+=w[i];float h=mode==0?0:mode==1?n.hm[j*MA+i]:mode==2?n.hc[j]:n.hm[j*MA+i];b[i]+=w[i]/(1+exp(-(f-h+.01f)/.01f));}}
     for(int i:on)a[i]=b[i]=0;auto top=[&](VF&x){VF q=x;nth_element(q.begin(),q.begin()+KA,q.end(),greater<>());float u=0;for(int k=0;k<KA;k++)u+=q[k]/KA/KA;return u;};float U=top(a),V=mode==0?(t>=(LMIN+LMAX+1)/2?U:0):top(b);if(U<TH_){break;}
     if(V>=.5f*U){if(TB_>0)for(int j:pv){const float*w=&n.s2[(MX_?perm[j]:j)*MA];for(int i=0;i<MA;i++)a[i]+=float(TB_)*w[i];}for(int i:on)a[i]=0;vector<pair<float,int>> v(MA);for(int i=0;i<MA;i++)v[i]={a[i]+(gx()%1000)*1e-6f,i};partial_sort(v.begin(),v.begin()+KA,v.end(),greater<>());for(int k=0;k<KA;k++)nx.push_back(v[k].second);go=true;break;}}
    y.s.push_back(S);y.t.push_back(t);if(!go)break;if(clean){VI old=on;n.on=nx;It T=n.out();n.on=old;for(int u=0;u<3;u++)n.tick(&T,u,false);on=n.on;S=n.out();}else{pv=on;on=nx;n.on=nx;S=n.out();}t=0;f=0;if((int)y.s.size()>=cut)break;}
  return y;};
 auto score=[&](const char*nm,int gen_,Net&n,int mode,bool clean,double rate,int from){double steps=0,full=0,terr=0,near=0,tot=0,ends=0;int c=0,tc=0;vector<double> A,B;for(int p=P0;p<(P1?P1:NP_);p++)for(int r=0;r<4;r++){int k0=from<0?gx()%(LEN/2)+1:0;Play y=play(n,vary(P[st[p][k0]],1,gc),mode,clean,rate,LEN+4);int ok=0,N=LEN-1-k0;for(int k=1;k<=N&&k<(int)y.s.size();k++){if(id(y.s[k])==st[p][k0+k])ok++;else break;}steps+=double(ok)/N;full+=ok==N;ends+=ok==N&&y.end&&(int)y.s.size()==N+1;
   for(int k=0;k<=ok&&k<N;k++){double a=y.t[k],b=du[p][k0+k];if(k==0&&b<3)continue;terr+=fabs(log2(a/b));near+=fabs(a-b)<=1;A.push_back(a);B.push_back(b);tc++;}c++;}
  double ma=0,mb=0,ab=0,aa=0,bb=0;for(size_t i=0;i<A.size();i++)ma+=A[i]/A.size(),mb+=B[i]/B.size();for(size_t i=0;i<A.size();i++)ab+=(A[i]-ma)*(B[i]-mb),aa+=pow(A[i]-ma,2),bb+=pow(B[i]-mb,2);
  printf("R,%s,%d,%.1f,%.1f,%.1f,%.1f,%.3f,%.3f\n",nm,gen_,100*steps/c,100*full/c,100*ends/c,100*near/max(1,tc),aa>0&&bb>0?ab/sqrt(aa*bb):0,ma/max(1e-9,mb));};
 static Net n;learn(n,seed,[&](int p){Play y;for(int k=0;k<LEN;k++)y.s.push_back(P[st[p][k]]),y.t.push_back(du[p][k]);y.end=true;return y;},1,true);
 score("all",0,n,1,false,FR_,0);if(SEQ){P1=NP_/2;score("old",0,n,1,false,FR_,0);P0=NP_/2;P1=NP_;score("new",0,n,1,false,FR_,0);P0=P1=0;}
 TB_=1;score("trace",0,n,1,false,FR_,0);TB_=0;
 {// 실제 자극을 다시 주어 켜지는 묶음 G. 흔들어 두 번 준 것이 같은가(안정), 연결이 다음 묶음을 고르는가, 다른 장면과 겹치나
  auto path=[&](int p,int noise){static Net a;a=n;a.still();vector<VI> g;for(int k=0;k<LEN;k++){It S=vary(P[st[p][k]],noise,gx);for(int u=0;u<3;u++)a.tick(&S,u,false);VI o=a.on;sort(o.begin(),o.end());g.push_back(o);}return g;};
  auto ov=[&](const VI&a,const VI&b){int c=0;for(int x:a)for(int y:b)c+=x==y;return c/double(KA);};double sta=0,hit=0,wt=0,cmp=0,sh=0,first=0;int nn=0;vector<VI> all;vector<int> use(MA,0);
  for(int p=0;p<NP_;p++){auto g=path(p,0),h=path(p,1);for(int k=0;k<LEN;k++){sta+=ov(g[k],h[k]);nn++;all.push_back(g[k]);for(int x:g[k])use[x]++;if(k+1<LEN){VF a(MA,0);for(int q:g[k])for(int i=0;i<MA;i++)a[i]+=n.w.a[q*MA+i]/KA;for(int q:g[k])a[q]=0;double t=0;for(int q:g[k+1])t+=a[q]/KA;wt+=t;VI o(MA);iota(o.begin(),o.end(),0);partial_sort(o.begin(),o.begin()+KA,o.end(),[&](int x,int y){return a[x]>a[y];});VI top(o.begin(),o.begin()+KA);hit+=ov(top,g[k+1]);double u=0;for(int q:top)u+=a[q]/KA;cmp+=u;}}}
  int us=0,mx=0;for(int x:use)us+=x>0,mx=max(mx,x);for(size_t x=0;x<all.size();x++){double b=0;for(size_t y=0;y<all.size();y++)if(x!=y)b=max(b,ov(all[x],all[y]));sh+=b/all.size();}
  double m=NP_*(LEN-1);printf("G,%.3f,%.3f,%.3f,%.3f,%.3f,%d,%d,%d\n",sta/nn,hit/m,wt/m,cmp/m,sh,us,mx,n.w.used());}
 printf("U,%d\n",n.w.used());}
