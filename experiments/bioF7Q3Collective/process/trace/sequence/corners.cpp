#include "event.cpp"
// Independent reconstruction of held-out flip schedules. Do not call the new
// learn() or goal(). Re-derive odd/even parity from the physical events.
void corners(int seed){
    Paths paths(seed);
    auto& t=paths.lib[0][0];
    auto init=trainMixed(paths.neutral);
    Model& base=init.m;
    auto v=paths.get(base);
    array<array<Pair,7>,5> p{};
    for(int k=0;k<5;k++)for(int j=0;j<7;j++){
        if(j<3)p[k][j]=v[k][j];
        else{
            string u=string(1,'A'+(j-3)/2)+char('A'+(j-3)%2);
            auto a=setup(seed,"AB"+u,"BA"+u,ds[k]);
            p[k][j]=observed(base,a);
        }
        for(int h:{0,1}){
            assert(p[k][j][h].ok);
            cout<<"state,"<<seed<<','<<ds[k]<<','<<j<<','<<h;
            for(float z:p[k][j][h].z)cout<<','<<z;
            cout<<'\n';
        }
    }
    for(int j=0;j<4;j++)for(int start:{0,1}){
        auto m=base;
        for(int phase:{1,2}){
            int w=(start+phase-1)%2;
            mt19937 gen(seed+202001+phase*1009);
            array<int,48> a{};iota(a.begin(),a.end(),0);
            for(int r=0;r<1280;r++){
                shuffle(a.begin(),a.end(),gen);
                for(int idx:a){
                    int k=idx/6%4, h=idx%2, key=idx%6/2;
                    if(idx>=24)key=3+key+int(key>=j);
                    assert(key!=3+j);
                    int b=h;
                    if(key==2-w ||key==4||key==5)b=1-h;
                    auto e=p[k][key][h];
                    m.step(e.x,t.g[FORK],e.z,t.out[b]);
                }
            }
            for(int k:{0,4}){
                cout<<"margin,"<<seed<<','<<j<<','<<start<<','<<phase<<','<<ds[k];
                for(int q=3;q<7;q++){
                    for(int h:{0,1}){
                        auto e=p[k][q][h];
                        int b=h^(q==4||q==5);
                        double val=gap(m,t,FORK,t.out[0],t.out[1],e.z);
                        cout<<','<<(b?-val:val)<<','<<readOne(m,t,e,FORK,t.out[b]);
                    }
                }
                cout<<'\n';
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);circuit=design='T';arm='L';
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    for(int i=atoi(argv[1]);i<atoi(argv[2]);i++)corners(i);
}
