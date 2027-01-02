#include "schedule.cpp"
// Distinct G copy. Neutral cases only. Each clamp appears equally often
// at each delay and history. No event-conditioned training on either G.
void balancedG(Model&m,const Task&t,const Grid&v){
    mt19937 gen(t.seed+7901);
    vector<array<int,3>> order;
    for(int k=0;k<4;k++)for(int h:{0,1})for(int rep=0;rep<160;rep++)
        order.push_back({k,h,rep%2});
    shuffle(order.begin(),order.end(),gen);
    for(auto a:order){
        auto p=through(m,t,v[a[0]][0][a[1]],t.out[a[2]]);
        if(!p.ok)throw NonFinite{};
        m.step(p.x,t.g[CHANGE],p.z,t.out[2+a[1]]);
    }
}
void key(int seed,int kind,int omit,int phase,int d){
    cout<<','<<seed<<','<<(contactLeak?'P':'T')<<','<<kindName[kind]<<','<<omit<<','<<phase<<','<<d;
}
struct Outcome{
    int differ=0,right=0,wrong=0,full=0;
    double gapMean=0;
};
Outcome evaluateG(Model& g,const Task&t,const Arrived &a,const Arrived&b,int y0,int y1){
    auto predict=[&](Arrived p){return g.step(p.x,t.g[CHANGE],p.z);};
    int u=t.out[y0+2],v=t.out[y1+2];
    int first=predict(a),second=predict(b);
    Outcome r{};
    r.differ=first!=second;
    r.right=first==u&&second==v;
    r.wrong=first==v&&second==u;
    r.full=readOne(g,t,a,CHANGE,u)&&readOne(g,t,b,CHANGE,v);
    r.gapMean=.5*(gap(g,t,CHANGE,u,v,a.z)+gap(g,t,CHANGE,v,u,b.z));
    return r;
}
// R seen by the voltage is intervened on, never the coefficients used by
// the four scores. The clamp takes effect after the F update of z.
Arrived changeLeak(Model& receiver,const Model&source,const Task&t,Arrived a,int fixed){
    int f=t.g[FORK];
    assert(!leakDonor);
    auto prior=scores(receiver,a.x,f,a.z);
    leakDonor=&source.h[f];
    assert(prior==scores(receiver,a.x,f,a.z));
    a.x=receiver.step(a.x,f,a.z);
    leakDonor=nullptr;
    assert(a.x==max_element(prior.begin(),prior.end())-prior.begin());
    a.x=t.out[fixed];
    for(int j=0;j<2;j++){
        a.x=receiver.step(a.x,t.g[MERGE],a.z);
        a.ok&=a.x==t.target;
    }
    return a;
}
void testG(const Task&t,Duo& models,Model&base,Model& g,Model& balanced,const Arrived&p,
           int kind,int omit,int phase,int d,int j,int h){
    auto &left=models[0],&right=models[1];
    int y0=goal(kind,phase-1,j,h),y1=goal(kind,2-phase,j,h);
    assert(y0!=y1);
    int f=t.g[FORK];
    Arrived l=p,r=p;
    int x0=left.step(p.x,f,l.z),x1=right.step(p.x,f,r.z);
    double postStep=distanceZ(l.z,r.z);
    int active=0;
    for(int i=0;i<DIM;i++){
        float a=clamp(left.h[f].R[i%4][i],0.f,1.f);
        float b=clamp(right.h[f].R[i%4][i],0.f,1.f);
        float diff=contactLeak?-.25f*(a-b)*p.z[i]:0;
        assert(abs((l.z[i]-r.z[i])-diff)<5.e-7);
        active+=diff!=0;
    }
    bool fOK=readOne(left,t,p,FORK,t.out[y0])&&readOne(right,t,p,FORK,t.out[y1]);
    auto an=through(left,t,p),bn=through(right,t,p);
    if(!(an.ok&&bn.ok))throw NonFinite{};
    auto nat=evaluateG(g,t,an,bn,y0,y1);
    double nd=distanceZ(an.z,bn.z),nw=writeDifference(base,t,an,bn);
    for(int fixed:{0,1}){
        auto a=through(left,t,p,t.out[fixed]),b=through(right,t,p,t.out[fixed]);
        if(!(a.ok&&b.ok))throw NonFinite{};
        // Hold receiver logits constant. Transfer only leakage, both ways.
        auto swap=changeLeak(left,right,t,p,fixed),rev=changeLeak(right,left,t,p,fixed);
        assert(swap.z==b.z&&rev.z==a.z&&swap.ok&&rev.ok);
        auto common0=changeLeak(left,base,t,p,fixed),common1=changeLeak(right,base,t,p,fixed);
        assert(common0.z==common1.z&&common0.ok&&common1.ok);
        assert(writeDifference(base,t,common0,common1)==0);
        auto e=evaluateG(g,t,a,b,y0,y1),z=evaluateG(balanced,t,a,b,y0,y1);
        double post=distanceZ(a.z,b.z),write=writeDifference(base,t,a,b);
        if(!contactLeak)assert(post==0&&write==0&&!e.differ&&!z.differ);
        cout<<"g";key(t.seed,kind,omit,phase,d);
        cout<<','<<word[j]<<','<<h<<','<<fixed<<",1,"<<y0<<','<<y1<<','<<fOK
            <<','<<(x0==x1)<<','<<nat.differ<<','<<nd<<','<<nw<<','<<nat.right
            <<','<<post<<','<<write<<','<<active<<','<<postStep;
        for(auto q:{e,z})cout<<','<<q.gapMean<<','<<q.differ<<','<<q.right<<','<<q.wrong<<','<<q.full;
        cout<<','<<(a.ok&&b.ok)<<','<<(common0.ok&&common1.ok)<<'\n';
    }
}
void experiment(int seed){
    Paths paths(seed);auto&t=paths.lib[0][0];
    audit={};audit.study=true;
    auto init=trainMixed(paths.neutral);audit.study=false;
    Model &base=init.m;
    auto v=paths.get(base);
    Model g=base,balanced=base;
    trainG(g,t,v,true);balancedG(balanced,t,v);
    invariant(g,base,t.g[CHANGE]);invariant(balanced,base,t.g[CHANGE]);
    SequenceBank bank{};
    for(int k=0;k<=4;k++)for(int j=0;j<7;j++){
        if(j<3)bank[k][j]=v[k][j];
        else{
            auto q=setup(seed,"AB"+word[j],"BA"+word[j],ds[k]);
            bank[k][j]=observed(base,q);
        }
        for(auto&p:bank[k][j])if(!p.ok||p.x!=t.target)throw NonFinite{};
    }
    for(int kind=0;kind<5;kind++)for(int omit=-1;omit<4;omit++){
        Duo worlds{base,base};
        for(int phase:{1,2}){
            learn(worlds,bank,t,kind,phase,omit<0?0:2,omit);
            for(auto &m:worlds)invariant(m,base,t.g[FORK]);
            for(int k:{0,4,5,6,7}){
                if(k>4&&omit>=0)continue;
                array<array<int,7>,2> correct{};
                array<int,2> branch{},walk{};
                for(int j=0;j<(k>4?3:7);j++){
                    auto& p=k>4?v[k][j]:bank[k][j];
                    auto q=j<3?paths.lib[k][j]:setup(seed,"AB"+word[j],"BA"+word[j],ds[k]);
                    for(int s:{0,1}){
                        auto &m=worlds[s];
                        same(p,observed(m,q));
                        for(int h:{0,1}){
                            auto a=p[h];
                            int y=t.out[goal(kind,s^(phase==2),j,h)];
                            correct[s][j]+=readOne(m,t,a,FORK,y);
                            branch[s]+=symbol(m,t,a)==y;
                            walk[s]+=a.ok;
                        }
                    }
                    bool single=kind==0&&omit<0&&(j==1||j==2);
                    bool order=kind>=3&&(omit==1||omit==2)&&j==3+omit;
                    if(k<=4&&(single||order))
                        for(int h:{0,1})testG(t,worlds,base,g,balanced,p[h],kind,omit,phase,ds[k],j,h);
                }
                for(int s:{0,1}){
                    cout<<"f";key(seed,kind,omit,phase,ds[k]);cout<<','<<s;
                    for(int j=0;j<7;j++)cout<<','<<(k>4&&j>=3?-1:correct[s][j]);
                    cout<<','<<branch[s]<<','<<audit.peak<<','<<audit.worst<<','<<walk[s]<<'\n';
                }
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);circuit=design='T';arm='L';
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    for(int i=atoi(argv[1]);i<atoi(argv[2]);i++)for(bool use:{false,true}){
        contactLeak=use;leakDonor=nullptr;
        try{experiment(i);}catch(NonFinite&){cout<<"failure,"<<i<<','<<use<<'\n';}
    }
}
