#define LIB
#include "trace.cpp"
int main(){
    cout<<"seed,kind,mode,intervention,normal,first,late,returned\n";
    for(int seed=16001;seed<=16500;seed++)for(int kind:{0,1}){
        Analog base(seed,settings(),3);Path4 p{0,1,2,3};mt19937 rng(seed);shuffle(p.begin(),p.end(),rng);
        if(kind)p={p[0],p[1],p[0],p[2]};
        for(int rep=0;rep<16;rep++)for(int j=0;j<4;j++)base.see(p[j],6,p[(j+1)%4]);
        for(int j=0;j<5;j++)base.rest();
        for(int mode:{0,2,4}){
            Model m(base,mode,.5f,1);if(mode)teach(m,p);
            if(seed==16001&&kind==1&&mode==2){
                ofstream f("weights.txt");f<<setprecision(10);
                for(int i:p)f<<i<<' ';f<<'\n';
                for(int i=0;i<4;i++){
                    f<<base.ask(i,6);
                    for(int j=0;j<48;j++)f<<' '<<base.u[48*i+j];
                    f<<'\n';
                }
                for(int v=0;v<4;v++){
                    f<<m.h[6].b[v];for(auto x:m.h[6].R[v])f<<' '<<x;f<<'\n';
                }
            }
            Vec z{};int a=p[0];bool clean=true;
            for(int j=0;j<12;j++){a=m.step(a,6,z);clean&=a==p[(j+1)%4];}
            for(int action=0;action<5;action++){
                int first=0,late=0,tail=0;
                for(int phase=0;phase<4;phase++)for(int off=1;off<=3;off++){
                    Vec x{};int b=p[0];bool ok=true,im=false;
                    for(int j=0;j<12;j++){
                        bool at=j==4+phase;
                        if(at){
                            b=(b+off)%4;
                            if(action==1&&mode==4)m.mode=2;
                            if(action==2)x.fill(0);
                            if(action==3)rotate(x.begin(),x.begin()+17,x.end());
                        }
                        int observed=b;
                        b=m.step(b,6,x);m.mode=mode;
                        if(at){
                            if(action==4)b=observed; // clamp another output even if the input was corrected
                            im=b==p[(j+1)%4];
                        }
                        if(j>=9)ok&=b==p[(j+1)%4];
                    }
                    first+=clean&&im;late+=clean&&!im&&ok;tail+=clean&&ok;
                }
                cout<<seed<<','<<kind<<','<<mode<<','<<action<<','<<clean<<','<<first<<','<<late<<','<<tail<<'\n';
            }
        }
    }
}
