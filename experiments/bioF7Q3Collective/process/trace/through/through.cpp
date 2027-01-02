// Task and interventions only. Both headers come unchanged from ../local/build.py.
char arm='L';
#include "contacts_model.hpp"
#include "task.hpp"
void monitor(const Vec&){}
void measureBase(Model&,const Task&,int){}
void invariant(const Model&a,const Model&b,int g){
    assert(a.base.u==b.base.u && a.base.W==b.base.W);
    for(int v=0;v<7;v++)if(v!=g)assert(a.h[v].R==b.h[v].R&&a.h[v].b==b.h[v].b);
    for(int j=0;j<84;j++)assert(equal(a.base.m[j].c,a.base.m[j].c+4,b.base.m[j].c));
}
void same(const Pair&a,const Pair&b){
    for(int i:{0,1})assert(a[i].x==b[i].x && a[i].ok==b[i].ok && a[i].z==b[i].z);
}
// M takes any symbol to the hub. The two histories have the same transition histogram.
Task setup(int seed,string a,string b,int d){
    Task t(seed,0);
    t.target=t.sym[0]=t.sym[3];
    vector<array<int,3>> hist[2];
    for(int i:{0,1}){
        auto &ops=t.moves[i];ops.clear();
        for(char c:(i?b:a)){ops.push_back(c-'A');ops.push_back(MERGE);}
        for(int k=0;k<=d;k++)ops.push_back(MERGE);
        auto& path=t.truth[i];path={t.target};
        for(int g:ops){
            int x=path.back(), y=t.rule[g][x];
            hist[i].push_back({x,g,y});path.push_back(y);
        }
        assert(hist[i].back()==(array<int,3>{t.target,MERGE,t.target}));
        sort(hist[i].begin(),hist[i].end());
    }
    assert(hist[0]==hist[1]); return t;
}
Task reversed(Task t){
    swap(t.moves[0],t.moves[1]); swap(t.truth[0],t.truth[1]); return t;
}
// Confirm the penultimate input, the common response and the complete online trajectory.
Pair observed(Model&m,const Task&t){
    auto p=pairAt(m,t,false);
    for(int i:{0,1}){
        State z{};int x=t.target;
        for(size_t j=0;j<t.moves[i].size();j++){
            if(j+1==t.moves[i].size())p[i].ok&=x==t.target;
            x=m.step(x,t.g[t.moves[i][j]],z);
        }
        assert(p[i].x==x&&p[i].z==z);
        p[i].ok&=x==t.target;
    }
    return p;
}
bool test(Model&m,const Task&t,const Pair&p,int op,int y0,int y1,char how='N'){
    return probe(m,t,p,0,op,y0,how).all()&&probe(m,t,p,1,op,y1,how).all();
}
bool Ftest(Model&m,const Task&t,const Pair&p,int flip,char h='N'){
    return test(m,t,p,FORK,t.out[flip],t.out[1-flip],h);
}
struct Trial{
    bool common=true,read=true,swapRead=true,zeroRead=true,restore=true,old=true;
    bool learn=true,swapLearn=true,zeroLearn=true,keep=true,single=true,hit=true,hold=true;
    bool genF=true,genG=true;
    double dz=0,errZ=0,update=0,errUpdate=0,self=0,cross=0,pred=0,errGain=0;
    bool reading()const{return common&&read&&swapRead&&zeroRead&&restore;}
    bool writing()const{return common&&old&&learn&&swapLearn&&zeroLearn&&keep;}
    bool joint()const{return reading()&&writing();}
};
void first(const Model&source,const Task&t,const Pair&p,int d,bool strong,Trial&r){
    int g=t.g[CHANGE],y=t.out[3],old=t.out[2],s=t.target;
    assert(source.h[g].R==Head{}.R && source.h[g].b==Head{}.b);
    Model a=source,b=source;
    assert(a.base.ask(s,g)==old);
    State z=p[0].z,w=p[1].z;
    auto fa=feature(a,s,z),fb=feature(b,s,w);
    r.dz=distanceZ(z,w); r.pred=r.dz*r.dz/32;
    auto &u=a.base.u;
    double k=ldexp(3./8,-d-(strong?2:0));
    for(int j=0;j<DIM;j++){
        double exp=k*(u[DIM*t.sym[2]+j]-u[DIM*t.sym[1]+j]);
        r.errZ=max(r.errZ,abs((double(z[j])-w[j])-exp));
    }
    a.step(s,g,z,y);b.step(s,g,w,y);
    for(int v=0;v<4;v++)for(int j=0;j<DIM;j++){
        double got=double(a.h[g].R[v][j])-b.h[g].R[v][j];
        double exp=((v==y)-(v==old))*(double(fa[j])-fb[j])/32;
        r.errUpdate=max(r.errUpdate,abs(got-exp));
        r.update+=got*got;
    }
    r.update=sqrt(r.update);
    for(int i:{0,1}){
        Model &m=i?b:a;
        r.self+=(gap(m,t,CHANGE,y,old,p[i].z)+1)/2;
        r.cross+=(gap(m,t,CHANGE,y,old,p[1-i].z)+1)/2;
    }
    r.errGain=abs(r.self-r.cross-r.pred);
}
// Cached arrivals are actual predictions. No G write affects upstream dynamics.
void pairRun(int seed,string key,string aa,string bb,int d){
    Task t=setup(seed,aa,bb,d);
    bool strong=aa.size()==4;
    auto ta=aa,tb=bb;ta[0]=tb[0]='B';
    Task holdout=strong?setup(seed,ta,tb,d):t;
    Trial r;
    Run base=initial(t),opposite=initial(reversed(t));
    invariant(base.m,opposite.m,t.g[FORK]);
    auto p=observed(base.m,t);
    same(p,observed(opposite.m,t));
    r.common=p[0].ok&&p[1].ok;
    if(r.common)first(base.m,t,p,d,strong,r);
    for(int flip:{0,1}){
        Model &m=flip?opposite.m:base.m;
        r.read&=Ftest(m,t,p,flip);
        r.swapRead&=Ftest(m,t,p,1-flip,'X');
        r.zeroRead&=!Ftest(m,t,p,flip,'Z');
        r.restore&=Ftest(m,t,observed(m,t),flip);
        r.old&=test(m,t,p,CHANGE,t.out[2],t.out[2]);
        if(strong)r.genF&=Ftest(m,holdout,observed(m,holdout),flip);
    }
    // Same new/old pulse sequence in both assignments. Only the associated trace changes.
    int g=t.g[CHANGE];
    for(int side:{0,1}){
        mt19937 gen(seed+7901);
        auto normal=base.m,ex=base.m,clear=base.m,one=base.m;
        for(int n=0;n<640;n++){
            int first=gen()%2;
            for(int j:{0,1}){
                bool fresh=(j!=first);
                int i=fresh?side:1-side,o=t.out[2+fresh];
                State z=p[i].z,w=p[1-i].z,q{};
                normal.step(p[i].x,g,z,o);ex.step(p[i].x,g,w,o);clear.step(p[i].x,g,q,o);
                if(fresh&&n<6){State v=p[i].z;one.step(p[i].x,g,v,o);}
            }
        }
        int y0=t.out[3-side],y1=t.out[2+side];
        auto check=[&](Model &m){
            invariant(m,base.m,g);
            auto again=observed(m,t);same(p,again);
            r.keep&=Ftest(m,t,again,0);
            return again;
        };
        bool got=test(normal,t,check(normal),CHANGE,y0,y1); r.learn&=got;
        r.swapLearn&=test(ex,t,check(ex),CHANGE,y1,y0);
        r.zeroLearn&=!test(clear,t,check(clear),CHANGE,y0,y1);
        auto after=observed(one,t);same(after,p);invariant(one,base.m,g);
        r.hit&=probe(one,t,after,side,CHANGE,t.out[3],'N').all();
        r.hold&=probe(one,t,after,1-side,CHANGE,t.out[2],'N').all();
        r.single&=test(one,t,after,CHANGE,y0,y1)&&Ftest(one,t,after,0);
        if(strong)r.genG&=test(normal,holdout,observed(normal,holdout),CHANGE,y0,y1);
        // F does not participate upstream or in G. Recheck the opposite F map with the learned G.
        normal.h[t.g[FORK]]=opposite.m.h[t.g[FORK]];
        r.keep&=Ftest(normal,t,observed(normal,t),1);
        assert(test(normal,t,observed(normal,t),CHANGE,y0,y1)==got);
    }
    cout<<arm<<','<<key<<','<<seed;
    for(bool v:{r.common,r.read,r.swapRead,r.zeroRead,r.restore,r.old,r.learn,r.swapLearn,
               r.zeroLearn,r.keep,r.reading(),r.writing(),r.joint(),r.single,r.hit,r.hold})cout<<','<<v;
    cout<<','<<(strong?int(r.genF):-1)<<','<<(strong?int(r.genG):-1);
    for(double v:{r.dz,r.errZ,r.update,r.errUpdate,r.self,r.cross,r.pred,r.errGain})cout<<','<<v;
    cout<<'\n';
}

// Three histories, same L. A or B followed by A or B, then M, then the common M.
// The extra history changes only the schedule and the evaluation harness.
using Words=array<string,3>;
Arrived triPath(Model&m,const Task&t,string word,bool study){
    Arrived p{t.target,{},true};
    for(int j:{word[0]-'A',word[1]-'A',int(MERGE),int(MERGE)}){
        int y=m.step(p.x,t.g[j],p.z);
        p.ok&=y==t.rule[j][p.x];
        p.x=study?t.rule[j][p.x]:y;
    }
    return p;
}
void triple(int seed,string omit,Words words,int target,int polarity){
    Task t(seed,0);t.target=t.sym[3];
    Analog a(seed,settings(),3);Run r(a,seed);
    mt19937 mix(seed+30221);
    vector<array<int,3>> ops;
    for(int j=0;j<5;j++)for(int x=0;x<4;x++)ops.push_back({x,t.g[j],t.rule[j][x]});
    auto b=ops;
    for(int i:{0,1})b.push_back({t.target,t.g[FORK],t.out[i]});
    b.push_back({t.target,t.g[CHANGE],t.out[2]});
    for(int rep=0;rep<6;rep++){
        shuffle(b.begin(),b.end(),mix);
        for(auto [x,g,y]:b)r.m.base.see(x,g,y);
    }
    r.rest();auto label=[&](int i){return int(i==target)^polarity;};
    array<int,48> order;
    for(int ep=1;ep<=40;ep++){
        for(int v=0;v<2;v++){
            shuffle(ops.begin(),ops.end(),mix);
            for(auto [x,g,y]:ops){State z{};r.teach(x,g,y,z);}
        }
        for(int j=0;j<48;j++)order[j]=j%3;
        shuffle(order.begin(),order.end(),mix);
        for(int i:order){
            auto p=triPath(r.m,t,words[i],true);
            r.teach(p.x,t.g[FORK],t.out[label(i)],p.z);
        }
        if(ep%10==0)r.prune(0,0);
    }
    bool common=true,f=true,g=true,bf=true,bg=true,old=true;
    array<Arrived,3> p;
    for(int i=0;i<3;i++){
        p[i]=triPath(r.m,t,words[i],false);
        common&=p[i].ok && p[i].x==t.target;
        old&=probe(r.m,t,Pair{p[i],p[i]},0,CHANGE,t.out[2],'N').all();
    }
    // Verify the middle point against the affine interpolation of the extremes.
    auto pos=[](string w){return int(w[0]=='B')+2*int(w[1]=='B');};
    double alpha=double(pos(words[1])-pos(words[0]))/(pos(words[2])-pos(words[0])),err=0;
    for(int j=0;j<DIM;j++)err=max(err,abs(p[1].z[j]-(1-alpha)*p[0].z[j]-alpha*p[2].z[j]));
    auto post=r.m;
    mt19937 randG(seed+7901);
    for(int round=0;round<640;round++){
        array<int,3> ix{0,1,2};shuffle(ix.begin(),ix.end(),randG);
        for(int i:ix){auto q=p[i].z;post.step(p[i].x,t.g[CHANGE],q,t.out[2+label(i)]);}
    }
    invariant(post,r.m,t.g[CHANGE]);
    for(int i=0;i<3;i++){
        auto q=triPath(post,t,words[i],false);
        assert(q.z==p[i].z&&q.x==p[i].x);
        Pair h{q,q};
        auto fr=probe(post,t,h,0,FORK,t.out[label(i)],'N');
        auto gr=probe(post,t,h,0,CHANGE,t.out[2+label(i)],'N');
        f&=fr.all();g&=gr.all();bf&=fr.branch;bg&=gr.branch;
    }
    cerr<<seed<<','<<omit<<','<<words[target]<<','<<target<<','<<polarity<<','<<common
        <<','<<old<<','<<bf<<','<<bg<<','<<f<<','<<g<<','<<(f&&g&&old&&common)<<','<<err<<'\n';
}
int main(int argc,char**argv){
    assert(argc==3);
    gate='K';setMode(-2);int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);
    cout<<setprecision(13);cerr<<setprecision(13);
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        for(char c:{'L','F'}){
            arm=c;
            for(int d:{0,1,2,4,8})if(c=='L'||!d)pairRun(seed,"d"+to_string(d),"AB","BA",d);
            pairRun(seed,"tailA","AABA","ABAA",0);
            pairRun(seed,"tailB","AABB","ABAB",0);
        }
        arm='L';
        vector<string> all={"AA","BA","AB","BB"};
        for(string omit:all){
            Words w;int j=0;
            for(auto s:all)if(s!=omit)w[j++]=s;
            for(int k=0;k<3;k++)for(int pol:{0,1})triple(seed,"no"+omit,w,k,pol);
        }
    }
}
