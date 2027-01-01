#define FOLLOW
#include "forget.cpp"
int main(){
 int q;Limits v;while(cin>>q>>v[0]>>v[1]>>v[2]>>v[3])if(q==50)break;
 assert(q==50);
 cout<<"seed,kind,rule,q,U,W,C,R,usedU,usedW,usedC,usedR,pair,run12,run120,event,relation,final,exact,rareHit,rare\n";
 for(int seed=19001;seed<=19500;seed++)for(int k=0;k<4;k++){
    Task t(seed,k);int epochs=k==3?4:40;
    Circuit h(t);h.learn(t,epochs);h.eval(t,"H",0);
    for(string r:{"I","baseOnly","readOnly","once"}){
        Circuit b(t);int times=r=="once"?1:4;
        for(int j=0;j<times;j++){
            b.learn(t,epochs/times);
            for(int a=0;a<4;a++)for(int i=0;i<N[a];i++){
                float x=b.size(a,i);
                if((r=="readOnly"&&a!=3)||(r=="baseOnly"&&a==3))continue;
                if(x>0&&x<=v[a]*(b.count[a][i]>.0f?.5f:1.f))b.erase(a,i);
            }
            memset(b.count,0,sizeof(b.count));
        }
        b.eval(t,r,50);
        if(r=="I"){
            Counts n=b.live(t),orig=h.live(t);
            for(int a=0;a<4;a++)assert(n[a]<=orig[a]);
            for(bool weak:{false,true}){
                auto ctrl=h;ctrl.match(t,n,weak);ctrl.eval(t,weak?"G":"N",50);
            }
        }
    }
 }
}
