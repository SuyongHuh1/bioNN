#include "../bioE0/learner.h"
// Pipe decompressed C2 logs through tr ',' ' '.
int main(){
 method=0;rate=.0625;
 char tag,a; int seed,type,r,m;
 while(cin>>tag>>seed>>type>>r>>a>>m){
  assert(tag=='S');
  Net n(seed,N,16);wire(n,seed,type);assert(ports(n,seed,4));setup(n);
  Sim base(n);base.tune(n,seed); Learner z(n,base,22,F,seed);
  bool test=a=='L'||a=='H';
  if(test)assert(z.check(r)==m);
  for(int h=0;h<128;h++){
   int j;cin>>tag>>j; assert(cin && (tag=='C'||tag=='E'));
   if(test)assert(bool(m&(1<<j))==(tag=='C'));
   int full=m,end=m,k=0,u=0;
   if(tag=='E'){
    int tries,alt;cin>>end>>u>>tries>>alt>>k;
    vector<int> v(k);bitset<N> stop;int marked=0;
    for(int &x:v){cin>>x;if(x%4){stop.set(x/32);marked++;}}
    if(alt>=0)for(int i=0,x;i<k;i++)cin>>x;
    if(!test)continue;
    for(int x:v)z.flip(x/4);
    if(k)full=z.check(r);
    int applied=k;
    for(int x:v)if(a=='L'?stop[x/32]:2*marked>=k){
     z.flip(x/4);applied--;
    }
    assert(applied==u);
   }
   if(test){
    assert(z.check(r)==end);
    cout<<seed<<' '<<type<<' '<<r<<' '<<a<<' '<<h<<' '<<m<<' '<<full<<' '<<end<<' '<<k<<' '<<u<<'\n';
    m=end;
   }
  }
 }
}
