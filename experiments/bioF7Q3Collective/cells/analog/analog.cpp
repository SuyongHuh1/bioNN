#include "../../net.hpp"
// The baseline uses ordered pairs. Variants allocate destination only or
// separate source and destination traces. No pair-indexed table in either.
struct Bank {
    double time=0;
    array<double,48> h{};
    void advance(double now, bool digital){
        double dt=now-time;
        time=now;
        if(digital){
            for(auto &v:h){
                unsigned q=lround(v*4096);
                for(int i=0;i<int(dt)&&q;i++)q-=((q<<4)+(q<<3)+q+1023)>>10;
                v=q/4096.;
            }
        }else{
            double decay=exp(-dt/40);
            for(auto &v:h)v*=decay;
        }
    }
};
struct Analog:Net{
    int kind;
    bool recover,digital;
    double now=0,last[12][7]{};
    vector<unsigned char> previous;
    vector<Bank> dest,src;
    vector<bitset<48>> spent;
    int pulses=0;
    Analog(int seed,Knob k,int mode):Net(12,7,seed,k),kind(mode%3),recover(mode>=3),digital(mode>=6),
        previous(recover?84:0,4),dest(kind?28:112),src(kind==2?28:0),spent(dest.size()){guard=true;}
    void rest(){now++;night();}
    void see(int a,int g,int y,int dt=1){
        now+=dt;
        float x[4];int old=said(a,g,x);
        if(old==y||gap(x,old)<1.2f){event(a,g,y);return;}
        float lr=k.lr;k.lr=0;event(a,g,y);k.lr=lr;
        double &t=last[a][g];
        bool full=!t || (recover && previous[a*7+g]==old);
        if(recover)previous[a*7+g]=y;
        double r=1;
        if(!full){
            if(digital){
                unsigned b=4096;
                for(int i=0;i<int(now-t)&&b;i++)b-=((b<<2)+b+511)>>9;
                r=1-b/4096.;
            }else r=-expm1(-(now-t)/100);
        }
        t=now;
        int i=kind?g*4+y:(g*4+old)*4+y;
        Bank &p=dest[i];p.advance(now,digital);
        Bank *s=kind==2?&src[g*4+old]:nullptr;
        if(s)s->advance(now,digital);
        for(int d=0;d<48;d++){
            if(u[a*48+d]<.25f)continue;
            auto charge=[&](double &h){h+=r;if(digital)h=min(h,16383./4096);};
            charge(p.h[d]); if(s)charge(s->h[d]);
            if(p.h[d]<2.6||(s&&s->h[d]<2.6)||spent[i][d])continue;
            W[(g*4+old)*48+d]-=.30f; W[(g*4+y)*48+d]+=.30f;
            p.h[d]=0;if(s)s->h[d]=0;
            spent[i][d]=true;
            if(kind)spent[g*4+old][d]=false;
            else for(int v=0;v<4;v++)spent[(g*4+v)*4+old][d]=false;
            ++pulses;
        }
    }
};
int main(int argc,char**argv){
 if(argc!=4)return 1;
 int mode=atoi(argv[1]),first=atoi(argv[2]),N=atoi(argv[3]);
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

 for(int seed=first;seed<first+N;seed++){
    Analog base(seed,k,mode);
    for(int t=0;t<8;t++)for(int g=0;g<6;g++)for(int a=0;a<12;a++)base.see(a,g,(g+a/6)%4);
    for(int a:{0,1,2,3,6,7,8,9})base.see(a,6,1);
    for(int t=0;t<20;t++)base.rest();
    cout<<seed;
    for(int type:{2,3,22,31,13,40,102,103}){
        auto m=base;bool all=true;
        vector<int> ids;
        if(type<10||type>100)ids={0,1,2,3};
        else{for(int a=0;a<type/10;a++)ids.push_back(a);for(int a=0;a<type%10;a++)ids.push_back(6+a);}
        int count=type==22?10:type>=10&&type<100?1:(type%100)*3;
        for(int t=0;t<count;t++){
            int y=type>=10&&type<100?2:1+(t+1)%(type%100);
            for(int j=0;j<12;j++)m.see(ids[j%4],6,y,t&&j==0&&type<100?400:1);
            for(int j=0;j<5;j++)m.rest();
            for(int a:ids)all&=m.ask(a,6)==y;
            all&=m.ask(4,6)==(type==22||type==13?1:y);
            all&=m.ask(10,6)==(type==13?2:1);
        }
        cout<<' '<<all;
    }
    cout<<'\n';
 }
 return 0;
}
