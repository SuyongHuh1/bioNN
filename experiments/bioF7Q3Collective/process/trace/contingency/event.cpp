// Evaluation and stimulus schedules only. Uses unchanged Modes and Through.
constexpr int ds[]={0,1,2,4,3,7,8,9};
constexpr int ND=8;
using Grid=array<array<Pair,3>,ND>;
using Duo=array<Model,2>;
const char* names[]={"flip","set0","set1","stay"};
char circuit;
int answer(int h,int role,int kind){
    if(role!=2 || kind==3)return h;
    return kind==0?1-h:kind-1;
}
int event(int role,int w){return role==0?0:1+((role-1)^w);}

struct Paths{
    vector<array<Task,3>> lib;
    vector<Task> neutral;
    Paths(int seed){
        for(int d:ds){
            lib.push_back({setup(seed,"AB","BA",d+2),
                           setup(seed,"ABA","BAA",d),
                           setup(seed,"ABB","BAB",d)});
            auto& row=lib.back();
            for(int j=0;j<3;j++)for(int h:{0,1}){
                auto&ops=row[j].moves[h];
                assert(ops.size()==size_t(7+d)&&ops[4]==(j?j-1:int(MERGE)));
                assert(row[j].truth[h][4]==row[j].target);
                assert(row[j].truth[h][6]==row[j].target);
            }
            if(neutral.size()<4)neutral.push_back(row[0]);
        }
    }
    Grid get(Model&m){
        Grid v{};
        for(int k=0;k<ND;k++)for(int j=0;j<3;j++)v[k][j]=observed(m,lib[k][j]);
        return v;
    }
};
// Endogenous F followed by two ordinary M calls. Substitute only its emitted
// symbol in a counterfactual evaluation, never during normal study or test.
Arrived through(Model&m,const Task&t,Arrived p,int fixed=-1){
    int out=m.step(p.x,t.g[FORK],p.z);
    p.x=fixed==-1?out:fixed;
    for(int j=0;j<2;j++){
        p.x=m.step(p.x,t.g[MERGE],p.z);
        p.ok&=p.x==t.target;
    }
    return p;
}
void trainG(Model&m,const Task&t,const Grid&v,bool via){
    mt19937 gen(t.seed+7901);
    vector<pair<int,int>> order;
    for(int k=0;k<4;k++)for(int h:{0,1})for(int rep=0;rep<160;rep++)order.emplace_back(k,h);
    shuffle(order.begin(),order.end(),gen);
    for(auto [k,h]:order){
        Arrived a=v[k][0][h];
        if(via)a=through(m,t,a);
        m.step(a.x,t.g[CHANGE],a.z,t.out[2+h]);
    }
}
void trainF(Duo& worlds,const Grid&grid,const Task&t,int kind,int phase,bool shuffled){
    mt19937 gen(t.seed+202001+phase*1009),noise(t.seed+9121);
    array<int,160> mask{};fill_n(mask.begin(),80,1);shuffle(mask.begin(),mask.end(),noise);
    array<int,24> order{};iota(order.begin(),order.end(),0);
    for(int round=0;round<160;round++){
        shuffle(order.begin(),order.end(),gen);
        for(int index:order){
            int h=index%2,r=(index/2)%3,k=index/6;
            int y=t.out[answer(h,r,kind)]; // the same observed outcome in both worlds
            for(int start:{0,1}){
                int w=start^(phase==2);
                int e=event(r,shuffled?mask[round]:w);
                Arrived a=grid[k][e][h];
                worlds[start].step(a.x,t.g[FORK],a.z,y);
            }
        }
    }
}
int symbol(Model&m,const Task&t,Arrived p){
    return m.step(p.x,t.g[FORK],p.z);
}
bool readOne(Model&m,const Task&t,const Arrived &p,int op,int y){
    return probe(m,t,Pair{p,p},0,op,y,'N').all();
}
// Same first observation on two fresh G heads. Both copies have a
// base answer out[2], zero G correction and no event-specific training.
double writeDifference(const Model&blank,const Task&t,Arrived a,Arrived b){
    int g=t.g[CHANGE];
    Model x=blank,y=blank;
    assert(a.x==t.target && a.x==b.x && x.base.ask(a.x,g)==t.out[2]);
    assert(x.h[g].R==Head{}.R&&x.h[g].b==Head{}.b);
    double want=sqrt(2.)*distanceZ(a.z,b.z)/32.;
    x.step(a.x,g,a.z,t.out[3]);
    y.step(b.x,g,b.z,t.out[3]);
    double got=0;
    for(int k=0;k<4;k++)for(int j=0;j<DIM;j++){
        double diff=double(x.h[g].R[k][j])-y.h[g].R[k][j];
        got+=diff*diff;
    }
    assert(abs(sqrt(got)-want)<2.e-7);
    return sqrt(got);
}
struct Result{
    int path=0,n=0,keep=0,change=0,branch=0,direct=0,mediated=0,swapped=0;
    int outputDifferent=0,postDifferent=0,writeDifferent=0;
    double maxUpdate=0,delta=0,contrast=0;
    void emit(int seed,int kind,int start,int phase,int d,bool bad)const{
        cout<<"trial,"<<circuit<<','<<seed<<','<<names[kind]<<','<<start<<','<<phase<<','<<d;
        for(int v:{path,n,keep,change,branch,direct,mediated,swapped,outputDifferent,postDifferent,writeDifferent})
            cout<<','<<(bad?0:v);
        for(double q:{maxUpdate,delta,contrast})cout<<','<<(bad?0:q);
        audit.emit(cout,bad);
    }
};
using Block=array<array<Result,ND>,2>;
void examine(Block& block,Duo&models,Model&directG,Model&viaG,const Model&blank,
             const Grid&v,Paths&paths,int phase,int kind){
    const auto&t=paths.lib[0][0];
    int f=t.g[FORK];
    invariant(models[0],models[1],f);
    for(int start:{0,1}){
        Model &m=models[start],&other=models[1-start];
        invariant(m,blank,f);
        Model graft=m;
        graft.h[f]=other.h[f];
        int w=start^(phase!=1);
        for(int k=0;k<ND;k++){
            Result &res=block[start][k];
            double signDiff=0;
            for(int r=0;r<3;r++){
                int e=event(r,w);
                auto &p=v[k][e];
                auto &task=paths.lib[k][e];
                same(p,observed(m,task)); // includes exact equality of the pre-F traces
                for(int h:{0,1}){
                    const auto &a=p[h];
                    int b=answer(h,r,kind);
                    int yf=t.out[b],yg=t.out[2+b];
                    int first=symbol(m,t,a),otherFirst=symbol(other,t,a);
                    auto post=through(m,t,a),counter=through(other,t,a);
                    auto clamp=through(m,t,a,otherFirst),swap=through(graft,t,a);
                    assert(swap.x==counter.x&&swap.z==counter.z&&clamp.x==counter.x&&clamp.z==counter.z);
                    assert(symbol(graft,t,a)==otherFirst);
                    res.path+=a.ok&&post.ok;
                    res.branch+=a.ok&&first==yf;
                    bool ok=readOne(m,t,a,FORK,yf);
                    (r==0?res.n:r==1?res.keep:res.change)+=ok;
                    res.swapped+=readOne(m,t,p[1-h],FORK,t.out[answer(1-h,r,kind)]);
                    res.direct+=readOne(directG,t,a,CHANGE,yg);
                    res.mediated+=readOne(viaG,t,post,CHANGE,yg);
                    if(r){
                        res.outputDifferent+=first!=otherFirst;
                        res.postDifferent+=post.z!=counter.z;
                        if(k==0||k==4){
                            double du=writeDifference(blank,t,post,counter);
                            res.writeDifferent+=du>0;
                            res.maxUpdate=max(res.maxUpdate,du);
                        }
                        double margin=gap(m,t,FORK,t.out[0],t.out[1],a.z);
                        signDiff+=(r==1?1:-1)*(h?-1:1)*margin;
                    }
                }
            }
            res.contrast=signDiff;
            double magnitude=0;
            for(int j=0;j<DIM;j++){
                const auto& a=v[k][1];const auto& b=v[k][2];
                double diff=(double(a[0].z[j])-a[1].z[j])-(double(b[0].z[j])-b[1].z[j]);
                magnitude+=diff*diff;
            }
            res.delta=sqrt(magnitude);
        }
    }
}
