#include "../world.hpp"
using Vec=array<float,48>;
using Scores=array<float,4>;
struct Head {array<Vec,4> R{}; Scores b{};};
struct Model{
    Analog base;
    array<Head,7> h{}; Head check{};

    using State=array<float,48>;
    array<bool,48> dead{};
    float eta,prob;
    mt19937 rng;
    Model(Analog &m,char type,int seed,float e,float p):base(m),
        eta(type=='B'||type=='D'?e:0),prob(type=='C'||type=='D'?p:0),rng(seed+31337){}
    int train(int a,int g,State &z,int target,bool first){
        if(!first && prob && uniform_real_distribution<float>(0,1)(rng)<prob)
            a=4*(a/4)+(a+uniform_int_distribution<int>(1,3)(rng))%4;
        return step(a,g,z,target);
    }
    void removeRC(int seed,int loss){
        vector<int> ids(48);
        iota(ids.begin(),ids.end(),0);
        mt19937 r(seed+200000);
        shuffle(ids.begin(),ids.end(),r);
        for(int i=0;i<lround(loss*ids.size()/100.);i++)dead[ids[i]]=true;
    }
    int step(int a,int g,State &z,int teacher=-1){
        int y=base.ask(a,g);
        Scores x=h[g].b;x[y]+=1;
        Vec f{},past=z;
        for(int d=0;d<48;d++){
            float u=base.u[48*a+d];
            f[d]=u+z[d];
            z[d]=dead[d]?0:.5f*z[d]+u;
        }
        for(int v=0;v<4;v++)x[v]+=inner_product(f.begin(),f.end(),h[g].R[v].begin(),0.f);
        int out=max_element(x.begin(),x.end())-x.begin();
        if(teacher>=0){
            if(eta){
                for(auto &row:h[g].R)for(float &w:row)w*=.999f;
                if(out==teacher)for(int d=0;d<48;d++)h[g].R[out][d]+=eta*past[d];
            }
            int o=teacher?0:1;
            for(int v=0;v<4;v++)if(v!=teacher&&x[v]>x[o])o=v;
            if(x[teacher]-x[o]<.75f){
                float rate=.1f/(1+inner_product(f.begin(),f.end(),f.begin(),0.f));
                for(int v:{teacher,o}){
                    float eta=rate*(v==teacher?1:-1);
                    h[g].b[v]+=eta;
                    for(int d=0;d<48;d++)h[g].R[v][d]+=eta*f[d];
                }
            }
        }
        return out;
    }
    void prune(int seed,int loss,int weak){if(weak==2){removeRC(seed,loss);return;}
        auto remove=[&](int n,auto size,auto zero){
            vector<int> a;
            for(int i=0;i<n;i++)if(size(i)>0)a.push_back(i);
            mt19937 rng(seed*103+n);shuffle(a.begin(),a.end(),rng);
            if(weak)stable_sort(a.begin(),a.end(),[&](int i,int j){return size(i)<size(j);});
            a.resize(lround(a.size()*loss/100.));
            for(int i:a)zero(i);
        };
        remove(84,[&](int i){auto &q=base.m[i];int b=q.best();return b>=0&&q.c[b]>.2f?q.c[b]:0.f;},[&](int i){fill_n(base.m[i].c,4,0.f);});
        for(auto *v:{&base.u,&base.W})remove(v->size(),[&](int i){return abs((*v)[i]);},[&](int i){(*v)[i]=0;});
        auto val=[&](int i)->float&{int d=i%49;auto &r=h[i/196];int v=i/49%4;return d==48?r.b[v]:r.R[v][d];};
        remove(7*196,[&](int i){return abs(val(i));},[&](int i){val(i)=0;});
    }
};
Knob settings(){
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

return k;}

using State=Model::State;
