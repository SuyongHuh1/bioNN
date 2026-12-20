#include "common.h"
int main(){
 Net n(18202,N,16);wire(n,18202,0);assert(ports(n,18202,4));Sim s(n);s.tune(n,18202);
 for(int q:{139,185})cout<<n.e[q/8][q%8].j<<" -> "<<q/8<<" sign "<<s.w[q/8][q%8]<<"\n";
 for(int i=0;i<4;i++){s.w[139/8][139%8]=n.sign[n.e[139/8][139%8].j]*(1+(i&1));s.w[185/8][185%8]=n.sign[n.e[185/8][185%8].j]*(1+(i>>1));
 cout<<i<<" ";for(int a=0;a<4;a++)cout<<s.run(n,a,14);cout<<"\n";}
}
