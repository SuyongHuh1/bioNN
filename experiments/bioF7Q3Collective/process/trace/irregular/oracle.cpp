#include "schedule.hpp"
namespace challenge{
using namespace timing;
const char* modes[]={"grid","clock","iid","burst","skew","mix","shuffled"};
struct Summary{
    int solved=0,pre=0,graph=0;
    double weakest=1e6,indirect=-1e6;
};
struct Sign{
    int n[4]{},sum[4]{};
    void add(int i,int x){n[i]++;sum[i]+=x;}
};
// Independent increments. Analyze a single fixed relation assignment so
// repetitions of equivalent roles are not counted as new evidence.
Sign windows(int seed,const Plan&e,bool jumps){
    Sign r;
    mt19937 gen(seed+231457),tm(seed+372133);
    int symbols[8]={0,0,1,3,4,6,7,7};
    int state[513]{};int time[513]{};
    for(int i=1;i<=512;i++){
        state[i]=state[i-1]^symbols[gen()%8];time[i]=i;
    }
    if(jumps)for(int i=1;i<=512;i+=2)time[i]=i-1+2*int(tm()%2);
    int last[]={-1,-1,-1},left=-1,right=-1,prev=-1,z=0;
    for(int k=0;k<513*3;k++){
        int j=e.x[k],t=time[k/3],a=last[j];
        int y=a<0?0:1-2*((state[a]^state[t])>>j&1);
        if(j!=prev&&a>=0&&left>=0&&t>a&&right>left){
            bool direct=j==1||prev==1;
            if(!direct)r.add(3,y*z);
            else if(a!=left||t!=right)r.add(2,y*z);
            else if(t-a<=2)r.add(t-a-1,y*z);
        }
        left=a;right=t;prev=j;z=y;last[j]=t;
    }
    return r;
}
void evaluate(const Task&t){
    Task ini=t;ini.out[1]=ini.out[0];auto r=initial(ini);
    bool ctrl;auto in=study3(r,t,noBB,ctrl);
    auto&m=r.m;int g=t.g[CHANGE];
    Head clear=m.h[g];unpack(clear);
    Paths v{};
    for(int j=0;j<3;j++){
        v[j]=in[j].v;v[j].p=j;
    }
    for(int mode=0;mode<7;mode++){
        Law laws[]={IDLE,IDLE,IID,BURST,SKEW,MIX,IDLE};
        Plan e(t,noBB,Config{modes[mode],laws[mode]});
        if(mode==6){
            mt19937 gen(t.seed+837214);
            shuffle(e.x.begin(),e.x.begin()+1539,gen);
            shuffle(e.x.begin()+1539,e.x.end(),gen);
        }
        auto signs=windows(t.seed,e,mode==1);
        Summary rec[2]{};
        Indices ix{0,1,2};
        do{
            int center=ix[1];auto role=invert(ix);
            for(int inv:{0,1})for(int known:{0,1}){
                auto&u=rec[known];m.h[g]=clear;Local l(ADAPT);
                if(known)for(int i=0;i<3;i++)for(int j=i+1;j<3;j++)
                    l.w[l.edge(i,j)]=i==center||j==center?1:-1;
                auto apply=[&](Local&policy,int j,int y){
                    if(!known)writePulse(m,g,v[j],policy,mask,y);
                    else{
                        auto z=v[j].a.z;
                        auto f=mask(j,policy);assert(!branchInput);branchInput=f.data();
                        m.step(v[j].a.x,g,z,y);branchInput=nullptr;
                    }
                };
                for(int k=0;k<N;k++){
                    int j=e.x[k];
                    int state=k<1539?(e.state[k]^(inv?7:0)):7;
                    apply(l,j,symbol(t,state,role[j]));
                }
                u.graph+=topology({v[ix[0]],v[ix[1]],v[ix[2]]},l)==3;
                for(int i=0;i<3;i++)for(int j=i+1;j<3;j++){
                    double w=l.w[l.edge(i,j)];
                    if(i==center||j==center)u.weakest=min(u.weakest,w);
                    else u.indirect=max(u.indirect,w);
                }
                auto matches=[&](const Local&policy,int j,int y){
                    auto z=v[j];z.f=mask(j,policy);
                    Local plain(ADAPT);plain.mode=PLAIN;
                    return full(m,t,z,plain,y);
                };
                bool pre=ctrl;
                for(int i=0;i<3;i++)pre&=matches(l,i,t.out[0]);
                u.pre+=pre;
                auto snapshot=m.h[g];
                for(int src=0;src<3;src++){
                    m.h[g]=snapshot;auto local=l;
                    for(int k=0;k<6;k++)apply(local,src,t.out[3]);
                    bool ok=pre;
                    for(int j=0;j<3;j++){
                        bool move=j==src||j==center||src==center;
                        ok&=matches(local,j,t.out[move?3:0]);
                    }
                    u.solved+=ok;
                }
            }
        }while(next_permutation(ix.begin(),ix.end()));
        cout<<t.seed<<','<<modes[mode]<<','<<ctrl;
        for(auto&u:rec)cout<<','<<u.graph<<','<<u.pre<<','<<u.solved<<','<<u.weakest<<','<<u.indirect;
        for(int i=0;i<4;i++)cout<<','<<signs.n[i]<<','<<signs.sum[i];
        cout<<'\n';
    }
}
}
int main(int argc,char**argv){
    assert(argc==3);setup();arm='L';mixedLeak=true;
    for(int s=atoi(argv[1]);s<atoi(argv[2]);s++)challenge::evaluate(Task(s,0));
}
