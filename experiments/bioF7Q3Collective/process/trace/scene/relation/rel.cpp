// relation learning only, exact routes. environment generator copied from overlap/design.hpp
#include <bits/stdc++.h>
using namespace std;
vector<int> itinerary(int seed){
    mt19937 gen(seed+190721);int pathN[]={16,8,0,8,8,0,8,16};
    vector<int> adj[8],stack{0},path;
    for(int i=0;i<8;i++){for(int j=0;j<8;j++)adj[i].insert(adj[i].end(),pathN[j],i^j);shuffle(adj[i].begin(),adj[i].end(),gen);}
    while(!stack.empty()){int i=stack.back();if(adj[i].empty()){path.push_back(i);stack.pop_back();}else{stack.push_back(adj[i].back());adj[i].pop_back();}}
    reverse(path.begin(),path.end());return path;}
enum{ITAG,IPROD1,IPROD1C,IPROD2,IPROD2C,NEST,NR};
const char*rn[]={"tag(old)","prod,prev","prod,prev,chg","prod,age<=1","prod,age<=1,chg","nested"};
int E(int a,int b){return a+b-1;} //01->0 02->1 12->2
int main(){
  const char* en[]={"grid","iid","both","skew","burst","mix"};
  int NS=2000;
  for(int env=0;env<6;env++){
    double okT[NR]={},okR[NR]={},bT[NR]={},bR[NR]={};double bay=0,bayB=0;
    for(int s=0;s<NS;s++){
      auto st=itinerary(500000+s);mt19937 g(900000+s);auto U=[&]{return g()/4294967296.;};
      vector<int>h(513);for(int i=0;i<513;i++){h[i]=i;if(env==2&&i%2)h[i]=i-1+2*(g()%2);}
      vector<int>x(1635);int pm[3]={0,1,2};shuffle(pm,pm+3,g);double pr[3]={1/3.,1/3.,1/3.};
      if(env==3||env==5){pr[pm[0]]=.1;pr[pm[1]]=.3;pr[pm[2]]=.6;}
      for(int k=0;k<1635;k++){ if(env==0){if(k%3==0)shuffle(pm,pm+3,g);x[k]=pm[k%3];continue;}
        if(env>=4&&k&&U()<.85){x[k]=x[k-1];continue;} double u=U();x[k]=u<pr[0]?0:u<pr[0]+pr[1]?1:2;}
      bool cT[NR][3],cR[NR][3],cB[3];
      for(int mid=0;mid<3;mid++){
        int role[3];role[mid]=1;role[(mid+1)%3]=0;role[(mid+2)%3]=2;
        vector<int>y(1635);for(int k=0;k<1635;k++){int w=k<1539?st[h[k/3]]:7;y[k]=w>>role[x[k]]&1;}
        // rules
        double w[NR][3]={};int age[3]={9,9,9},span[3]={9,9,9},bit[3]={},last[3]={-1,-1,-1};
        int pz[2][3];memset(pz,-1,sizeof pz);int ps[2][3][2];memset(ps,-1,sizeof ps);
        for(int k=0;k<1635;k++){int p=x[k];for(int&a:age)a=min(9,a+1);
          for(auto&r:w)for(double&v:r)v*=2047./2048;
          int L=age[p];bool e=last[p]>=0&&y[k]!=last[p];
          for(int q=0;q<3;q++)if(q!=p&&last[q]>=0){int i=E(p,q);int a=age[q],M=span[q];bool f=bit[q];
            if(L<7&&a<=2&&M<=6&&max(L,M)>=3&&abs(L-a-M)<=2){double t=1/16.,sc;
              if(L>=3&&M>=3)sc=4*e*f-(1+t)*(e+f);else{bool ee=e,ff=f;if(M<3)swap(ee,ff);sc=2*ee*(2*ff-1-t);}w[ITAG][i]+=sc;}
            if(L<7&&a+M<=L&&M<9)w[NEST][i]+=2*f*(2*e-1);
            for(int z=0;z<2;z++)if(a<=z+1){int lo=min(p,q);int sp=p==lo?y[k]:last[q],sq=p==lo?last[q]:y[k];
              if(ps[z][i][0]>=0){bool c1=sp!=ps[z][i][0],c2=sq!=ps[z][i][1];double v=c1==c2?1:-1;
                w[IPROD1+2*z][i]+=v; if(c1||c2)w[IPROD1C+2*z][i]+=v;}
              ps[z][i][0]=sp;ps[z][i][1]=sq;}
          }
          span[p]=L;age[p]=0;bit[p]=e;last[p]=y[k];}
        int a=E(mid,(mid+1)%3),b=E(mid,(mid+2)%3),c=3-a-b;
        for(int r=0;r<NR;r++){cT[r][mid]=w[r][a]>0&&w[r][b]>0&&w[r][c]<=0;cR[r][mid]=min(w[r][a],w[r][b])>w[r][c];}
        // ideal observer
        double P[3][8]={};for(int m=0;m<3;m++)P[m][0]=1;
        auto lik=[&](int f,int s){for(int j=0;j<3;j++){int k=3*f+j;if((s>>x[k]&1)!=y[k])return 0.;}return 1.;};
        double K[3][8]={};int base[8]={0,0,1,3,4,6,7,7};
        for(int m=0;m<3;m++)for(int b0:base){int v=b0;int b1=v>>1&1,bm=v>>m&1;if(m!=1&&b1!=bm)v^=(1<<1)|(1<<m);K[m][v]+=.125;}
        int step=env==2?2:1;
        for(int m=0;m<3;m++)for(int s0=0;s0<8;s0++)P[m][s0]*=lik(0,s0);
        for(int f=0;f+step<513;f+=step){double Q[3][8]={},tot=0;
          for(int m=0;m<3;m++)for(int a0=0;a0<8;a0++)if(P[m][a0]>0)for(int b0=0;b0<8;b0++){double t=0;
            if(step==1)t=K[m][a0^b0];else{for(int c0=0;c0<8;c0++)t+=K[m][a0^c0]*K[m][c0^b0];t*=.5*(lik(f+1,a0)+lik(f+1,b0));}
            Q[m][b0]+=P[m][a0]*t*lik(f+step,b0);}
          for(auto&r:Q)for(double v:r)tot+=v;for(int m=0;m<3;m++)for(int z=0;z<8;z++)P[m][z]=Q[m][z]/tot;}
        double pm3[3]={};for(int m=0;m<3;m++)for(double v:P[m])pm3[m]+=v;
        cB[mid]=max_element(pm3,pm3+3)-pm3==mid;
      }
      auto pair=[](bool*c){return (c[0]*c[1]+c[1]*c[2]+c[0]*c[2])/3.;};
      for(int r=0;r<NR;r++){okT[r]+=(cT[r][0]+cT[r][1]+cT[r][2])/3.;okR[r]+=(cR[r][0]+cR[r][1]+cR[r][2])/3.;bT[r]+=pair(cT[r]);bR[r]+=pair(cR[r]);}
      bay+=(cB[0]+cB[1]+cB[2])/3.;bayB+=pair(cB);
    }
    printf("%-6s ideal one %.3f both %.3f\n",en[env],bay/NS,bayB/NS);
    for(int r=0;r<NR;r++)printf("   %-16s thr0: one %.3f both %.3f | rel: one %.3f both %.3f\n",rn[r],okT[r]/NS,bT[r]/NS,okR[r]/NS,bR[r]/NS);
  }}
