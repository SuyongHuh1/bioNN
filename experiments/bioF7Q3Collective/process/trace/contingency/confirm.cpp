#include "event.cpp"
void repeat16(Duo& models,const Grid& v,const Task&t,int kind,int phase,bool mix){
    for(int i=0;i<16;i++){
        Task q=t;q.seed+=65537*i;
        trainF(models,v,q,kind,phase,mix);
    }
}
struct Detail{
    int clamped=0;
    array<int,5> twice{};
};
using Details=array<array<Detail,ND>,2>;
void detail(Details& out,Duo& worlds,Model& via,const Grid& v,const Task&t,int kind,int phase){
    for(int start:{0,1})for(int k:{0,4}){
        int w=start^(phase==2);
        auto &r=out[start][k];auto &m=worlds[start];
        for(int role=0;role<3;role++)for(int h:{0,1}){
            int y=answer(h,role,kind);
            Arrived p=through(m,t,v[k][event(role,w)][h],t.out[y]);
            r.clamped+=readOne(via,t,p,CHANGE,t.out[2+y]);
        }
        for(int j=0;j<5;j++){
            int first=j==4?0:1+j/2,second=j==4?0:1+j%2;
            string extra;
            if(j<4)for(int role:{first,second})extra+=char('A'+event(role,w)-1);
            Task u=setup(t.seed,"AB"+extra,"BA"+extra,ds[k]+(j==4?4:0));
            assert(u.moves[0].size()==size_t(9+ds[k]));
            auto p=observed(m,u);
            for(int h:{0,1}){
                int y=answer(answer(h,first,kind),second,kind);
                r.twice[j]+=readOne(m,t,p[h],FORK,t.out[y]);
            }
        }
    }
}
void experiment(int seed){
    Paths paths(seed);auto&t=paths.lib[0][0];
    audit={};
    array<array<Block,3>,3> results{};
    array<array<Details,2>,3> details{};
    bool fail=false;
    try{
        audit.study=true;
        auto init=trainMixed(paths.neutral);
        audit.study=false;
        Model& base=init.m;
        auto v=paths.get(base);
        Model direct=base,via=base;
        trainG(direct,t,v,false);trainG(via,t,v,true);
        invariant(direct,base,t.g[CHANGE]);invariant(via,base,t.g[CHANGE]);
        for(int kind=0;kind<3;kind++){
            Duo worlds{base,base};
            for(int phase:{1,2}){
                if(phase==2){
                    auto control=worlds;
                    repeat16(control,v,t,kind,2,true);
                    examine(results[kind][2],control,direct,via,base,v,paths,3,kind);
                }
                repeat16(worlds,v,t,kind,phase,false);
                examine(results[kind][phase-1],worlds,direct,via,base,v,paths,phase,kind);
                detail(details[kind][phase-1],worlds,via,v,t,kind,phase);
            }
        }
    }catch(NonFinite&){fail=true;}
    for(int k=0;k<ND;k++)for(int kind=0;kind<3;kind++)for(int start:{0,1})for(int phase:{1,2,3}){
        results[kind][phase-1][start][k].emit(seed,kind,start,phase,ds[k],fail);
        if(phase!=3&&(k==0||k==4)){
            auto&r=details[kind][phase-1][start][k];
            cout<<"double,"<<seed<<','<<names[kind]<<','<<start<<','<<phase<<','<<ds[k]<<','<<(fail?0:r.clamped);
            for(int x:r.twice)cout<<','<<(fail?0:x);
            cout<<','<<fail<<'\n';
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    circuit=design='T';arm='L';
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)experiment(seed);
}
