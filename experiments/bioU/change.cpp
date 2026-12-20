#define NO_MAIN
#include "follow.cpp"
int main(){
 cout<<"seed,mode,repetitions,new_only,old_only,both,neither,uniform_new,other,edges\n";
 for(int seed=260;seed<270;seed++){
 Data d(seed,12);
 for(int m:{0,3,6,8}){
 Net n(d,m,1,7);
 for(int i=0;i<800;i++)n.present(d.t[i],d.t[i].y,seed*100000+i);
 for(int reps:{1,8}){
 Net a=n;
 for(int r=0;r<reps;r++)for(int j=0;j<80;j++){
 auto t=d.t[d.order[j]];t.y=(t.y+1)%16;a.present(t,t.y,seed*100000+3000+r*80+j);
 }
 double cnt[4]={},changed=0,old=0;
 for(int j=0;j<800;j++){
 auto t=d.t[d.order[j]];
 auto res=a.present(t,-1,seed*100000+5000+j);
 if(j>=80){old+=res.correct/720;continue;}
 array<bool,P*C> on{};for(int id:res.code)on[id]=true;
 array<bool,16> hit{};
 for(auto &e:a.edges){int k=0;for(int id:e.second)k+=on[id];if(k>=16)hit[e.first]=1;}
 bool past=hit[t.y],now=hit[(t.y+1)%16];cnt[now+2*past]+=1./80;
 if(now)changed+=1./80/accumulate(hit.begin(),hit.end(),0);
 }
 cout<<seed<<','<<m<<','<<reps<<','<<cnt[1]<<','<<cnt[2]<<','<<cnt[3]<<','<<cnt[0]<<','<<changed<<','<<old<<','<<a.edges.size()<<'\n';
 }
 }
 }
}
