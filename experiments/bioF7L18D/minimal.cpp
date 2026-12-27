// Reproduce the two observed rounding differences without a network.
#include <cassert>
#include <cmath>
#include <cstdio>
#include <cstring>
unsigned bits(float x){unsigned u; std::memcpy(&u,&x,4);return u;}
void test(float b,float r,unsigned s,unsigned n){
    volatile float product=(1.f-b)*r;
    float separate=b+product, fused=std::fma(1.f-b,r,b);
    std::printf("%08x %08x\n",bits(separate),bits(fused));
    assert(bits(separate)==s && bits(fused)==n);
}
int main(){
    test(0x1.555556p-9f,0x1.2f684cp-10f,0x3b76522c,0x3b76522d);
    test(0x1.2f684cp-11f,0x1.2f684cp-11f,0x3a97a8ea,0x3a97a8e9);
}
