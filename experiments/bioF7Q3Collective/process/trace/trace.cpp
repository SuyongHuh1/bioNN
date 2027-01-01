#include "world.hpp"
using Vec=array<float,48>;
using Scores=array<float,4>;
struct Head {array<Vec,4> R{}; Scores b{};};
struct Model{
    Analog base;
    array<Head,7> h{}; Head check{};
    int mode;
    float leak,alpha;
    Model(Analog &m,int mode,float leak,float alpha):base(m),mode(mode),leak(leak),alpha(alpha){}
    // mode 0 original, 1 current only, 2 current + charge, 3 history alone
    int step(int a,int g,Vec &z,int teacher=-1,bool cut=false){
        // Exploratory: infer CURRENT address from past charges before reading.
        // The check is trained for one fixed autonomous context, never uses a fault flag.
        if(mode==4 && inner_product(z.begin(),z.end(),z.begin(),0.f)>0){
            Scores q=check.b;
            for(int v=0;v<4;v++)q[v]+=inner_product(z.begin(),z.end(),check.R[v].begin(),0.f);
            int guess=max_element(q.begin(),q.end())-q.begin();
            if(teacher>=0){
                int rival=a?0:1;
                for(int v=0;v<4;v++)if(v!=a&&q[v]>q[rival])rival=v;
                if(q[a]-q[rival]<.75f){
                    float rate=.25f/(1+inner_product(z.begin(),z.end(),z.begin(),0.f));
                    for(int v:{a,rival}){
                        float eta=rate*(v==a?1:-1);
                        check.b[v]+=eta;
                        for(int d=0;d<48;d++)check.R[v][d]+=eta*z[d];
                    }
                }
            }else if(Net::gap(q.data(),guess)>.4f)a=guess;
        }
        int y=base.ask(a,g);
        if(!mode)return cut?0:y;
        Scores x=h[g].b;
        if(!cut)x[y]+=1;
        Vec f{};
        for(int d=0;d<48;d++){
            float u=cut?0:base.u[48*a+d];
            f[d]=(mode==3?0:u)+(mode>=2?alpha*z[d]:0);
            z[d]=leak*z[d]+u;
        }
        for(int v=0;v<4;v++)x[v]+=inner_product(f.begin(),f.end(),h[g].R[v].begin(),0.f);
        int out=max_element(x.begin(),x.end())-x.begin();
        if(teacher>=0){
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
    void prune(int seed,int loss,bool weak){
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
        auto w=[&](int i)->float&{return i%49==48?check.b[i/49]:check.R[i/49][i%49];};
        remove(196,[&](int i){return abs(w(i));},[&](int i){w(i)=0;});
        remove(7*196,[&](int i){return abs(val(i));},[&](int i){val(i)=0;});
    }
};
using Path4=array<int,4>;
void teach(Model &m,Path4 p){
    for(int rep=0;rep<40;rep++){
        Vec z{};
        for(int j=0;j<12;j++)m.step(p[j%4],6,z,p[(j+1)%4]);
    }
}
void eval(Model &m,Path4 p,int kind){
    int pair=1,clear=1;
    for(int j:{1,3}){
        Vec z{},zero{};
        int a=m.step(p[j],6,z);
        pair&=a==p[(j+1)%4]&&m.step(a,6,z)==p[(j+2)%4];
        clear&=a==p[(j+1)%4]&&m.step(a,6,zero)==p[(j+2)%4];
    }
    Vec z{};int a=p[0],four=1,clean=1;
    for(int j=0;j<12;j++){
        a=m.step(a,6,z);clean&=a==p[(j+1)%4];if(j==3)four=clean;
    }
    int recovered=0,immediate=0,lastonly=0,gap=0;
    for(int phase=0;phase<4;phase++)for(int off=0;off<4;off++){
        Vec zz{};int b=p[0];bool tail=true,first=false;
        for(int j=0;j<12;j++){
            if(j==4+phase&&off)b=(b+off)%4;
            b=m.step(b,6,zz,-1,j==4+phase&&!off);
            if(j==4+phase)first=b==p[(j+1)%4];
            if(j>=9)tail&=b==p[(j+1)%4];
        }
        if(off){recovered+=clean&&tail;immediate+=clean&&first;lastonly+=clean&&b==p[0];}
        else gap+=clean&&tail;
    }
    cout<<','<<pair<<','<<clear<<','<<four<<','<<clean<<','<<recovered<<','<<immediate<<','<<lastonly<<','<<gap;
}
Knob settings(){
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

return k;}
#ifndef LIB
int main(int argc,char**argv){
    int first=atoi(argv[1]),n=atoi(argv[2]),dev=atoi(argv[3]);
    cout<<"seed,kind,mode,leak,alpha,weak,loss,pair,clear,four,clean,recovered,immediate,lastonly,gap\n";
    for(int seed=first;seed<first+n;seed++)for(int kind:{0,1}){
        Analog base(seed,settings(),3);Path4 p{0,1,2,3};mt19937 rng(seed);shuffle(p.begin(),p.end(),rng);
        if(kind)p={p[0],p[1],p[0],p[2]};
        for(int rep=0;rep<16;rep++)for(int j=0;j<4;j++)base.see(p[j],6,p[(j+1)%4]);
        for(int j=0;j<5;j++)base.rest();
        for(int mode:{0,1,2,3,4})for(float leak:{0.f,.2f,.5f,.8f})for(float alpha:{.5f,1.f,2.f,4.f}){
            if(dev==2&&mode!=4)continue;
            if(mode<2&&(leak!=0||alpha!=1))continue;
            if(!dev&&mode>=2&&(leak!=.5f||alpha!=1))continue;
            Model m(base,mode,leak,alpha);if(mode)teach(m,p);
            for(int weak:{0,1})for(int loss:{0,10,25,50,75,90,100}){
                if(dev&&(loss||weak))continue;
                auto d=m;d.prune(seed,loss,weak);
                cout<<seed<<','<<kind<<','<<mode<<','<<leak<<','<<alpha<<','<<weak<<','<<loss;
                eval(d,p,kind);cout<<'\n';
            }
        }
    }
}
#endif
