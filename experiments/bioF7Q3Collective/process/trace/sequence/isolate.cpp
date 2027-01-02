// Post-hoc ablation. Reproduce every single slot of hold, omit double writes.
// A sequence is read from a fresh state and training changes only the F head.
#include "event.cpp"
int targetHalf(int kind,int h,int e,int world){
    if(!e)return h;
    bool second=e==2-world;
    if(!kind)return h^second;
    return second?(kind-1)%2:(h^(kind>=3));
}
void experiment(int seed){
    Paths paths(seed);
    auto& t=paths.lib[0][0];
    auto init=trainMixed(paths.neutral);
    auto grid=paths.get(init.m);
    const char *ks[]={"flip","set0","set1","order0","order1"};
    for(int k=0;k<5;k++){
        Duo models{init.m,init.m};
        for(int phase:{1,2}){
            array<int,48> idx{};iota(idx.begin(),idx.end(),0);
            mt19937 gen(seed+202001+phase*1009);
            int count=0;
            for(int r=0;r<1280;r++){
                shuffle(idx.begin(),idx.end(),gen);
                for(int i:idx)if(i<24){
                    int e=i/2%3,h=i%2;
                    count++;
                    for(int s:{0,1}){
                        auto p=grid[i/6][e][h];
                        int y=targetHalf(k,h,e,s^(phase==2));
                        models[s].step(p.x,t.g[FORK],p.z,t.out[y]);
                    }
                }
            }
            assert(count==30720);
            for(int s:{0,1})for(int i:{0,4}){
                int w=s^(phase==2);
                cout<<seed<<','<<ks[k]<<','<<s<<','<<phase<<','<<ds[i];
                for(string u:{"N","A","B","AA","AB","BA","BB"}){
                    string extra=u=="N"?"":u;
                    auto q=setup(seed,"AB"+extra,"BA"+extra,ds[i]+(u=="N"?2:0));
                    auto p=observed(models[s],q);int ok=0;
                    for(int h:{0,1}){
                        int y=h;
                        for(char c:extra)y=targetHalf(k,y,1+c-'A',w);
                        ok+=readOne(models[s],t,p[h],FORK,t.out[y]);
                    }
                    cout<<','<<ok;
                }
                cout<<'\n';
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);circuit=design='T';arm='L';
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);
    for(int i=atoi(argv[1]);i<atoi(argv[2]);i++)experiment(i);
}
