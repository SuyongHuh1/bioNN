#define FOLLOW
#include "../world.hpp"
using Vec=array<float,48>;
using Scores=array<float,4>;
struct Head {array<Vec,4> R{}; Scores b{};};
char gate;
struct Model{
    Analog base;
    array<Head,7> h{}; Head check{};

    using State=array<float,48>;
    array<bool,48> dead{};
    char rule;
    float gain,threshold;
    Model(Analog &m,char type,int seed,float e,float p):base(m),rule(type),gain(e),threshold(p){}
    int train(int a,int g,State &z,int target,bool first){
        return step(a,g,z,target);
    }
    void removeRC(int seed,int loss){
        vector<int> ids(48);
        iota(ids.begin(),ids.end(),0);
        mt19937 r(seed+200000);
        shuffle(ids.begin(),ids.end(),r);
        for(int i=0;i<lround(loss*ids.size()/100.);i++)dead[ids[i]]=true;
    }
    int step(int a,int g,State &z,int teacher=-1,float strength=1){
        int y=base.ask(a,g);
        Scores x=h[g].b;x[y]+=strength;
        Vec f{},past=z;
        for(int d=0;d<48;d++){
            float u=strength*base.u[48*a+d];
            static const int sign[3][4]={{1,1,-1,-1},{1,-1,1,-1},{1,-1,-1,1}};
            int scale=gate=='O'?1:sign[gate=='B'?0:a/4][d%4];
            f[d]=scale*(u+z[d]);past[d]*=scale;
            z[d]=dead[d]?0:.5f*z[d]+u;
        }
        for(int v=0;v<4;v++)x[v]+=inner_product(f.begin(),f.end(),h[g].R[v].begin(),0.f);
        if(teacher<0 && rule!='H'){
            Scores memory{},votes{};
            for(int block=0;block<6;block++){
                Scores q{};
                for(int v=0;v<4;v++){
                    for(int d=8*block;d<8*block+8;d++)q[v]+=past[d]*h[g].R[v][d];
                    memory[v]+=q[v];
                }
                if(rule=='3'){
                    int v=max_element(q.begin(),q.end())-q.begin();
                    if(count(q.begin(),q.end(),q[v])==1)votes[v]++;
                }
            }
            bool boost=rule=='1';
            if(rule=='2'){
                Scores now=x;
                for(int v=0;v<4;v++)now[v]-=memory[v];
                sort(now.begin(),now.end());
                boost=now[3]-now[2]<=threshold;
            }
            if(rule=='3'){
                int v=max_element(memory.begin(),memory.end())-memory.begin();
                boost=votes[v]>=threshold && count(memory.begin(),memory.end(),memory[v])==1;
            }
            if(boost)for(int v=0;v<4;v++)x[v]+=(gain-1)*memory[v];
        }
        int out=max_element(x.begin(),x.end())-x.begin();
        if(teacher>=0){
            if(out==teacher)for(int d=0;d<48;d++)h[g].R[out][d]+=.0005f*past[d];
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

using Counts=array<int,4>;
using Limits=array<float,4>;
const int N[]={576,1344,84,1372};
struct Task{
 int seed,kind;
 vector<int> seq,labels,p;
 bitset<12> addr;
 bitset<7> sym;
 World w;
 Analog base;
 Task(int s,int k):seed(s),kind(k),w(s),base(s,settings(),3){
    if(kind==3){
        seq=w.events;
        int n=0;for(int i:seq){labels.push_back(w.T[i]);base.see(i/7,i%7,w.T[i]);if(++n%77==0)base.rest();}
        for(int j=0;j<20;j++)base.rest();
        addr.set();sym.set();
    }else{
        p={0,1,2,3};mt19937 r(seed);shuffle(p.begin(),p.end(),r);
        if(kind==1)p={p[0],p[1],p[0],p[2]};
        if(kind==2)p={p[0],p[3],p[1],p[0],p[3],p[2]};
        for(int a:p)addr[a]=1;
        sym[6]=1;
        for(int i=0;i<16*(int)p.size();i++)base.see(at(i),6,at(i+1));
        for(int i=0;i<5;i++)base.rest();
        for(int i=0;i<12;i++){seq.push_back(at(i)*7+6);labels.push_back(at(i+1));}
    }
 }
 int at(int i)const{return p[i%p.size()];}
 bool used(int k,int i)const{
    if(k==0)return addr[i/48];
    if(k==1)return sym[i/192];
    if(k==2)return addr[i/7]&&sym[i%7];
    return sym[i/196];
 }
};
struct Circuit{
 Model m;
 unsigned char count[4][1372]{};
 Circuit(Task &t):m(t.base,'H',t.seed,1,0){}
 float &aux(int i){
    auto &h=m.h[i/196];int v=i/49%4;
    return i%49==48?h.b[v]:h.R[v][i%49];
 }
 float size(int k,int i){
    if(k==0)return abs(m.base.u[i]);
    if(k==1)return abs(m.base.W[i]);
    if(k==3)return abs(aux(i));
    auto &q=m.base.m[i];int b=q.best();return b>=0&&q.c[b]>.2f?q.c[b]:0;
 }
 void erase(int k,int i){
    if(k==0)m.base.u[i]=0;
    if(k==1)m.base.W[i]=0;
    if(k==2)fill_n(m.base.m[i].c,4,0.f);
    if(k==3)aux(i)=0;
 }
 void hit(int k,int i){if(count[k][i]<4)count[k][i]++;}
 void learn(Task &t,int epochs){
    while(epochs--){
        State z{};
        for(int j=0;j<(int)t.seq.size();j++){
            int i=t.seq[j],a=i/7,g=i%7;
            auto past=z;
            int v=m.step(a,g,z,t.labels[j]);
            if(m.base.m[i].best()==v)hit(2,i);
            hit(3,(4*g+v)*49+48);
            for(int d=0;d<48;d++){
                float u=m.base.u[a*48+d];
                if(u>.2f){hit(0,a*48+d);hit(1,(4*g+v)*48+d);}
                if(u+past[d]>.2f)hit(3,(4*g+v)*49+d);
            }
        }
    }
 }
 void rest(Limits cut,bool protect){
    for(int k=0;k<4;k++)for(int i=0;i<N[k];i++){
        float v=size(k,i);
        if(v>0&&v<=cut[k]*(protect&&count[k][i]>=4?.5f:1.f))erase(k,i);
    }
    memset(count,0,sizeof(count));
 }
 Counts live(Task &t,bool used=false){
    Counts n{};for(int k=0;k<4;k++)for(int i=0;i<N[k];i++)
        if((!used||t.used(k,i))&&size(k,i)>0)n[k]++;
    return n;
 }
 void match(Task &t,Counts target,bool weak){
    for(int k=0;k<4;k++){
        vector<int> ids;
        for(int i=0;i<N[k];i++)if(size(k,i)>0)ids.push_back(i);
        mt19937 r(t.seed*103+N[k]);shuffle(ids.begin(),ids.end(),r);
        if(weak)stable_sort(ids.begin(),ids.end(),[&](int i,int j){return size(k,i)<size(k,j);});
        for(int j=0;j<(int)ids.size()-target[k];j++)erase(k,ids[j]);
    }
    assert(live(t)==target);
 }
 void eval(Task &t,string rule,int q){
    auto n=live(t),u=live(t,true);
    cout<<t.seed<<','<<t.kind<<','<<rule<<','<<q;
    for(auto v:{n,u})for(int x:v)cout<<','<<x;
    if(t.kind!=3){
        int a=t.at(0),pair=1,run=1,twelve=0;State z{};
        for(int j=0;j<120;j++){
            a=m.step(a,6,z);if(a!=t.at(j+1)){run=0;break;}
            if(j==11)twelve=1;
        }
        int h=t.p.size()/2;
        for(int i:{h-1,2*h-1}){
            a=t.at(i);z.fill(0);
            for(int j=1;j<=h;j++){a=m.step(a,6,z);pair&=a==t.at(i+j);}
        }
        cout<<','<<pair<<','<<twelve<<','<<run<<",0,0,0,0,0,0\n";
        return;
    }
    int ev=0,rel=0,fin=0,all=0,rare=0,hit=0;
    for(int i=0;i<28;i++){
        int votes=0;
        for(int j:{i,i+28,i+56}){
            State z{};int v=m.step(j/7,j%7,z);
            ev+=v==t.w.T[j];votes+=v==t.w.typ[j];
        }
        rel+=votes>=2;
    }
    auto walk=[&](auto &&rec,int c,int pred,int truth,State z,int depth,bool ok,bool ex)->void{
        for(int g=0;g<6;g++){
            auto x=z;int v=m.step(4*c+pred,g,x);
            int i=idx(c,truth,g),y=t.w.T[i];bool r=ex||y!=t.w.typ[i];
            if(depth==3){fin+=v==y;all+=ok&&v==y;rare+=r;hit+=r&&v==y;}
            else rec(rec,c,v,y,x,depth+1,ok&&v==y,r);
        }
    };
    for(int c=0;c<3;c++)for(int a=0;a<4;a++)walk(walk,c,a,a,State{},1,true,false);
    cout<<",0,0,0,"<<ev<<','<<rel<<','<<fin<<','<<all<<','<<hit<<','<<rare<<'\n';
 }
};
#ifndef FOLLOW
int main(int argc,char**argv){
 if(argc==1){
    vector<float> s[4];
    for(int seed=251;seed<=300;seed++)for(int k=0;k<4;k++){
        Task t(seed,k);Circuit h(t);h.learn(t,k==3?4:40);
        for(int j=0;j<4;j++)for(int i=0;i<N[j];i++)if(h.size(j,i)>0)s[j].push_back(h.size(j,i));
    }
    for(auto &v:s)sort(v.begin(),v.end());
    for(int p:{10,25,50,75,90}){
        cout<<p<<setprecision(10);
        for(auto &v:s)cout<<' '<<(v.empty()?0:v[(v.size()-1)*p/100]);
        cout<<'\n';
    }return 0;
 }
 map<int,Limits> cuts;int p;Limits cut;
 while(cin>>p>>cut[0]>>cut[1]>>cut[2]>>cut[3])cuts[p]=cut;
 assert(cuts.size()==5);
 cout<<"seed,kind,rule,q,U,W,C,R,usedU,usedW,usedC,usedR,pair,run12,run120,event,relation,final,exact,rareHit,rare\n";
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++)for(int k=0;k<4;k++){
    Task t(seed,k);int epochs=k==3?4:40;
    Circuit h(t);h.learn(t,epochs);h.eval(t,"H",0);
    for(auto [q,v]:cuts){
        for(string r:{"L","T"}){
            auto d=h;d.rest(v,r=="T");d.eval(t,r,q);
            for(bool weak:{false,true}){
                auto b=h;b.match(t,d.live(t),weak);b.eval(t,r+(weak?"G":"N"),q);
            }
        }
        Circuit b(t);for(int j=0;j<4;j++){b.learn(t,epochs/4);b.rest(v,true);}
        b.eval(t,"P",q);
    }
 }
 return 0;
}
#endif

using Bits=bitset<3376>;
const int offset[]={0,576,1920,2004};
struct Path{
 int c,g;array<int,6> p;
 int at(int i)const{return p[i%6];}
 int a(int i)const{return 4*c+at(i);}
 bool in(int k,int i)const{
    if(k==0)return i/192==c;
    if(k==1)return i/192==g;
    if(k==2)return i/28==c&&i%7==g;
    return i/196==g;
 }
};
struct NetRun:Circuit{
 char mode; Limits cuts;

 int context=-1,symbol=-1;
 unsigned char q[1372]{};
 Bits once,twice;
 float scale[1372]{};
 int perm[48];
 bool tagged(int i)const{
    return mode=='S'||mode=='T'||mode=='X'||(mode=='F'&&perm[i%49]<24);
 }
 void prepare(int g){
    int load[48]={};
    for(int i=0;i<1372;i++)if(i%49<48&&q[i]>=2)load[i%49]++;
    for(int i=196*g;i<196*g+196;i++)if(i%49<48){
        int d=i%49;
        scale[i]=(mode=='A'||mode=='T'||mode=='X')?4.f/(4+load[mode=='X'?perm[d]:d]):1.f;
    }
 }
 void finish(){
    for(int i=196*symbol;i<196*symbol+196;i++)if(i%49<48){
        if(aux(i)==0)q[i]=0;
        else if(twice[i])q[i]=min(3,q[i]+1);
        else if(q[i])--q[i];
    }
    once.reset();twice.reset();
 }
 Bits trained,freeSlot,startFree,seen;
 long long writes=0,deleted=0;
 NetRun(Task&t,char rule,Limits cut):Circuit(t),mode(rule),cuts(cut){
    iota(perm,perm+48,0);mt19937 r(t.seed+55921);shuffle(perm,perm+48,r);
 }
 void begin(){startFree=freeSlot;writes=deleted=0;}
 void mark(int k,int i){
    int j=offset[k]+i;
    trained[j]=1;freeSlot[j]=0;writes++;
 }
 void present(int a,int g,int y){
    auto &b=m.base;float *u=b.u.data()+a*48,*w=b.W.data()+g*192;
    int ix=a*7+g;float U[48],W[192],C[4];
    copy_n(u,48,U);copy_n(w,192,W);copy_n(b.m[ix].c,4,C);
    b.see(a,g,y);
    
    for(int i=0;i<48;i++)if(U[i]!=u[i])mark(0,48*a+i);
    for(int i=0;i<192;i++)if(W[i]!=w[i])mark(1,192*g+i);
    if(!equal(C,C+4,b.m[ix].c))mark(2,ix);
    seen[ix]=1;
 }
 void night(){
    auto &b=m.base;auto u=b.u,w=b.W;auto c=b.m;b.rest();
    
    for(int i=0;i<N[0];i++)if(u[i]!=b.u[i])mark(0,i);
    for(int i=0;i<N[1];i++)if(w[i]!=b.W[i])mark(1,i);
    for(int i=0;i<84;i++)if(!equal(c[i].c,c[i].c+4,b.m[i].c))mark(2,i);
 }
 void teach(int a,int g,int y,State &z){
    State past=z;auto h=m.h[g];int v=m.step(a,g,z,y);
    for(int j=0;j<4;j++){
        
        for(int d=0;d<48;d++){
            int i=(4*g+j)*49+d;
            float old=h.R[j][d], &x=m.h[g].R[j][d];
            if(old==x)continue;
            float rate=scale[i];
            if(q[i]&&tagged(i)&&abs(x)<abs(old))rate/=1+q[i];
            if(rate!=1)x=old+rate*(x-old);
            if(x!=old)mark(3,i);
        }
        if(h.b[j]!=m.h[g].b[j])mark(3,(4*g+j)*49+48);
    }
    int i=a*7+g;
    if(m.base.m[i].best()==v)hit(2,i);
    hit(3,(4*g+v)*49+48);
    for(int d=0;d<48;d++){
        float u=m.base.u[a*48+d];
        if(u>.2f){hit(0,a*48+d);hit(1,(4*g+v)*48+d);}
        if(u+past[d]>.2f)hit(3,(4*g+v)*49+d);
    }
 }
 void sleepLocal(){
    bool a[12]={},g[7]={};
    for(int i=0;i<84;i++)if(seen[i])a[i/7]=g[i%7]=true;
    if(mode!='H')for(int k=0;k<4;k++)for(int i=0;i<N[k];i++){
        if(k==2&&(i%7!=symbol||(context>=0&&i/28!=context)))continue;
        if(mode=='D'&&!(k==0?a[i/48]:k==1?g[i/192]:k==2?bool(seen[i]):g[i/196]))continue;
        float v=size(k,i);
        float threshold=cuts[k]*(count[k][i]?.5f:1.f);
        if(k==3&&i%49<48){
            if(count[k][i]&&v>0){twice[i]=twice[i]||once[i];once[i]=true;}
            if(tagged(i))threshold/=1+q[i];
        }
        if(v>0&&v<=threshold){
            if(k==3){once[i]=twice[i]=false;q[i]=0;}
            int j=offset[k]+i;
            if(trained[j])freeSlot[j]=1;
            trained[j]=0;erase(k,i);deleted++;
        }
    }
    memset(count,0,sizeof(count));
 }
 void trainPath(const Path &p){
    begin();context=p.c;symbol=p.g;prepare(symbol);
    for(int j=0;j<96;j++)present(p.a(j),p.g,p.at(j+1));
    for(int i=0;i<5;i++)night();
    for(int i=1;i<=40;i++){
        State z{};for(int j=0;j<12;j++)teach(p.a(j),p.g,p.at(j+1),z);
        if(i%10==0)sleepLocal();
    }
 }
 bool walk(const Path &p,int start,int length){
    State z{};int b=p.at(start);
    for(int j=start;j<start+length;j++){
        b=m.step(4*p.c+b,p.g,z);
        if(b!=p.at(j+1))return false;
    }
    return true;
 }
};
void paths(int seed,Task&t,Limits cut,string modes){
    mt19937 rng(seed+4311);vector<int> codes(21);iota(codes.begin(),codes.end(),0);shuffle(codes.begin(),codes.end(),rng);
    array<int,4> a{0,1,2,3};vector<array<int,4>> perm;
    do{perm.push_back(a);}while(next_permutation(a.begin(),a.end()));
    shuffle(perm.begin(),perm.end(),rng);
    vector<Path> tasks;
    for(int i=0;i<21;i++){
        auto x=perm[i];tasks.push_back({codes[i]/7,codes[i]%7,{x[0],x[3],x[1],x[0],x[3],x[2]}});
    }
    vector<int> index(21);iota(index.begin(),index.end(),0);shuffle(index.begin(),index.end(),rng);
    vector<int> lead;for(int i=0;i<21;i++)lead.push_back(i/2);
    shuffle(lead.begin(),lead.end(),rng);
    for(char mode:modes)for(int arm=0;arm<3;arm++){
        gate=mode=='O'?'O':'K';NetRun b(t,mode,cut);
        int first=0,last=0,final=0,pairs=0,freq=0,mid=arm==2?0:(1<<index[20]);
        long long writes=0,deleted=0,reused=0;
        int visits[21]={};
        auto present=[&](int i,bool end){
            auto &p=tasks[i];b.trainPath(p);b.finish();
            writes+=b.writes;deleted+=b.deleted;
            for(int j=p.g*196;j<(p.g+1)*196;j++)if(b.startFree[2004+j]&&b.aux(j)!=0)reused++;
            bool ok=b.walk(p,0,120);
            if(!visits[i]++)first|=int(ok)<<i;
            if(end)last|=int(ok)<<i;
        };
        if(arm!=2)for(int j:lead)present(index[j==10?20:10*arm+j],false);
        for(int i=0;i<21;i++)present(i,true);
        for(int i=0;i<21;i++){
            if(visits[i]==3)freq|=1<<i;
            final|=int(b.walk(tasks[i],0,120))<<i;
            pairs+=b.walk(tasks[i],2,3)&&b.walk(tasks[i],5,3);
        }
        int stable=0,active=0;
        for(int i=0;i<1372;i++)if(i%49!=48){stable+=b.q[i]>=2;active+=b.aux(i)!=0;}
        cout<<seed<<','<<mode<<','<<arm<<','<<freq<<','<<mid<<','<<first<<','<<last<<','<<final<<','<<pairs<<','<<stable<<','<<active<<','<<reused<<','<<writes<<','<<deleted<<'\n';
    }
}
void mixture(int seed,Task&t,Limits cut,string modes){
    World w(seed);mt19937 rng(seed+1004);vector<int> order{0,1,2,3,4,5,6};shuffle(order.begin(),order.end(),rng);
    for(char mode:modes){
        gate=mode=='O'?'O':'K';NetRun b(t,mode,cut);int n=0;
        for(int s=0;s<7;s++){
            b.begin();int g=order[s];b.symbol=g;b.prepare(g);
            for(int i:w.events)if(i%7==g){b.present(i/7,g,w.T[i]);if(++n%77==0)b.night();}
            if(s==6)for(int j=0;j<20;j++)b.night();
            for(int e=0;e<4;e++){
                State z{};for(int i:w.events)if(i%7==g)b.teach(i/7,g,w.T[i],z);
                b.sleepLocal();
            }
            b.finish();int ev=0,rel=0,now=0,fin=0,rare=0,rhit=0,exact=0;
            for(int j=0;j<=s;j++)for(int a=0;a<4;a++){
                int votes=0;
                for(int c=0;c<3;c++){
                    int i=idx(c,a,order[j]);State z{};int pred=b.m.step(i/7,i%7,z);
                    ev+=pred==w.T[i];now+=j==s&&pred==w.T[i];votes+=pred==w.typ[i];
                }
                rel+=votes>=2;
            }
            if(s==6)for(int c=0;c<3;c++)for(int a=0;a<4;a++)for(int q=0;q<216;q++){
                State z{};int x=a,y=a;bool ok=true,r=false;
                for(int j=0,h=q;j<3;j++,h/=6){
                    int i=idx(c,y,h%6);r|=w.T[i]!=w.typ[i];y=w.T[i];
                    x=b.m.step(c*4+x,h%6,z);ok&=x==y;
                }
                exact+=ok;fin+=x==y;rare+=r;rhit+=r&&x==y;
            }
            cout<<seed<<','<<mode<<','<<s+1<<','<<g<<','<<ev<<','<<rel<<','<<now<<','<<fin<<','<<exact<<','<<rare<<','<<rhit<<','<<b.writes<<','<<b.deleted<<'\n';
        }
        assert(n==616);
    }
}
int main(int argc,char**argv){
 int q=0;Limits cut{};while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==5);
 bool mix=string(argv[3])=="mix";
 cout<<(mix?"seed,mode,step,g,event,relation,new,final,exact,rare,rhit,writes,deleted":"seed,mode,arm,freq3,mid,first,last,final,pairs,stable,activeR,reused,writes,deleted")<<'\n';
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
    Task t(seed,0);t.base=Analog(seed,settings(),3);
    (mix?mixture:paths)(seed,t,cut,argv[4]);
 }
}
