#define FOLLOW
#include "forget.cpp"
#undef main
int main(int argc,char**argv){
 int q;Limits v;while(cin>>q>>v[0]>>v[1]>>v[2]>>v[3])if(q==50)break;
 assert(q==50);
 cout<<"seed,kind,rule,q,U,W,C,R,usedU,usedW,usedC,usedR,pair,run12,run120,event,relation,final,exact,rareHit,rare\n";
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++)for(int k=0;k<4;k++){
    Task t(seed,k);int epochs=k==3?4:40;
    Circuit h(t);h.learn(t,epochs);h.eval(t,"H",0);
    for(string r:{"L","T"}){auto d=h;d.rest(v,r=="T");d.eval(t,r,50);}
    for(string r:{"P","J","I","F"}){
        Circuit b(t);
        for(int j=0;j<4;j++){
            b.learn(t,epochs/4);
            for(int a=0;a<4;a++)if(r=="I"||(r=="J"&&a==2))
                for(int i=0;i<N[a];i++)if(b.count[a][i])b.count[a][i]=4;
            b.rest(v,r!="F");
        }
        b.eval(t,r,50);
        if(r=="P"){
            auto d=b;d.m.base.m=h.m.base.m;d.eval(t,"C",50);
            Counts n=b.live(t),orig=h.live(t);
            for(int a=0;a<4;a++)n[a]=min(n[a],orig[a]);
            for(bool weak:{false,true}){
                auto ctrl=h;ctrl.match(t,n,weak);ctrl.eval(t,weak?"G":"N",50);
            }
        }
    }
 }
 return 0;
}
