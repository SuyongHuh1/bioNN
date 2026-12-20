#define main enumerMain
#include "enumer.cpp"
#undef main
using namespace std;
int prior[256],g[4][4];ofstream report("minimal.csv");int remain=256;
void search(vector<int>&v,int depth,int end){
 int n=v.size(),z[16];bool seen[256]={};
 for(int i=0;i<n;i++){z[i]=v[i];z[i+n]=v[i]^255;}
 for(int i=0;i<2*n;i++)for(int j=i;j<2*n;j++)for(int k=j;k<2*n;k++)for(int l=k;l<2*n;l++){
 int f=gate(z[i],z[j],z[k],z[l]);if(seen[f])continue;seen[f]=true;
 g[depth-1][0]=i;g[depth-1][1]=j;g[depth-1][2]=k;g[depth-1][3]=l;
 if(depth==end){
 if(!prior[f]){prior[f]=depth;report<<f<<','<<depth;for(int x=0;x<depth;x++)for(int a:g[x])report<<','<<(a<x+4? a+1:-(a-(x+4)+1));for(int x=depth;x<4;x++)report<<",0,0,0,0";report<<'\n';remain--;}}
 else if(find(v.begin(),v.end(),f)==v.end()&&find(v.begin(),v.end(),255^f)==v.end()){
 v.push_back(f);search(v,depth+1,end);v.pop_back();}
 if(!remain)return;
 }}
int main(){report<<"word,n";for(int j=0;j<16;j++)report<<",x"<<j;report<<'\n';vector<int>v={0,170,204,240};
 for(int i=1;i<=4;i++){search(v,1,i);cout<<i<<" "<<256-remain<<" "<<prior[150]<<endl;}}
