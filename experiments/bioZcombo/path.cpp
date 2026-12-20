#define main trainingMain
#include "z.cpp"
#undef main
int main(){
 network(16231);cout<<"readout "<<readout-12<<"\n";
 for(int i=0;i<48;i++)if(rankC[i]<3)cout<<i<<" ";
 cout<<"\n";
 for(int mask:{15,14,13,11,7,0}){
 config(1,mask);int a[60]={},b[60]={};
 for(int k=1;k<=169;k++){
 for(int j=0;j<8;j++)a[j]=k<=24?((9>>j&1)|((2>>j&1)<<1)):0;
 for(int i=0;i<48;i++){
 b[12+i]=0;for(int r=0;r<2;r++){
 int n=gain[i]*(a[i+12]>>r&1);for(int j=0;j<4;j++)n+=(a[id[1][i][j]]>>r&1)^(sgn[i]>>j&1);
 b[i+12]|=(n>=2)<<r;}}
 copy_n(b,60,a);
 if(k==24||k==48||k==145){
 cout<<mask<<" "<<k<<" ";for(int l=0;l<4;l++){
 int d=0;for(int j=0;j<12;j++){int u=a[12+12*l+j];d+=u==1||u==2;}cout<<d<<" ";}
 cout<<(a[readout]&1)<<" "<<(a[readout]>>1)<<"\n";}
 }}
}
