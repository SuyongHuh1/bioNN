#include "schedule.cpp"
// Check pre-F equivalence, including the other commands, without reusing
// the T voltage in P. Count truly active positive conductances, not reads.
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);circuit=design='T';arm='L';
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        Paths paths(seed);
        auto&t=paths.lib[0][0];audit={};
        contactLeak=false;
        auto left=trainMixed(paths.neutral);
        contactLeak=true;
        auto right=trainMixed(paths.neutral);
        auto &a=left.m,&b=right.m;
        bool eq=a.base.u==b.base.u&&a.base.W==b.base.W;
        int positive=0;
        for(int g=0;g<7;g++){
            eq&=a.h[g].R==b.h[g].R&&a.h[g].b==b.h[g].b;
            if(g!=t.g[FORK]&&g!=t.g[CHANGE])
                for(int i=0;i<DIM;i++)positive+=b.h[g].R[i%4][i]>0;
        }
        for(int j=0;j<84;j++)eq&=equal(a.base.m[j].c,a.base.m[j].c+4,b.base.m[j].c);
        int diff=0;
        for(int k=0;k<ND;k++)for(int j=0;j<(k>4?3:7);j++){
            auto u=j<3?paths.lib[k][j]:setup(seed,"AB"+word[j],"BA"+word[j],ds[k]);
            contactLeak=false;auto z=observed(a,u);
            contactLeak=true;auto p=observed(b,u);
            for(int h:{0,1})diff+=p[h].z!=z[h].z||p[h].x!=z[h].x||!p[h].ok||!z[h].ok;
        }
        cout<<seed<<','<<eq<<','<<positive<<','<<diff<<'\n';
    }
}
