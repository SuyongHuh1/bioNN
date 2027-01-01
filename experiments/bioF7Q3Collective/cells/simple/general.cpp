#include "net_simple.hpp"
#include "fixed.hpp"
int main(int argc,char**argv){
 if(argc!=2)return 1;
 stage=atoi(argv[1]);bits=6;
         Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

 if(stage==1){k.race=2;k.half=.25;k.jit=0;}
 for(int s=11001;s<=11500;s++){
    mt19937 rng(s);
    vector<int> perm(12);iota(perm.begin(),perm.end(),0);shuffle(perm.begin(),perm.end(),rng);
    bool held[12][7]={};int ans[12][7];
    vector<array<int,3>> events;
    for(int g=0;g<7;g++){
        array<int,4> label{0,1,2,3};shuffle(label.begin(),label.end(),rng);
        for(int k=0;k<4;k++){
            int h=rng()%3;
            for(int i=0;i<3;i++){
                int a=perm[k*3+i];ans[a][g]=label[k];
                if(i==h)held[a][g]=true;
                else for(int j=0;j<4;j++)events.push_back({a,g,label[k]});
            }
        }
    }
    shuffle(events.begin(),events.end(),rng);
    Fixed m(s,k,.25,.30);
    for(int i=0;i<int(events.size());i++){
        auto [a,g,y]=events[i];m.see(a,g,y);if((i+1)%28==0)m.rest();
    }
    for(int j=0;j<20;j++)m.rest();
    int score[2]={};
    for(int a=0;a<12;a++)for(int g=0;g<7;g++)score[held[a][g]]+=m.ask(a,g)==ans[a][g];
    cout<<s<<' '<<score[0]<<' '<<score[1]<<'\n';
 }
}
