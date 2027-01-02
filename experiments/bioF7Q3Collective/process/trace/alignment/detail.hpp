namespace alignlab{
struct Score{
    map<double,array<int,2>> freq;
    int pos=0,neg=0;
    double err=0;
    void push(double s,int y){
        freq[s][y]++;pos+=y;neg+=1-y;err+=(s-y)*(s-y);
    }
    void emit()const{
        double wins=0,n=0;
        for(auto&[s,j]:freq){wins+=j[1]*(n+j[0]*.5);n+=j[0];}
        cout<<','<<(pos&&neg?wins/(pos*double(neg)):-1)<<','<<(pos+neg?err/(pos+neg):-1);
    }
};
void diagnose(const Task&t,Mix mix,Layout c,int gap,const World&env,const vector<VisitRecord>&log){
    Synapse real(Tag0);auto& x=env.env.x;Score s[4];
    int retained[2]{},aligned[2]{},usable=0,any=0;
    for(int k=0;k<H;k++){
        int y=symbol(t,env.env.state[k],x[k]);
        real.scan(log[k].branch,y,[&](Pair v){
            auto g=cell(v);int truth=coincides(env.tau,k,v);
            s[0].push(v.estimate.ways/3.,truth);
            s[1].push(g.prior,truth);
            s[2].push(g.blind,truth);
            s[3].push(g.post,truth);
            if(v.third<0)return;
            auto m=real.r[v.third];int b=k-m.age,r=k-v.a;
            if(x[k]!=x[k-v.L]||x[r]!=x[r-v.M]||x[b]!=x[b-m.span])return;
            if(!unique3({x[k],x[r],x[b]}))return;
            any+=m.bit;
            if(!v.estimate.weight)return;
            ++usable;retained[m.bit]++;aligned[m.bit]+=truth;
        });
    }
    prefix(t,mix,c,gap);cout<<','<<s[0].pos<<','<<s[0].neg;
    for(auto& v:s)v.emit();
    for(int n:{any,usable,retained[1],aligned[1],retained[0],aligned[0]})cout<<','<<n;
    cout<<'\n';
}
}
