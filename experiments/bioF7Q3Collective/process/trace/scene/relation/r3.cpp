#include "gen.hpp"
int main(){const int NR=8;const char*rn[NR]={"scene(all pairs)","keep older ref","trigger pairs only","trig+keep","keep,-th1/16","trig, e&f only..","decay256 keep","keep both-seen"};
 for(int env:{0,6,1,2,3,4,5}){double one[NR]={},both[NR]={},thr[NR]={},bt[NR]={};double rk[NR][4]={};double ind[NR]={};int NS=3000;
  for(int s=0;s<NS;s++){auto d=make(s+50000,env);bool c[NR][3],t[NR][3];
   // null: independent increments for false-open check
   for(int mid=0;mid<3;mid++){int role[3];role[mid]=1;role[(mid+1)%3]=0;role[(mid+2)%3]=2;double w[NR][3]={};
     for(int r=0;r<NR;r++){int ref[3]={-1,-1,-1},cur[3]={-1,-1,-1};bool keep=r==1||r==3||r==4||r==6||r==7,trig=r==2||r==3||r==5;int tp=-1;
      for(int k=0;k<1635;k++){int p=d.x[k],y=d.w[k]>>role[p]&1;double lk=r==6?255/256.:2047/2048.;for(double&v:w[r])v*=lk;
       if(cur[p]>=0&&cur[p]!=y){for(int a=0;a<3;a++){if(cur[a]>=0)ref[a]=cur[a];else if(!keep)ref[a]=-1;cur[a]=-1;}tp=p;}
       if(cur[p]<0){cur[p]=y;for(int q=0;q<3;q++)if(q!=p&&cur[q]>=0&&ref[q]>=0&&ref[p]>=0){if(trig&&q!=tp&&p!=tp)continue;
         bool a=cur[p]!=ref[p],b=cur[q]!=ref[q];double v=a==b?1:-1;if(r==4)v-=1/16.;w[r][E(p,q)]+=v;}}
      }
      int a=E(mid,(mid+1)%3),b=E(mid,(mid+2)%3),q=3-a-b;c[r][mid]=min(w[r][a],w[r][b])>w[r][q];t[r][mid]=w[r][a]>0&&w[r][b]>0&&w[r][q]<=0;
      ind[r]+=w[r][q]/3;
      for(int z=0;z<4;z++){double kp=.25*(z+1);auto op=[&](int p,int q2){double v=w[r][E(p,q2)];auto mx=[&](int n){double m=0;for(int o=0;o<3;o++)if(o!=n)m=max(m,w[r][E(n,o)]);return m;};return v>0&&(v>=kp*mx(p)||v>=kp*mx(q2));};
        rk[r][z]+=(op(mid,(mid+1)%3)&&op(mid,(mid+2)%3)&&!op((mid+1)%3,(mid+2)%3))/3.;}
     }}
   auto P=[](bool*c){return (c[0]*c[1]+c[1]*c[2]+c[0]*c[2])/3.;};
   for(int r=0;r<NR;r++){one[r]+=(c[r][0]+c[r][1]+c[r][2])/3.;both[r]+=P(c[r]);thr[r]+=(t[r][0]+t[r][1]+t[r][2])/3.;bt[r]+=P(t[r]);}}
  printf("%s\n",en[env]);for(int r=0;r<NR;r++)printf("  %-20s rel %.3f/%.3f thr0 %.3f/%.3f  either-k.25..1: %.3f %.3f %.3f %.3f ind %.1f\n",rn[r],one[r]/NS,both[r]/NS,thr[r]/NS,bt[r]/NS,rk[r][0]/NS,rk[r][1]/NS,rk[r][2]/NS,rk[r][3]/NS,ind[r]/NS);
 }}
