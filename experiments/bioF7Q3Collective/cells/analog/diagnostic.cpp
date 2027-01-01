#define main benchmark
#include "analog.cpp"
#undef main
int main(){
    Knob k{}; k.D=48;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.beta=1;k.free=1.2;
    // One shared active coordinate; two selectors specify the initial winner.
    for(int kind:{0,1,2,3,4,5,8}) for(string seq:{"000","030","00330","03030"}){
        Analog m(1,k,kind);
        fill(m.u.begin(),m.u.end(),0);fill(m.W.begin(),m.W.end(),0);
        m.W[1]=2;m.W[3*48+2]=2;
        for(int a=0;a<int(seq.size());a++){
            m.u[48*a]=1;m.u[48*a+(seq[a]=='0'?1:2)]=1;
            int y=(seq=="00330"&&a<2)?2:1;
            m.see(a,0,y);
        }
        cout<<kind<<' '<<seq<<' '<<m.pulses<<' '<<m.W[48]<<'\n';
    }
}
