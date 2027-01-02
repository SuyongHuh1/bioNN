#include "flow.hpp"
using namespace flow;
namespace exposure{
struct Assay{
    // bit i records the answer and all eight continuations in history i.
    int good[3][3][4]{};
    J start[3]{};
    void capture(Model&m,const Task&t,const Inputs&in,const Local&l,
            int src,int center,int ix,bool eligible){
        J u=mu(m.h[t.g[CHANGE]]);
        if(ix)assert(start[src]==u);
        else start[src]=u;
        for(int j=0;j<3;j++)for(int p=0;p<4;p++){
            Visit v=in[j].v;v.p=p;v.f=mask(p,l);
            bool move=j==src||src==center||j==center;
            if(succeeds(m,t,v,t.out[move?3:0])&&eligible)good[src][j][p]|=1<<ix;
        }
    }
    int count(int src,Indices p)const{
        int bits=4095;
        for(int j=0;j<3;j++)bits&=good[src][j][p[j]];
        return __builtin_popcount(bits);
    }
};
void run(const Task&t,Mix mix){
    auto init=t;init.out[1]=t.out[0];auto r=initial(init);
    auto&m=r.m;bool ctrl;
    auto in=study3(r,t,mix,ctrl);
    int g=t.g[CHANGE];
    auto extra=prefix3(m,t,3-int(mix)); // omitted path in kinds[]
    assert(find(kinds[mix].begin(),kinds[mix].end(),3-int(mix))==kinds[mix].end());
    array<J,4> inp{in[0].j,in[1].j,in[2].j,current(feature(m,extra.x,extra.z),true)};
    auto empty=m.h[g],prior=empty;
    auto frames=timeline(t.seed,itinerary(t.seed,true),3);
    D3 old{};
    for(auto&fr:frames)for(int j:fr.order)visit(old,j);
    Assay assay[2]{};
    int n=0;
    Indices ix{0,1,2};
    do{
        for(int inv:{0,1}){
            m.h[g]=empty; Local l(ADAPT);auto role=invert(ix);
            for(int k=0;k<int(frames.size());k++){
                int state=k<513?(frames[k].state^(inv?7:0)):7;
                for(int j:frames[k].order)write(m,g,l,EQUAL,in[j],symbol(t,state,role[j]));
            }
            auto v=probe(in,mu(m.h[g]),EQUAL,l);
            bool ready=ctrl;
            for(auto&vi:v)ready&=succeeds(m,t,vi,t.out[0]);
            prior=m.h[g];
            for(int src=0;src<3;src++){
                m.h[g]=prior;auto learned=l;
                for(int k=1;k<=24;k++){
                    write(m,g,learned,EQUAL,in[src],t.out[3]);
                    if(k==6||k==24){
                        auto&as=assay[k==24];
                        as.capture(m,t,in,learned,src,ix[1],n,ready);
                        auto now=probe(in,mu(m.h[g]),EQUAL,learned);
                        int pass=4095;
                        for(int i=0;i<3;i++)pass&=as.good[src][i][now[i].p];
                        assert(bool(pass&(1<<n))==correct(m,t,now,src,ix[1],ready));
                    }
                }
            }
            n++;
        }
    }while(next_permutation(ix.begin(),ix.end()));
    assert(n==12);
    for(auto law:{IDLE,IID,BURST,SKEW,MIX,FOUR,LESSL,LESSM,LESSH}){
        auto future=sample(t.seed,1024,mix,law);
        for(int reps:{6,24}){
            const auto&as=assay[reps==24];
            J u[3],regular[3];
            D3 w[3]={old,old,old};
            for(int i=0;i<3;i++){
                u[i]=regular[i]=as.start[i];
                for(int j=0;j<reps;j++)visit(w[i],i);
            }
            int sep0=0,op0=0,initOK=0,anySep=0,anyOp=0,first=0,all=1,last=0,
                tail=0,tailSep=0,late=0,lateSep=0,correctN=0,match=0,checks=0,elapsed=0;
            double sq=0;
            mt19937 gaps(t.seed+81973);
            for(int k=0;k<=1024;k++){
                int count=0;bool sep=true;
                if(k)elapsed+=1+8*int(gaps()%2);
                for(int s=0;s<3;s++){
                    if(k&&future[k-1]>=0){
                        int j=future[k-1];adapt(u[s],inp[j]);visit(w[s],j);
                        // No update exists in circuit.hpp between F visits.
                        adapt(regular[s],inp[j]);
                    }
                    assert(u[s]==regular[s]);
                    Indices p{};
                    for(int j=0;j<3;j++)p[j]=bits(inp[j],u[s]);
                    bool tri=unique3(p);sep&=tri;
                    if(k&&law!=FOUR&&law!=IDLE){
                        checks++;match+=tri==flow::predicted(mix,w[s]);
                    }
                    count+=as.count(s,p);
                    if(k>512){
                        auto ord=lowMidHigh[mix];int h=ord[2],mid=ord[1];
                        double mrel[]={.25,.75,.8,.2};
                        double v=w[s][h]+mrel[mix]*w[s][mid]-(1+mrel[mix])/3.;
                        sq+=v*v;
                        lateSep+=tri;
                    }
                }
                bool pass=sep&&count==36;
                if(!k){sep0=sep;op0=count;initOK=pass;continue;}
                if(sep)anySep=1;
                if(count==36)anyOp=1;
                if(pass&&!first)first=k;
                all&=pass;last=pass;
                if(k>896){tail+=pass;tailSep+=sep;}
                if(k>512){late+=pass;correctN+=count;}
            }
            cout<<t.seed<<','<<t.L<<','<<label[mix]<<','<<laws[law]<<','<<reps;
            for(int x:{sep0,op0,initOK,anySep,anyOp,first,all,last,tail,tailSep,late,lateSep,
                       correctN,match,checks,elapsed})cout<<','<<x;
            cout<<','<<sq/1536<<'\n';
        }
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)for(int d:{0,1})
        for(auto mix:{noBB,noAA,noBA,noAB})exposure::run(Task(s,d),mix);
}
