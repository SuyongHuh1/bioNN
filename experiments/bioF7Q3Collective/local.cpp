#include "net.hpp"
// Continuous valued reference. Each trace sees one pre-synaptic activity
// and the mismatch pulse from its ordered pair of competing output lines.
struct Trace {
    double last=0, h=0;
    array<double,48> e{};
};
struct Local : Net {
    int mode, fires=0;
    double now=0, gain;
    double depleted[12][7]{};
    Trace pairs[7][4][4];
    Local(int seed, Knob k,int mode,double gain):Net(12,7,seed,k),mode(mode),gain(gain){
        guard=mode!=0 && mode!=3;
    }
    void see(int a,int g,int y,double dt=1){
        now+=dt;
        if(!mode){event(a,g,y);return;}
        float x[V];
        int old=said(a,g,x);
        if(old==y || gap(x,old)<1.2f){event(a,g,y);return;}
        // Store direct evidence immediately; inhibit the ordinary shared write.
        float lr=k.lr;k.lr=0;event(a,g,y);k.lr=lr;
        double &last=depleted[a][g];
        double r=(mode==2 || !last)?1:-expm1(-(now-last)/100);
        last=now;
        Trace &t=pairs[g][old][y];
        double leak=exp(-(now-t.last)/40);
        t.last=now;t.h=leak*t.h+r;
        for(int d=0;d<D;d++)t.e[d]=leak*t.e[d]+r*u[a*D+d];
        if(t.h<2.6)return;
        fires++;
        for(int d=0;d<D;d++){
            float delta=gain*t.e[d];
            W[(g*V+old)*D+d]-=delta;
            W[(g*V+y)*D+d]+=delta;
        }
        t=Trace{};
    }
    void rest(){now++;night();}
};
int main(int argc,char**argv){
    if(argc!=6)return 1;
    int first=atoi(argv[1]),N=atoi(argv[2]),mode=atoi(argv[3]),groups=atoi(argv[4]);
    double gain=atof(argv[5]);
    Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

    cout<<"seed,mode,groups,gain,n,order,dt,initial,fires,immediate,rest5,target,other,direct,oldCorrect\n";
    for(int seed=first;seed<first+N;seed++){
        Local base(seed,k,mode,gain);
        for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<12;a++)
            base.see(a,g,(g+(a/6)*groups)%4);
        for(int a:{0,1,2,3,6,7,8,9})base.see(a,6,1);
        for(int t=0;t<20;t++)base.rest();
        bool ok=true;for(int a:{0,1,2,3,4,10})ok&=base.ask(a,6)==1;
        for(int n:{1,2,3,4})for(int order:{0,1,2}){
            if(order && mode!=1)continue;
            Local m=base; int dt=order==2?20:1;
            for(int j=0;j<12;j++)m.see(order==1?j*n/12:j%n,6,2,dt);
            bool b,c,direct;
            auto check=[&](){
                b=m.ask(4,6)==(n>=3?2:1);c=m.ask(10,6)==1;
                direct=true;for(int i=0;i<n;i++)direct&=m.ask(i,6)==2;
                return b&&c&&direct;
            };
            bool immediate=check();
            for(int t=0;t<5;t++)m.rest();
            bool end=check();int retained=0;
            for(int g=0;g<6;g++)for(int a=0;a<12;a++)retained+=m.ask(a,g)==(g+(a/6)*groups)%4;
            cout<<seed<<','<<mode<<','<<groups<<','<<gain<<','<<n<<','<<order<<','<<dt<<','<<ok<<','<<m.fires-base.fires<<','<<immediate<<','<<end<<','<<b<<','<<c<<','<<direct<<','<<retained<<'\n';
        }
    }
}
