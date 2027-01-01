// Check the closed form against the actual six steps of G training in L.
void diagnose(const Task&t,bool loop){
    auto base=initial(t);
    auto seq=makeCommands(t.seed,32);
    auto train=loop?walkPair(base.m,t,seq[0],'R'):pairAt(base.m,t,true);
    assert(ok(train));
    double maxerr=0,mean[2]={},positive[2]={},minOpp=1e9;
    int count=0;
    for(int i:{0,1}){
        Run r=base;
        int g=t.g[CHANGE];
        assert(r.m.base.ask(t.target,g)==t.out[2]);
        assert(r.m.h[g].R==Head{}.R&&r.m.h[g].b==Head{}.b);
        auto fi=feature(r.m,t.target,train[i].z);
        double norm=1+dotp(fi,fi);
        for(int k=0;k<6;k++){
            auto z=train[i].z;
            r.teach(t.target,g,t.out[3],z);
        }
        invariant(r.m,base.m,g);
        for(int j=1;j<=(loop?7:1);j++){
            auto test=loop?walkPair(r.m,t,seq[j],'R'):pairAt(r.m,t,false);
            assert(ok(test));
            count++;
            for(int b:{0,1}){
                auto& p=test[i^b];assert(p.x==t.target);
                auto fj=feature(r.m,p.x,p.z);
                double theory=-1+2*(1-pow(1-norm/32,6))*(1+dotp(fi,fj))/norm;
                double real=gap(r.m,t,CHANGE,t.out[3],t.out[2],p.z);
                maxerr=max(maxerr,abs(theory-real));
                positive[b]+=real>0;
                mean[b]+=real;
                if(b)minOpp=min(minOpp,real);
            }
        }
    }
    cerr<<setprecision(12)<<t.seed<<','<<(loop?32:t.L)<<','<<count<<','<<mean[0]/count<<','
        <<mean[1]/count<<','<<positive[0]/count<<','<<positive[1]/count<<','<<minOpp<<','<<maxerr<<'\n';
}
