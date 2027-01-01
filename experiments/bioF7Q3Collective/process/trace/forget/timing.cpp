#define FOLLOW
#include "forget.cpp"
int main(){
 int q;Limits v;while(cin>>q>>v[0]>>v[1]>>v[2]>>v[3])if(q==50)break;
 assert(q==50);
 cout<<"seed,kind,rule,q,U,W,C,R,usedU,usedW,usedC,usedR,pair,run12,run120,event,relation,final,exact,rareHit,rare\n";
 for(int seed=19001;seed<=19500;seed++)for(int k=0;k<4;k++){
    Task t(seed,k);int epochs=k==3?4:40;
    Circuit b(t),g(t),n(t);int misses[2]={};
    for(int j=0;j<4;j++){
        for(Circuit *d:{&b,&g,&n})d->learn(t,epochs/4);
        for(int a=0;a<4;a++)for(int i=0;i<N[a];i++)if(b.count[a][i])b.count[a][i]=4;
        b.rest(v,true);
        for(int z=0;z<2;z++){
            auto &d=z?n:g;auto target=b.live(t),current=d.live(t);
            for(int a=0;a<4;a++)if(current[a]<target[a]){misses[z]++;target[a]=current[a];}
            d.match(t,target,!z);
        }
    }
    g.eval(t,"G4",misses[0]);n.eval(t,"N4",misses[1]);
 }
}
