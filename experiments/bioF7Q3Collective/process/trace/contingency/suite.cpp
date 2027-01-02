#include "event.cpp"
void experiment(int seed){
    Paths paths(seed);auto&t=paths.lib[0][0];
    audit={};
    array<array<Block,3>,4> results{};
    Grid v{};
    bool fail=false;
    array<int,ND> nF{},nD{},nV{};
    try{
        audit.study=true;
        auto init=trainMixed(paths.neutral);
        audit.study=false;
        Model &base=init.m;
        v=paths.get(base);
        Model direct=base,via=base;
        trainG(direct,t,v,false);trainG(via,t,v,true);
        invariant(direct,base,t.g[CHANGE]);invariant(via,base,t.g[CHANGE]);
        for(int k=0;k<ND;k++){
            for(int h:{0,1}){
                Arrived p=v[k][0][h];
                nF[k]+=readOne(base,t,p,FORK,t.out[h]);
                nD[k]+=readOne(direct,t,p,CHANGE,t.out[h+2]);
                nV[k]+=readOne(via,t,through(base,t,p),CHANGE,t.out[h+2]);
            }
        }
        for(int kind=0;kind<4;kind++){
            Duo worlds{base,base};
            trainF(worlds,v,t,kind,1,false);
            examine(results[kind][0],worlds,direct,via,base,v,paths,1,kind);
            auto control=worlds;
            trainF(worlds,v,t,kind,2,false);
            examine(results[kind][1],worlds,direct,via,base,v,paths,2,kind);
            trainF(control,v,t,kind,2,true);
            examine(results[kind][2],control,direct,via,base,v,paths,3,kind);
        }
    }catch(NonFinite&){fail=true;}
    for(int k=0;k<ND;k++){
        cout<<"base,"<<circuit<<','<<seed<<','<<ds[k]<<','<<nF[k]<<','<<nD[k]<<','<<nV[k];
        audit.emit(cout,fail);
        for(int kind=0;kind<4;kind++)for(int start:{0,1})for(int phase:{1,2,3})
            results[kind][phase-1][start][k].emit(seed,kind,start,phase,ds[k],fail);
        if(k==0||k==4)for(int e=0;e<3;e++)for(int h:{0,1}){
            cout<<"state,"<<circuit<<','<<seed<<','<<ds[k]<<','<<e<<','<<h<<','<<fail;
            for(float q:v[k][e][h].z)cout<<','<<(fail?0:q);
            cout<<'\n';
        }
    }
}
int main(int argc,char**argv){
    assert(argc==4);gate='K';setMode(-2);
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    circuit=argv[3][0];design=circuit=='W'?'T':circuit;arm=circuit=='W'?'F':'L';
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)experiment(seed);
}
