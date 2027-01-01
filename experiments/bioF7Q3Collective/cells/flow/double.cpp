#define main bench
#include "flow.cpp"
#undef main
int main(){
 Knob k{};k.D=48;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.beta=1;k.free=1.2;
 for(int mode=0;mode<=7;mode++){
    Analog m(1,k,mode);
    fill(m.u.begin(),m.u.end(),0);fill(m.W.begin(),m.W.end(),0);
    m.W[0]=2;m.u[0]=m.u[48]=1;
    for(int i=0;i<2;i++)for(int j=0;j<3;j++)m.see(i,0,0);
    for(int i:{0,1,0,1})m.see(i,0,1);
    cout<<mode<<' '<<m.pulses<<' '<<m.W[48]<<'\n';
 }
}
