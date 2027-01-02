// No selector here appears in the original training or evaluation.
struct Change{
    bool path=true,f=true,g=true,rf=true,rg=true;
    int size=0,move=-1;
    double after=0;
};
void diagnose(const Task&t,int side,Model&base,Model&opp,Model&normal,int y,int w,
              const Pair& original,array<Change,7>&stats){
    assert(t.moves[0].size()==13);
    const int seed=t.seed;
    array<int,DIM> order{};
    iota(order.begin(),order.end(),0);
    mt19937 gen(seed+309801);
    shuffle(order.begin(),order.end(),gen);
    bitset<DIM> off,random;
    for(int j=0;j<DIM;j++)off[j]=base.base.u[t.target*DIM+j]==0;
    for(size_t j=0;j<off.count();j++)random[order[j]]=true;
    bitset<DIM> full;full.set();
    const bitset<DIM> masks[7]={{},off,~off,random,full,{},{}};
    Pair before{};
    for(int i:{0,1}){
        auto& p=before[i];
        p={t.target,{},true};
        for(int k=0;k<4;k++){
            p.x=normal.step(p.x,t.g[t.moves[i][k]],p.z);
            p.ok&=p.x==t.truth[i][k+1];
        }
        assert(p.ok&&p.x==t.target);
    }
    for(int kind=0;kind<7;kind++){
        auto &r=stats[kind];
        Pair a=before;
        r.size=masks[kind].count();
        for(int j=0;j<DIM;j++)if(masks[kind][j])swap(a[0].z[j],a[1].z[j]);
        for(int i:{0,1}){
            auto&p=a[i];
            int expected=t.target;
            for(int k=0;k<9;k++){
                int op=(kind>=5&&k==2)?int(MOVE_U)+kind-5:int(MERGE);
                if(k==8)p.ok&=p.x==t.target;
                p.x=normal.step(p.x,t.g[op],p.z);
                expected=t.rule[op][expected];
                if(k==2&&kind>=5)r.move=int(expected!=t.target);
                p.ok&=p.x==expected;
            }
            r.path&=p.ok&&p.x==t.target;
        }
        if(kind==0)same(original,a);
        if(kind==4)same(Pair{original[1],original[0]},a);
        r.after=distanceZ(a[0].z,a[1].z);
        r.f&=Ftest(base,t,a,0)&&Ftest(opp,t,a,1);
        r.rf&=Ftest(base,t,a,1)&&Ftest(opp,t,a,0);
        r.g&=test(normal,t,a,CHANGE,y,w);
        r.rg&=test(normal,t,a,CHANGE,w,y);
    }
}
int main(int argc,char**argv){
    assert(argc==4);gate='K';setMode(-2);
    int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    design=argv[3][0];arm=design=='U'?'F':'L';
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        experiment(seed,"AB","AB","BA");
    }
}
