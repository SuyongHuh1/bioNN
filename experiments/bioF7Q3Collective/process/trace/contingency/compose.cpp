#include "event.cpp"
// Only regenerate the pre-F states, in physical event order.
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    circuit=design='T';arm='L';
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        Paths paths(seed);
        auto init=trainMixed(paths.neutral);
        for(int k=0;k<=4;k++){
            for(string key:{"N","A","B","AA","AB","BA","BB","NN"}){
                if(k!=0&&k!=4&&key.size()>1)continue;
                string extra=key[0]=='N'?"":key;
                Task t=setup(seed,"AB"+extra,"BA"+extra,ds[k]+(key[0]=='N'?2*key.size():0));
                auto p=observed(init.m,t);
                for(int h:{0,1}){
                    assert(p[h].ok);
                    cout<<seed<<','<<ds[k]<<','<<key<<','<<h;
                    for(float z:p[h].z)cout<<','<<z;
                    cout<<'\n';
                }
            }
        }
    }
}
