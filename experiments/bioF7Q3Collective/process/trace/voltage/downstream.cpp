#include "schedule.cpp"
// Diagnostic only: a G copy can see interleaved examples from both settled
// models of phase 1, with direct observations. No change to the cell or rule.
using Both=array<array<array<array<Pair,2>,3>,5>,2>;
void diagnostic(int seed){
    Paths paths(seed);auto&t=paths.lib[0][0];
    audit={};audit.study=true;
    auto init=trainMixed(paths.neutral);audit.study=false;
    Model &base=init.m;
    auto v=paths.get(base);
    Model g=base;
    trainG(g,t,v,true);
    Duo worlds{base,base};
    SequenceBank bank{};
    for(int k=0;k<5;k++)for(int e=0;e<3;e++)bank[k][e]=v[k][e];
    for(int phase:{1,2}){
        learn(worlds,bank,t,0,phase,0,-1);
        Both data{};
        for(int s:{0,1})for(int k=0;k<5;k++)for(int e=0;e<3;e++)
        for(int fixed:{0,1})for(int h:{0,1}){
            auto a=through(worlds[s],t,v[k][e][h],t.out[fixed]);
            assert(a.ok&&a.x==t.target);
            data[s][k][e][fixed][h]=a;
        }
        if(!contactLeak)assert(data[0][0][1][0][0].z==data[1][0][1][0][0].z);
        if(phase==1){
            mt19937 gen(seed+87503);
            array<int,96> schedule{};
            iota(schedule.begin(),schedule.end(),0);
            for(int r=0;r<640;r++){
                shuffle(schedule.begin(),schedule.end(),gen);
                for(int i:schedule){
                    int h=i%2,fixed=i/2%2,e=i/4%3,k=i/12%4,s=i/48;
                    auto a=data[s][k][e][fixed][h];
                    g.step(a.x,t.g[CHANGE],a.z,t.out[2+goal(0,s,e,h)]);
                }
            }
        }
        for(int k:{0,4})for(int s:{0,1})for(int e=0;e<3;e++)for(int fixed:{0,1})for(int h:{0,1}){
            auto &a=data[s][k][e][fixed][h];
            int y=goal(0,s^(phase==2),e,h);
            bool ok=readOne(g,t,a,CHANGE,t.out[2+y]);
            cout<<seed<<','<<(contactLeak?'P':'T')<<','<<s<<','<<phase<<','<<ds[k]<<','<<e<<','<<fixed<<','<<h<<','<<y<<','<<ok;
            for(float z:a.z)cout<<','<<z;
            cout<<'\n';
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);circuit=design='T';arm='L';
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    for(int i=atoi(argv[1]);i<atoi(argv[2]);i++)for(bool use:{false,true}){
        contactLeak=use;diagnostic(i);
    }
}
