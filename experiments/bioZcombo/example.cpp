#define main trainingMain
#include "z.cpp"
#undef main
string trace(int seed,int v,int mask,int x){
 network(seed);config(v,mask);int a[60]={},b[60]={};string t="";
 for(int k=1;k<=169;k++){
 for(int j=0;j<8;j++)a[j]=k<=24?(x>>j&1):0;
 for(int i=0;i<48;i++){int n=gain[i]*a[i+12];for(int j=0;j<4;j++)n+=a[id[1][i][j]]^(sgn[i]>>j&1);b[i+12]=n>=2;}
 copy_n(b,60,a);if(k>=145)t+=char(48+a[readout]);}
 return t;
}
int voteStable(string t){
 int v=0;for(int j=0;j<20;j++)v+=count(t.begin()+j,t.begin()+j+6,'1')>=4;
 return v==20?1:v==0?0:-1;
}
int main(){
 for(int v:{1,2,3,4}){
 bool found=false;
 for(int seed=16200;seed<16440&&!found;seed++){
 vector<string> T[16];
 for(int x=0;x<256;x++)T[15].push_back(trace(seed,v,15,x));
 bool zero=false,one=false;
 for(auto x:T[15]){zero|=voteStable(x)==0;one|=voteStable(x)==1;}
 if(!zero||!one)continue;
 for(int m=0;m<15;m++)for(int x=0;x<256;x++)T[m].push_back(trace(seed,v,m,x));
 for(int x=0;x<256&&!found;x++)for(int y=0;y<x&&!found;y++){
 if(voteStable(T[15][x])+voteStable(T[15][y])!=1)continue;
 bool same=true;for(int m=0;m<15;m++)same&=T[m][x]==T[m][y];
 if(!same)continue;
 cout<<v<<" "<<seed<<" "<<x<<" "<<y<<'\n';
 for(int m=0;m<16;m++)cout<<m<<" "<<T[m][x]<<" "<<T[m][y]<<"\n";
 for(int m=5;m<=12;m++){auto a=trace(seed,m,15,x),b=trace(seed,m,15,y);cout<<"L"<<m<<" "<<a<<" "<<b<<"\n";}
 found=true;
 }}}
}
