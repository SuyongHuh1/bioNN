#include "../net.hpp"
#include "common.hpp"
// One leaky state per (context, old line, new line, shared cell).
struct Cell : Net {
    struct Pair { double last=0; array<double,48> h{}; };
    Pair pairs[7][4][4];
    double depleted[12][7]{},now=0,threshold,pulse;
    int fires=0;
    Cell(int seed,Knob k,double th,double p):Net(12,7,seed,k),threshold(th),pulse(p){guard=true;}
    void rest(){++now;night();}
    void see(int a,int g,int y,double dt=1){
        now+=dt;
        float x[V];int old=said(a,g,x);
        if(old==y || gap(x,old)<1.2f){event(a,g,y);return;}
        float lr=k.lr;k.lr=0;event(a,g,y);k.lr=lr;
        auto &last=depleted[a][g];
        double r=last?-expm1(-(now-last)/100):1;last=now;
        auto &p=pairs[g][old][y];
        double leak=exp(-(now-p.last)/40);p.last=now;
        for(int d=0;d<D;d++){
            double &h=p.h[d];
            h=leak*h+r*(u[a*D+d]>=threshold);
            if(h<2.6)continue;
            W[(g*V+old)*D+d]-=pulse;
            W[(g*V+y)*D+d]+=pulse;
            h=0;fires++;
        }
    }
};
template<class M>void test(M base,int seed,int groups,int orders,double th,double pulse){
    for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<12;a++)base.see(a,g,(g+a/6*groups)%4);
    for(int a:{0,1,2,3,6,7,8,9})base.see(a,6,1);
    for(int j=0;j<20;j++)base.rest();
    bool init=true;for(int a:{0,1,2,3,4,10})init&=base.ask(a,6)==1;
    for(int setting:{10,20,30,40,22,31,13,33}){
        int n=setting/10,b=setting%10;
        vector<int> ids;
        for(int i=0;i<n;i++)ids.push_back(i);
        for(int i=0;i<b;i++)ids.push_back(i+6);
        for(int order=0;order<orders;order++){
            auto m=base;vector<int> seq;
            for(int j=0;j<12;j++)seq.push_back(ids[j%ids.size()]);
            if(order==1)reverse(seq.begin(),seq.end());
            if(order==2)sort(seq.begin(),seq.end());
            if(order==3){mt19937 rng(seed);shuffle(seq.begin(),seq.end(),rng);}
            for(int a:seq)m.see(a,6,2,order==4?20:1);
            bool left,right,own;
            auto check=[&](){
                left=m.ask(4,6)==1+(n>=3);
                right=m.ask(10,6)==1+(b>=3);
                own=true;for(int a:ids)own&=m.ask(a,6)==2;
                return left&&right&&own;
            };
            bool imm=check();
            for(int j=0;j<5;j++)m.rest();
            bool end=check(),all=end&&m.ask(5,6)==1+(n>=3)&&m.ask(11,6)==1+(b>=3);
            int old=0;for(int g=0;g<6;g++)for(int a=0;a<12;a++)old+=m.ask(a,g)==(g+a/6*groups)%4;
            cout<<th<<' '<<pulse<<' '<<groups<<' '<<order<<' '<<setting<<' '<<seed<<' '<<init<<' '<<m.fires-base.fires<<' '<<imm<<' '<<end<<' '<<left<<' '<<right<<' '<<own<<' '<<all<<' '<<old<<'\n';
        }
    }
}
int main(int argc,char**argv){
    if(argc!=7)return 1;
    int first=atoi(argv[1]),N=atoi(argv[2]),groups=atoi(argv[3]),orders=atoi(argv[4]);
    double th=atof(argv[5]),pulse=atof(argv[6]);
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

    for(int s=first;s<first+N;s++){
        if(th<0)test(Local(s,k,1,.18),s,groups,orders,-1,.18);
        else test(Cell(s,k,th,pulse),s,groups,orders,th,pulse);
    }
}
