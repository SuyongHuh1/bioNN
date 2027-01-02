#include "gen.hpp"
int main(){const int NR=7;const char*rn[NR]={"scene","noleak","triples only","minus run-mean","ends: both prefer","weight by conf .5","mean-pair norm"};
 for(int env:{1,2,3,4,5}){double one[NR]={},both[NR]={},al[NR]={};int NS=4000;
  for(int s=0;s<NS;s++){auto d=make(s+70000,env);bool c[NR][3];
   for(int mid=0;mid<3;mid++){int role[3];role[mid]=1;role[(mid+1)%3]=0;role[(mid+2)%3]=2;double w[NR][3]={},n[3]={};double b=0;
     int ref[3]={-1,-1,-1},cur[3]={-1,-1,-1};
      for(int k=0;k<1635;k++){int p=d.x[k],y=d.w[k]>>role[p]&1;for(int r=0;r<NR;r++)if(r!=1)for(double&v:w[r])v*=2047/2048.;
       if(cur[p]>=0&&cur[p]!=y)for(int a=0;a<3;a++){ref[a]=cur[a];cur[a]=-1;}
       if(cur[p]<0){cur[p]=y;int seen=0;for(int a=0;a<3;a++)seen+=cur[a]>=0&&ref[a]>=0;
        for(int q=0;q<3;q++)if(q!=p&&cur[q]>=0&&ref[q]>=0&&ref[p]>=0){double v=(cur[p]!=ref[p])==(cur[q]!=ref[q])?1:-1;int e=E(p,q);
          w[0][e]+=v;w[1][e]+=v;w[3][e]+=v-b;b+=(v-b)/64;w[6][e]+=(v-w[6][e])/256;w[5][e]+=v*(seen==3?1:.5);}
        if(seen==3)for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)w[2][E(i,j)]+=(cur[i]!=ref[i])==(cur[j]!=ref[j])?1:-1;}
      }
      for(int r=0;r<NR;r++)w[4][0]=w[0][0],w[4][1]=w[0][1],w[4][2]=w[0][2];
      int a=E(mid,(mid+1)%3),bb=E(mid,(mid+2)%3),q=3-a-bb;for(int r=0;r<NR;r++)c[r][mid]=min(w[r][a],w[r][bb])>w[r][q];}
   for(int r=0;r<NR;r++){one[r]+=(c[r][0]+c[r][1]+c[r][2])/3.;both[r]+=(c[r][0]*c[r][1]+c[r][1]*c[r][2]+c[r][0]*c[r][2])/3.;al[r]+=c[r][0]&&c[r][1]&&c[r][2];}}
  printf("%s\n",en[env]);for(int r=0;r<NR;r++)printf("  %-18s %.3f %.3f all %.3f\n",rn[r],one[r]/NS,both[r]/NS,al[r]/NS);}}
