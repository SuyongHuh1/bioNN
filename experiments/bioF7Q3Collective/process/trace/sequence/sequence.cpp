#include "event.cpp"
// Only schedules and probes. Use Modes T and the original trial functions.
const array<string,15> word={"N","A","B","AA","AB","BA","BB",
                            "AAA","AAB","ABA","ABB","BAA","BAB","BBA","BBB"};
const char* kindName[]={"flip","set0","set1","order0","order1"};
const char* arms[]={"solo","all","hold","shuffle"};
int goal(int kind,int w,int j,int h){
    for(char c:word[j]){
        if(c=='N')continue;
        bool second=(c-'A')^w;
        if(kind==0)h^=second;
        else if(second)h=(kind-1)%2;
        else if(kind>=3)h^=1;
    }
    return h;
}
using SequenceBank=array<array<Pair,15>,5>;
void learn(Duo& models,const SequenceBank& v,const Task&t,int kind,int phase,int armId,int omit){
    int f=t.g[FORK];
    if(!armId){
        // Same sequence of physical examples and outcomes as Contingency 16x
        // for the three tasks shared with that run.
        for(int block=0;block<16;block++){
            mt19937 gen(t.seed+65537*block+202001+phase*1009);
            array<int,24> order{};iota(order.begin(),order.end(),0);
            for(int j=0;j<160;j++){
                shuffle(order.begin(),order.end(),gen);
                for(int i:order)for(int s:{0,1}){
                    int w=s^(phase==2),e=event(i/2%3,w),h=i%2;
                    auto p=v[i/6][e][h];
                    models[s].step(p.x,f,p.z,t.out[goal(kind,w,e,h)]);
                }
            }
        }
        return;
    }
    // Every round has 24 single and 24 double observations. For all, rotate
    // the excluded physical pair, so every pair is trained in 960 rounds.
    mt19937 gen(t.seed+202001+phase*1009),mix(t.seed+9121+257*phase);
    array<int,48> order{};iota(order.begin(),order.end(),0);
    int freq[4][7][2]={};
    for(int r=0;r<1280;r++){
        int skip=armId==1? r%4:omit;
        int ids[3],n=0;
        for(int q=0;q<4;q++)if(q!=skip)ids[n++]=3+q;
        array<array<int,6>,4> perm{};
        for(auto &a:perm){
            iota(a.begin(),a.end(),0);
            if(armId==3)shuffle(a.begin(),a.end(),mix);
        }
        shuffle(order.begin(),order.end(),gen);
        for(int i:order){
            bool twice=i>=24;
            int k=(i/6)%4,j=i%6,src=twice?perm[k][j]:j;
            int u=twice?ids[src/2]:src/2,y=twice?ids[j/2]:j/2;
            ++freq[k][u][src%2];
            for(int s:{0,1}){
                auto p=v[k][u][src%2];
                int label=goal(kind,s^(phase==2),y,j%2);
                models[s].step(p.x,f,p.z,t.out[label]);
            }
        }
    }
    for(auto &row:freq)for(int j=0;j<7;j++)for(int n:row[j])
        assert(n==(j<3?1280:armId==1?960:j==omit+3?0:1280));
}
struct Sample{
    int correct[15]{},branch=0;
};
struct Causal{
    int need=0,fPair=0,erased=0,diffWorld=0,sameF=0,nativeG=0,nativeWrite=0;
    int postDiff=0,writeDiff=0,select=0,recover=0,correct=0,worldFixed=0;
    double low=1.e9,high=0;
};
void intervene(Causal& c,Duo& models,Model& g,const Model& blank,const Task&t,
               const Pair&p,int kind,int j,int s,int w){
    auto &m=models[s];auto &other=models[1-s];
    int decision[2],wanted[2];
    Arrived normal[2];
    for(int h:{0,1}){
        decision[h]=symbol(m,t,p[h]);
        wanted[h]=goal(kind,w,j,h);
        c.diffWorld+=decision[h]!=symbol(other,t,p[h]);
        normal[h]=through(m,t,p[h]);
        assert(normal[h].ok);
    }
    c.need=wanted[0]!=wanted[1];
    c.fPair=decision[0]==t.out[wanted[0]]&&decision[1]==t.out[wanted[1]];
    auto mean=p;
    for(int i=0;i<DIM;i++)mean[0].z[i]=mean[1].z[i]=(p[0].z[i]+p[1].z[i])*.5f;
    c.erased=symbol(m,t,mean[0])==t.out[wanted[0]]&&symbol(m,t,mean[1])==t.out[wanted[1]];
    assert(!c.need||!c.erased);
    auto choose=[&](Arrived a){return g.step(a.x,t.g[CHANGE],a.z);};
    if(decision[0]==decision[1]){
        c.sameF=1;
        c.nativeG=choose(normal[0])!=choose(normal[1]);
        c.nativeWrite=writeDifference(blank,t,normal[0],normal[1])>0;
    }
    for(int fixed:{0,1}){
        Arrived a[2];int out[2];
        for(int h:{0,1}){
            a[h]=through(m,t,p[h],t.out[fixed]);
            auto b=through(other,t,p[h],t.out[fixed]);
            assert(a[h].ok&&b.ok&&a[h].z==b.z&&a[h].x==b.x);
            out[h]=choose(a[h]);
            assert(choose(b)==out[h]&&writeDifference(blank,t,a[h],b)==0);
            c.worldFixed++;
        }
        double distance=writeDifference(blank,t,a[0],a[1]);
        c.low=min(c.low,distance);c.high=max(c.high,distance);
        c.postDiff+=a[0].z!=a[1].z;
        c.writeDiff+=distance>0;
        c.select+=out[0]!=out[1];
        c.recover+=out[0]==t.out[2]&&out[1]==t.out[3];
        c.correct+=out[0]==t.out[2+wanted[0]]&&out[1]==t.out[2+wanted[1]];
    }
}
void experiment(int seed){
    Paths paths(seed);auto&t=paths.lib[0][0];
    audit={};audit.study=true;
    auto init=trainMixed(paths.neutral);audit.study=false;
    Model &base=init.m;
    auto v=paths.get(base);
    Model via=base;trainG(via,t,v,true);invariant(via,base,t.g[CHANGE]);
    SequenceBank bank{};
    for(int k=0;k<=4;k++)for(int j=0;j<15;j++){
        if(j<3)bank[k][j]=v[k][j];
        else{
            auto q=setup(seed,"AB"+word[j],"BA"+word[j],ds[k]);
            bank[k][j]=observed(base,q);
        }
        for(auto&p:bank[k][j])assert(p.ok&&p.x==t.target);
    }
    for(int kind=0;kind<5;kind++)for(int a=0;a<4;a++)
    for(int omit=(a<2?-1:0);omit<(a<2?0:4);omit++){
        Duo worlds{base,base};
        for(int phase:{1,2}){
            learn(worlds,bank,t,kind,phase,a,omit);
            for(int s:{0,1}){
                auto &m=worlds[s];int w=s^(phase==2);
                invariant(m,base,t.g[FORK]);
                for(int k:{0,4}){
                    auto key=[&](){cout<<','<<seed<<','<<kindName[kind]<<','<<arms[a]<<','<<omit
                                           <<','<<s<<','<<phase<<','<<ds[k];};
                    Sample r{};
                    for(int j=0;j<15;j++){
                        auto &p=bank[k][j];
                        for(int h:{0,1}){
                            int y=t.out[goal(kind,w,j,h)];
                            r.correct[j]+=readOne(m,t,p[h],FORK,y);
                            r.branch+=symbol(m,t,p[h])==y;
                        }
                        if(a==2&&j==omit+3){
                            auto q=setup(seed,"AB"+word[j],"BA"+word[j],ds[k]);
                            same(p,observed(m,q));same(p,observed(worlds[1-s],q));
                            Causal c;
                            intervene(c,worlds,via,base,t,p,kind,j,s,w);
                            cout<<"causal";key();
                            for(auto z:{c.need,c.fPair,c.erased,c.diffWorld,c.sameF,c.nativeG,c.nativeWrite,
                                        c.postDiff,c.writeDiff,c.select,c.recover,c.correct,c.worldFixed})cout<<','<<z;
                            cout<<','<<c.low<<','<<c.high<<'\n';
                        }
                    }
                    cout<<"trial";key();
                    for(int count:r.correct)cout<<','<<count;
                    cout<<','<<r.branch<<','<<audit.peak<<','<<audit.worst<<'\n';
                }
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);circuit=design='T';arm='L';
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    for(int i=atoi(argv[1]);i<atoi(argv[2]);i++){
        try{experiment(i);}catch(NonFinite&){cout<<"failure,"<<i<<'\n';}
    }
}
