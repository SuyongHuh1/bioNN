#include "gen.hpp"
#define main main_old
#include "loc.cpp"
#undef main
int main(){int NS=300;
 struct Wt{const char*n;int kind;double a;};vector<Wt> ws={{"flat",0,0},{"own visits .5",1,.5},{"own visits .75",1,.75},{"time .8",2,.8},{"time .7",2,.7},{"time .6",2,.6},{"last flip+time.8",3,.8},{"open .8 trace",4,.8},{"open .9 trace",4,.9}};
 for(int env:{1,2,3,4,5}){printf("%s\n",en[env]);
  for(auto&wt:ws){double a=0,b=0,n=0,a2=0,b2=0;double ar=0,worst=0;
   for(int str:{1,2})for(int s=0;s<NS;s++){Str d=mk(s,env,str,8);
     struct C{int first[2]={-1,-1},lastv[2]={-1,-1},run[2]={};int seen[2]={};int fl[2]={};double tr[2]={};double w=0;}c[3];
     for(int k=0;k<(int)d.x.size();k++){int p=d.x[k],y=d.w[k]>>p&1;for(auto&z:c)for(double&t:z.tr)t*=wt.a;
       for(int q=0;q<3;q++)if(q!=p){auto&z=c[E(p,q)];int i=p<q?0:1,j=1-i;
         bool flipq=z.first[j]>=0&&z.first[j]!=z.lastv[j];
         if(z.lastv[i]>=0){double g=0;
           if(wt.kind<4){if(flipq){g=1;if(wt.kind==1)g=pow(wt.a,max(0,z.run[j]-2));if(wt.kind==2)g=pow(wt.a,k-z.seen[i]-3);if(wt.kind==3)g=pow(wt.a,k-z.fl[j])*pow(wt.a,0);}}
           else g=z.tr[j];
           z.w+=g*(y!=z.lastv[i]?1:-1);}
         if(z.lastv[i]>=0&&y!=z.lastv[i])z.fl[i]=k;
         // leaky trace of own change that happened while partner silent (signed by parity)
         if(z.first[i]<0){z.tr[i]=0;} else if(y!=z.lastv[i])z.tr[i]=z.tr[i]>0?0:1;
         z.tr[j]=0;
         z.lastv[i]=y;if(z.first[i]<0)z.first[i]=y,z.run[i]=0;z.run[i]++;z.first[j]=-1;z.run[j]=0;z.seen[i]=k;}}
     if(str==1){a+=c[0].w;b+=c[0].w*c[0].w;n++;}else for(int e=0;e<3;e++){a2+=c[e].w/3;b2+=c[e].w*c[e].w/3;}}
   a/=n;a2/=n;double sd=sqrt(b2/n-a2*a2),sd1=sqrt(b/n-a*a);printf("  %-18s direct %.1f(%.1f) none %.1f(%.1f) d' %.2f\n",wt.n,a,sd1,a2,sd,(a-a2)/((sd+sd1)/2));}
 }}
