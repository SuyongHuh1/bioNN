// Reuse the frozen task construction. Only the G exposure schedule varies.
#include "through_helpers.hpp"
int main(int argc,char**argv){
    assert(argc==3);gate='K';setMode(-2);
    int q=0;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    cout<<"seed,n,training,both,hit,hold,oneDirection,meanRatio,minRatio,maxRatio,maxFactor,err\n";
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        auto t=setup(seed,"AB","BA",0);
        Model base=initial(t).m;Pair p=observed(base,t);
        assert(p[0].ok&&p[1].ok&&Ftest(base,t,p,0));
        int g=t.g[CHANGE],s=t.target;
        assert(base.base.ask(s,g)==t.out[2]);
        auto a=feature(base,s,p[0].z),b=feature(base,s,p[1].z);
        double norm[2]={1+dotp(a,a),1+dotp(b,b)},cross=1+dotp(a,b);
        double r0=cross/norm[0],r1=cross/norm[1];
        for(int n:{6,12,128,1280})for(string mode:{"paired","single","unpaired","zero"}){
            bool hit=true,hold=true;int count=0;double err=0;
            for(int side:{0,1}){
                Model m=base;
                mt19937 gen(seed+7901);
                for(int round=0;round<n/2;round++){
                    int first=gen()%2;
                    for(int k=0;k<2;k++){
                        bool fresh=mode=="single" || k!=first;
                        int i=side^(!fresh);
                        if(mode=="unpaired"&&round%2==1)i=1-i;
                        State z=mode=="zero"?State{}:p[i].z;
                        m.step(p[i].x,g,z,t.out[2+fresh]);
                    }
                }
                invariant(m,base,g);
                auto pp=observed(m,t);same(pp,p);
                assert(Ftest(m,t,pp,0));
                bool v=probe(m,t,pp,side,CHANGE,t.out[3],'N').all();
                bool w=probe(m,t,pp,1-side,CHANGE,t.out[2],'N').all();
                hit&=v;hold&=w;count+=v&&w;
                if(mode=="single")for(int i:{0,1}){
                    double mhat=-1+2*(1-pow(1-norm[side]/32,n))*(i==side?1:cross/norm[side]);
                    err=max(err,abs(gap(m,t,CHANGE,t.out[3],t.out[2],p[i].z)-mhat));
                }
            }
            cout<<seed<<','<<n<<','<<mode<<','<<(hit&&hold)<<','<<hit<<','<<hold<<','<<(count==1)
                <<','<<(r0+r1)/2<<','<<min(r0,r1)<<','<<max(r0,r1)<<','<<max(norm[0],norm[1])/32
                <<','<<err<<'\n';
        }
    }
    return 0;
}
