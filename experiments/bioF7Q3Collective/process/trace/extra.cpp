#define LIB
#include "trace.cpp"
int main(){
    cout<<"seed,kind,mode,test,loss,normal,first,late,returned\n";
    for(int seed=16001;seed<=16500;seed++)for(int kind:{0,1}){
        Analog base(seed,settings(),3);Path4 p{0,1,2,3};mt19937 rng(seed);shuffle(p.begin(),p.end(),rng);
        if(kind)p={p[0],p[1],p[0],p[2]};
        for(int rep=0;rep<16;rep++)for(int j=0;j<4;j++)base.see(p[j],6,p[(j+1)%4]);
        for(int j=0;j<5;j++)base.rest();
        for(int mode:{0,2,4}){
            Model m(base,mode,.5f,1);if(mode)teach(m,p);
            Vec z{};int a=p[0];bool clean=true;
            for(int j=0;j<12;j++){a=m.step(a,6,z);clean&=a==p[(j+1)%4];}
            // 0: remove address row + direct trace at fault, 1: charge only
            // 2: genuine command to switch phase on the ring
            for(int test:{0,1,2})for(int loss:{0,10,25,50,75,90,100}){
                if((test!=1&&loss)||(test==2&&kind))continue;
                array<int,48> ids{};iota(ids.begin(),ids.end(),0);
                mt19937 r(seed+200000);shuffle(ids.begin(),ids.end(),r);
                int first=0,late=0,tail=0;
                for(int phase=0;phase<4;phase++)for(int off=1;off<=(test==2?3:1);off++){
                    Model d=m;Vec x{};int b=p[0],shift=0;bool ok=true,im=false;
                    for(int j=0;j<12;j++){
                        bool at=j==4+phase;
                        if(at&&test==0){
                            int addr=p[phase];
                            fill_n(d.base.u.begin()+48*addr,48,0.f);
                            fill_n(d.base.m[addr*7+6].c,4,0.f);
                        }
                        if(at&&test==2){b=(b+off)%4;shift=(find(p.begin(),p.end(),b)-p.begin()+4-phase)%4;}
                        if(test==1)for(int i=0;i<lround(48*loss/100.);i++)x[ids[i]]=0;
                        b=d.step(b,6,x);
                        bool hit=b==p[(j+1+shift)%4];
                        if(at)im=hit;
                        if(j>=9)ok&=hit;
                    }
                    first+=clean&&im;late+=clean&&!im&&ok;tail+=clean&&ok;
                }
                cout<<seed<<','<<kind<<','<<mode<<','<<test<<','<<loss<<','<<clean<<','<<first<<','<<late<<','<<tail<<'\n';
            }
        }
    }
}
