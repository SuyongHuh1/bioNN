#include "core.hpp"
struct Guess{int a=-1,d=-1;State z{};};
Guess load(Model&m,int c,int g,int a,int d){
 Guess q{a,d,{}};m.step(c+a,g,q.z);m.step(c+d,g,q.z);return q;
}
float margin(Scores x,int y){
 float s=x[y];x[y]=-1e30;return s-*max_element(x.begin(),x.end());
}
using Options=array<Guess,7>;
Options infer(Model&m,int c,int g,int x){
 Options q{};int p[7]={x};State z{};
 for(int j=0;j<6;j++)p[j+1]=m.step(c+p[j],g,z);
 q[1]=load(m,c,g,p[1],p[2]);q[2]=load(m,c,g,p[2],p[1]);
 q[3]={p[4],p[5],z};q[4]=load(m,c,g,p[4],p[5]);
 float best=-1e30;int n=0;
 for(int a=0;a<4;a++){
    State h{};int y=m.step(c+a,g,h);Scores first=m.logitsSeen;
    for(int d=0;d<4;d++){
        State u=h;int v=m.step(c+d,g,u);
        float score=margin(first,d)+margin(m.logitsSeen,x);
        if(score>best){best=score;q[5]={a,d,u};}
        if(y==d&&v==x){n++;q[6]={a,d,u};}
    }
 }
 if(n!=1)q[6]=Guess{};
 return q;
}
struct Stats{int exact=0,used=0,prefix=0,one=0,run=0,mask=0;double err=0,den=0;};
void experiment(int seed,NetRun b,int shape,int role){
 #include "../split/paths.inc"
 if(shape)for(auto&p:tasks)swap(p.p[3],p.p[4]);
 for(int lap=0;lap<2;lap++)for(auto&p:tasks){b.trainPath(p);b.finish();}
 Stats data[8]{};
 for(int i=0;i<21;i++){
    auto&p=tasks[i];int both[8]{};
    for(int j:{2,5}){
        int x=p.at(j),c=4*p.c,g=p.g;
        auto guesses=infer(b.m,c,g,x);
        auto correct=load(b.m,c,g,p.at(j-2),p.at(j-1));
        for(int k=0;k<8;k++){
            auto h=k==7?correct:guesses[k];auto&r=data[k];
            r.used+=h.a>=0;r.exact+=h.a==correct.a&&h.d==correct.d;
            for(int t=0;t<48;t++){
                r.err+=pow(double(h.z[t])-correct.z[t],2);
                r.den+=pow(double(correct.z[t]),2);
            }
            int y=x;
            for(int l=1;l<=120;l++){
                y=b.m.step(c+y,g,h.z);if(y!=p.at(j+l))break;
                if(l==2)r.prefix++;
                if(l==3){r.one++;both[k]++;}
                if(l==120)r.run++;
            }
        }
    }
    for(int k=0;k<8;k++)if(both[k]==2)data[k].mask|=1<<i;
 }
 for(int k=0;k<8;k++){
    auto&r=data[k];
    cout<<seed<<','<<role<<','<<shape<<','<<k<<','<<r.used<<','<<r.exact<<','<<sqrt(r.err/r.den)<<','<<r.prefix<<','<<r.one<<','<<r.run<<','<<r.mask<<'\n';
 }
}
int main(int argc,char**argv){
 gate='K';Limits cut{};int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==4);
 int role=atoi(argv[1]);
 for(int i=atoi(argv[2]);i<=atoi(argv[3]);i++){
    setMode(-2);
    if(role==36){for(int d=0;d<48;d++)route[d]=d<36;mt19937 r(i+827);shuffle(route,route+48,r);}
    Task t(i,0);t.base=Analog(i,settings(),3);NetRun b(t,'K',cut);
    for(int shape=0;shape<2;shape++)experiment(i,b,shape,role);
 }
}
