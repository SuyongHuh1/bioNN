#include "../bioE0/learner.h"
using MaskByte=unsigned char;
MaskByte lag[256][256];
struct Stats{
 long both=0,either=0,over=0,any=0,num=0;
 double sum=0;
 void add(int a,int b,int full){
  both+=(a&&b);either+=(a||b);
  int u=__builtin_popcount(a|b),i=__builtin_popcount(a&b);
  over+=i;any+=u;
  if(a&&a!=full&&__builtin_popcount(a)==__builtin_popcount(b)){
   sum+=double(i)/u;num++;
  }
 }
 void print(){cout<<','<<both<<','<<either<<','<<over<<','<<any<<','<<sum<<','<<num;}
};
int main(){
 cout<<setprecision(16);
 for(int x=0;x<256;x++)for(int y=0;y<256;y++)
 for(int i=0;i<8;i++)for(int j=0;j<8;j++)if(abs(j-i)<=3&&(x>>i&1)&&(y>>j&1))lag[x][y]|=1<<(3+j-i);
 for(int seed=101000;seed<=101031;seed++){
  ifstream f("raw/"+to_string(seed)+".bin",ios::binary);
  for(int type:{0,5}){
   Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
   int m=valid.size()/8;
   for(int rev:{0,1})for(int limit:{0,4096}){
    vector<vector<MaskByte>> v(8,vector<MaskByte>(9*m));
    for(auto &row:v)assert(f.read((char*)row.data(),9*m));
    for(int i=0;i<4;i++)for(int j=i+1;j<4;j++)for(int p:{0,1})for(int q:{0,1}){
     Stats cell,line,pairtime;
     for(int k=0;k<m;k++){
      auto a=v[i+4*p].data()+9*k,b=v[j+4*q].data()+9*k;
      cell.add(*a,*b,255);
      for(int u=1;u<=8;u++){
       line.add(a[u],b[u],255);
       for(int w=u+1;w<=8;w++)pairtime.add(lag[a[u]][a[w]],lag[b[u]][b[w]],127);
      }
     }
     cout<<seed<<','<<type<<','<<rev<<','<<limit<<','<<i<<','<<j<<','<<p<<','<<q;
     cell.print();line.print();pairtime.print();cout<<'\n';
    }
   }
  }
  assert(f.peek()==EOF);
 }
}
