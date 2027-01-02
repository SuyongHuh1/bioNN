// Diagnostic only. Reuse the compiled design and the existing harness functions.
// Included at the end of a generated translation unit in place of main.
void margins(Model& m,const Task& t,const Pair& p,int op,int v,int w){
    double first=gap(m,t,op,v,w,p[0].z);
    double other=gap(m,t,op,v,w,p[1].z);
    cout<<','<<first-other<<','<<(first+other)/2;
}
int main(int argc,char**argv){
    assert(argc==3);
    gate='K';setMode(-2);design='R';int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++)for(int train:{0,8}){
        Task t=setup(seed,"AB","BA",train);
        auto base=initial(t),opp=initial(reversed(t));
        auto p=observed(base.m,t);
        const int g=t.g[CHANGE];
        Head control{};
        for(int side:{0,1}){
            auto normal=base.m,clear=base.m;
            mt19937 gen(seed+7901);
            for(int n=0;n<640;n++){
                int order=gen()%2;
                for(int j:{0,1}){
                    bool fresh=j!=order;
                    int i=fresh?side:1-side,o=t.out[2+fresh];
                    State z=p[i].z,zero{};
                    normal.step(p[i].x,g,z,o);clear.step(p[i].x,g,zero,o);
                }
            }
            if(!side)control=clear.h[g];
            else assert(control.R==clear.h[g].R && control.b==clear.h[g].b);
            int y=t.out[3-side],w=t.out[2+side];
            bool hit=test(clear,t,p,CHANGE,y,w);
            for(int d=train;d<=(train?train:32);d++){
                auto u=setup(seed,"AB","BA",d);
                auto a=observed(normal,u);
                assert(a[0].ok&&a[1].ok);
                Model& f=side?opp.m:base.m;
                cout<<seed<<','<<train<<','<<side<<','<<d<<','<<hit
                    <<','<<Ftest(f,u,a,side)<<','<<Ftest(f,u,a,1-side)
                    <<','<<test(normal,u,a,CHANGE,y,w)<<','<<test(normal,u,a,CHANGE,w,y);
                margins(f,u,a,FORK,t.out[side],t.out[1-side]);
                margins(normal,u,a,CHANGE,y,w);
                cout<<','<<distanceZ(a[0].z,a[1].z)<<'\n';
            }
        }
    }
    assert(!audit.bad);
}
