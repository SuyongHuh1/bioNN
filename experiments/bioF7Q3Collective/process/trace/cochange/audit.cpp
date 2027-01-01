#include "learning.hpp"
// Independent, reduced readout. No branch association or F label is learned
// from a forecast. Only the active branch lines and the same observation enter.
struct Reduced{
    double D[4][4]{},bias[4]{};
    double error=0,nearGap=0;
    int calls=0,mismatch=0,testMiss=0;
    int ask(Model&m,int g,const Visit&v,const Local&l,int y=-1){
        int base=m.base.ask(v.a.x,g);
        auto f=l.input(v.p,v.f);
        auto full=m.h[g].b;full[base]+=1.f;
        double small[4]{};
        for(int k=0;k<4;k++){
            full[k]+=inner_product(f.begin(),f.end(),m.h[g].R[k].begin(),0.f);
            small[k]=bias[k]+int(base==k);
            for(int j=0;j<4;j++)if(l.open(v.p,j))small[k]+=D[k][j];
            error=max(error,abs(full[k]-small[k]));
        }
        auto z=v.a.z;
        int a=stepG(m,g,v,l,z,y),b=max_element(small,small+4)-small;
        assert(a==int(max_element(full.begin(),full.end())-full.begin()));
        if(a!=b){
            if(y<0)testMiss++;else mismatch++;
            nearGap=max(nearGap,double(full[a])-full[b]);
        }
        if(y>=0){
            calls++;
            for(int k=0;k<4;k++){
                double residual=(k==y)-small[k];
                bias[k]+=residual/32;
                for(int j=0;j<4;j++)if(l.open(v.p,j))D[k][j]+=residual*(147./512);
            }
        }
        return a;
    }
};
void audit(const Task&t,Run r){
    auto&m=r.m;int g=t.g[CHANGE];
    bool ctrl=control3(r,t);
    Visit v[3];for(int i=0;i<3;i++)v[i]=arrive(m,t,i);
    Head empty=m.h[g];assert(empty.b==Head{}.b&&empty.R==Head{}.R);
    bool base=m.base.ask(t.target,g)==t.out[2];
    for(int high:{0,1}){
        auto frames=timeline(t.seed,high?fastHistory(t.seed):history(t.seed),3);
        Indices ix{0,1,2};
        do{
            Local reference(ADAPT),after(ADAPT);
            for(int inv:{0,1}){
                Local l(ADAPT);Reduced reduced;
                m.h[g]=empty;
                int old=t.out[inv?0:2],fresh=t.out[3];
                auto see=[&](int i,int y){
                    auto&u=v[ix[i]];
                    reduced.ask(m,g,u,l,y);
                    l.event(u.p,y);
                };
                auto test=[&](int i,int y){
                    auto&u=v[ix[i]];
                    reduced.ask(m,g,u,l);
                    return full(m,t,u,l,y);
                };
                for(auto&frame:frames)for(int j:frame.order)
                    see(j,symbol(t,frame.state^(inv?7:0),j));
                if(inv)assert(l.w==reference.w);
                else reference=l;
                bool pre=true,post=true,hold=false,resetPre=true,resetPost=true,resetHold=false;
                for(int i=0;i<3;i++)pre&=test(i,old);
                auto saved=l;
                for(int j=0;j<6;j++)see(0,fresh);
                for(int i=0;i<3;i++)post&=test(i,i<2?fresh:old);
                hold=full(m,t,v[ix[2]],l,old);
                if(inv)assert(l.w==after.w);else after=l;
                m.h[g]=empty;
                for(int i=0;i<3;i++)resetPre&=full(m,t,v[ix[i]],saved,old);
                for(int j=0;j<6;j++)update(m,g,v[ix[0]],saved,fresh);
                for(int i=0;i<3;i++)resetPost&=full(m,t,v[ix[i]],saved,i<2?fresh:old);
                resetHold=full(m,t,v[ix[2]],saved,old);
                cout<<t.seed<<','<<t.L<<','<<high<<','<<ix[0]<<','<<ix[1]<<','<<inv<<','<<base
                    <<','<<ctrl<<','<<pre<<','<<post<<','<<hold<<','<<resetPre<<','<<resetPost
                    <<','<<resetHold<<','<<reduced.calls<<','<<reduced.error<<','<<reduced.mismatch
                    <<','<<reduced.nearGap<<','<<reduced.testMiss<<'\n';
            }
        }while(next_permutation(ix.begin(),ix.end()));
    }
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1}){
        Task t(s,d);audit(t,initial(t));
    }
}
