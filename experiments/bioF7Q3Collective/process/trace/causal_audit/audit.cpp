// Evaluation harness only. mirror is never passed into the model.
char arm='L';
#include "contacts_model.hpp"
int mirror=0;
#include "paired.hpp"
void monitor(const Vec&){}
void measureBase(Model&,const Task&,int){}

bool sameHead(const Head &a,const Head &b){return a.R==b.R && a.b==b.b;}
void checkIsolation(Model &a,Model &b,const Task&t,const Pair&p,const Pair&q){
    assert(a.base.u==b.base.u && a.base.W==b.base.W);
    for(size_t j=0;j<a.base.m.size();j++)
        for(int k=0;k<4;k++)assert(a.base.m[j].c[k]==b.base.m[j].c[k]);
    for(int g=0;g<7;g++)if(g!=t.g[FORK])assert(sameHead(a.h[g],b.h[g]));
    for(int i:{0,1})assert(p[i].ok && q[i].ok && p[i].x==t.target &&
        p[i].x==q[i].x && p[i].z==q[i].z);
}
// Inject only after a correct FORK. Test all eight fixed three-command suffixes.
// Reference values never enter step(). A changed x comes from the companion run.
bool downstream(Model&m,const Task&t,const Pair&p,bool flip,bool clearZ,bool swapX,bool swapZ){
    Pair u=p;
    for(int i:{0,1}){
        u[i].x=m.step(p[i].x,t.g[FORK],u[i].z);
        assert(u[i].x==t.out[i^flip]);
        if(clearZ)u[i].z={};
    }
    if(swapX)swap(u[0].x,u[1].x);
    if(swapZ)swap(u[0].z,u[1].z);
    for(int i:{0,1})for(int c=0;c<8;c++){
        auto a=u[i];
        int y=t.out[i^flip^swapX];
        for(int j=0;j<3;j++){
            int k=3+((c>>j)&1);
            a.x=m.step(a.x,t.g[k],a.z);
            y=t.rule[k][y];
            if(a.x!=y)return false;
        }
    }
    return true;
}
int main(int argc,char**argv){
    assert(argc==2);
    gate='K';setMode(-2);int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);
    ifstream ref(argv[1]);
    string line;getline(ref,line);
    map<pair<int,int>,int> saved;
    while(getline(ref,line)){
        replace(line.begin(),line.end(),',',' ');
        istringstream s(line);
        int seed,d;char prior;double all,F;
        s>>seed>>prior>>d>>all>>F;
        if(prior=='S'){assert(s && (F==0||F==1));saved[{seed,d}]=int(F);}
    }
    assert(saved.size()==640);
    cout<<"d n normal reversed joint R_only b_only preZ_swap preZ_clear postZ_clear postZ_swap postX_swap restored\n";
    for(int d:{0,1,2,4,8}){
        int normal=0,rev=0,joint=0,R=0,B=0,pre=0,erase=0,post=0,zswap=0,xswap=0,restore=0;
        for(int seed=70101;seed<70229;seed++){
            Task t(seed,d);
            mirror=0;auto a=initial(t).m;
            mirror=1;auto b=initial(t).m;
            auto p=pairAt(a,t,false),r=pairAt(b,t,false);
            checkIsolation(a,b,t,p,r);
            bool ok=readBoth(a,t,p),other=readBoth(b,t,r,true);
            assert(ok==saved.at(make_pair(seed,d)));
            normal+=ok;rev+=other;
            auto test=[&](Model &m,Pair u,bool flip){
                auto &h=m.h[t.g[FORK]];
                const auto src=h,donor=(flip?a:b).h[t.g[FORK]];
                array<bool,8> v{};
                h.R=donor.R;v[0]=readBoth(m,t,u,!flip);h=src;
                h.b=donor.b;v[1]=readBoth(m,t,u,!flip);h=src;
                swap(u[0].z,u[1].z);v[2]=readBoth(m,t,u,!flip);
                u[0].z=u[1].z=State{};v[3]=readBoth(m,t,u,flip);
                v[4]=downstream(m,t,p,flip,true,false,false);
                v[5]=downstream(m,t,p,flip,false,false,true);
                v[6]=downstream(m,t,p,flip,false,true,false);
                v[7]=readBoth(m,t,p,flip);
                return v;
            };
            if(ok&&other){
                joint++;
                auto v=test(a,p,false),w=test(b,r,true);
                int *cols[]={&R,&B,&pre,&erase,&post,&zswap,&xswap,&restore};
                for(int j=0;j<8;j++)*cols[j]+=v[j]&&w[j];
            }
        }
        cout<<d<<" 128 "<<normal<<' '<<rev<<' '<<joint<<' '<<R<<' '<<B<<' '<<pre<<' '<<erase<<' '<<post<<' '<<zswap<<' '<<xswap<<' '<<restore<<'\n';
    }
}
