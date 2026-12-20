#define main experiment
#include "main.cpp"
#undef main
namespace original{
#include "original.h"
}
int main(){
 int count=0;
 for(int seed=16000;seed<16016;seed++){
 Net n(seed,0);original::Net a(seed,0);original::State blank;
 auto t=original::response(blank,a,0,0,true);
 for(int gap:{0,8})for(int task:{0,1})for(int rev:{0,1})for(int d:{0,2}){
 S z;original::State y;
 for(int k=0;k<64;k++){
 train(z,n,0,gap,rev,task,d,k%4);
 original::train(y,a,gap,k%4,rev,task,d,12+d);
 if(memcmp(z.s,y.s,sizeof z.s)||memcmp(z.x,y.x,sizeof z.x)){cerr<<seed<<" "<<gap<<" "<<task<<" "<<rev<<" "<<d<<" "<<k<<" x "<<memcmp(z.x,y.x,sizeof z.x)<<endl;for(int i=0;i<128;i++)for(int r=0;r<8;r++)if(z.s[i][r]!=y.s[i][r]){cerr<<i<<" "<<r<<" "<<setprecision(12)<<z.s[i][r]<<" "<<y.s[i][r]<<endl;return 1;}return 2;}count++;}
 assert(test(z,n,0,gap,rev,task,0,64).early==original::test(y,a,t,gap,rev,task).acc);
 }}
 cout<<count<<" B0 state matches; final scores identical\n";}
