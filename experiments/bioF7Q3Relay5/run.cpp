#include "build/tasks.hpp"
double ad(const State&s){return accumulate(s.adapt.begin()+384,s.adapt.begin()+480,0.)/96;}
double start=0,ticks=0,sp=0,teach=0;
#include "learn.hpp"
bool out(int i){return i>=384&&i<480;}
char judge(int *p,int y){return p[y]>p[1-y]?'1':p[y]<p[1-y]?'0':p[y]?'t':'s';}
void check(Circuit&c){
    for(bool train:{false,true}){
        State u=c.initial;vector<int> f;
        for(int a=0;a<4;a++){
            int j=384;float x=a==0?0:a==1?.3f:a==2?-1.151f:2.f;
            bool fire=a==1||a==3;
            u.adapt[j]=x;u.v[j]=fire?10:-10;
            c.step(u,0,train,f);
            assert((find(f.begin(),f.end(),j)!=f.end())==fire);
            double expect=min(2.,max(-1.151,x-.02848*.004726)+(fire?.02848:0));
            assert(abs(expect-u.adapt[j])<3e-7);
        }
    }
}
struct Probe:Passive{
    double e[96][10]={},m[2]={-100,-100},sum[2]={},err=0;
    int best[2]={},t=0,mode=0;
    void input(int i,float& x,float& h){
        if(!out(i))return;
        int j=i-384;
        if(mode==0){e[j][t]=x;sum[j/48]+=x;}
        if(mode==5)h=0;
        if(mode==6)x*=1.1f;
        if(mode>=7)x=e[j][t];
    }
    void before(int i,float,float,float,float v,float lim,float){
        if(mode||!out(i))return;
        int k=(i-384)/48;
        if(v-lim>m[k]){m[k]=v-lim;best[k]=i-384;}
    }
    double sd(int k){
        double a=0,b=0,n=0;
        for(int i=0;i<10;i++){double x=e[best[k]][i];a+=i*x;b+=i*i*x;n+=x;}
        return n?sqrt(max(0.,b/n-pow(a/n,2))):-1;
    }
    void change(int k){
        mode=k;
        if(k<8)return;
        for(auto &v:e){
            double z=accumulate(v,v+10,0.);
            if(k==10)reverse(v,v+10);
            else{
                int b=k==8?4:max_element(v,v+10)-v;
                fill_n(v,10,0.);
                if(k==11)fill_n(v,10,float(z/10));else v[b]=float(z);
            }
            if(z)err=max(err,abs(accumulate(v,v+10,0.)/z-1));
        }
    }
};
int main(int argc,char**argv)try{
    int seed=stoi(argv[1]);Circuit c(seed);c.rho=.5;check(c);
    auto w=pairs(argv[2],false);State s=c.initial;
    learn(c,s,seed,18,w);
    cout<<setprecision(12)<<"A "<<seed<<" "<<ticks<<" "<<sp<<" "<<teach<<" "<<start<<" "<<ad(s)<<endl;
    vector<int> f;mt19937 gen(seed+991);
    for(int r=0;r<5;r++)for(int b=0;b<4;b++){
        unsigned noise=gen();
        for(int a=0;a<4;a++){
            auto &ep=w[4*a+b];int y=ep.channels[2]-8;
            State u=s;u.rng.seed(noise);
            for(int t=-50;t<23;t++)c.step(u,t<0?0:signal(ep,t,18,false),false,f);
            Probe base;string ans;double err=0;
            for(int k=0;k<12;k++){
                State v=u;Probe p=base;p.change(k);
                if(k>=1&&k<=4)for(int i=384;i<480;i++)v.adapt[i]=k==4?0:v.adapt[i]-(k==1?.05f:k==2?.15f:.30f);
                int count[2]={};
                for(p.t=0;p.t<10;p.t++){
                    c.step(v,0,false,f,p);
                    for(int i:f)if(out(i))count[i/48-8]++;
                }
                if(k==0)base=p;
                ans+=judge(count,y);err=max(err,p.err);
            }
            cout<<"T "<<seed<<" "<<ans<<" "<<base.m[y]<<" "<<base.m[1-y]<<" "<<base.sum[y]<<" "<<base.sum[1-y]<<" "<<base.sd(y)<<" "<<base.sd(1-y)<<" "<<err<<"\n";
        }
    }
    for(int fixed:{0,1}){
        State u=s;u.rng.seed(seed+991);mt19937 g(seed+1414);
        vector<int> ids(16);iota(ids.begin(),ids.end(),0);
        for(int block=0;block<4;block++){
            string ans;int outside=0,inside=0;
            for(int r=0;r<10;r++){
                shuffle(ids.begin(),ids.end(),g);
                for(int id:ids){
                    int ct[2]={};auto &ep=w[id];
                    for(int t=0;t<100;t++){
                        if(fixed)for(int j=384;j<480;j++)u.adapt[j]=s.adapt[j]+.02848f*.004726f;
                        c.step(u,signal(ep,t,18,false),false,f);
                        for(int i:f)if(out(i)){
                            if(t>=23&&t<33){ct[i/48-8]++;inside++;}else outside++;
                        }
                    }
                    ans+=judge(ct,ep.channels[2]-8);
                }
            }
            cout<<"L "<<seed<<" "<<fixed<<" "<<block<<" "<<ans<<" "<<outside<<" "<<inside<<" "<<(fixed?ad(s):ad(u))<<"\n";
        }
    }
}catch(Burst&){cerr<<"burst "<<argv[1]<<endl;return 2;}
