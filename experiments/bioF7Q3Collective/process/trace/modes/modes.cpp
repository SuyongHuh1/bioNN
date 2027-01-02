// Included after the Through helpers. No labels enter the cell transition.
Pair interrupted(Model &m,const Task &t,int d,int where){
    Pair p{};
    for(int i:{0,1}){
        p[i]={t.target,{},true};
        int split=int(t.moves[i].size())-1-d;
        for(int k=0;k<int(t.moves[i].size());k++){
            cutEdge=where==0?k<split:where==1?k>=split:k==split;
            if(k>=split)assert(t.moves[i][k]==MERGE);
            p[i].x=m.step(p[i].x,t.g[t.moves[i][k]],p[i].z);
            p[i].ok&=p[i].x==t.truth[i][k+1];
        }
        cutEdge=false;
    }
    return p;
}
double contrast(Model&m,const Task&t,const Pair&p,int op,int y,int w){
    return gap(m,t,op,y,w,p[0].z)-gap(m,t,op,y,w,p[1].z);
}
struct Result{
    bool common=true,old=true,f=true,g=true,revF=true,revG=true,swapF=true,eraseF=true,
         swapG=true,keep=true,one=true,cutOrder=true,cutCommon=true,pulse=true;
    int clearHits=0;
    double norm=0,df=1.e300,dg=1.e300;
    bool ok()const{return common&&old&&f&&g&&keep;}
    void emit(int seed,string name,int d,bool bad){
        cout<<"pair,"<<design<<','<<seed<<','<<name<<','<<d;
        for(bool v:{common,old,f,g,revF,revG,swapF,eraseF,swapG,keep,one,ok(),
                    ok()&&swapF&&eraseF&&swapG&&!clearHits})
            cout<<','<<(v&&!bad);
        cout<<','<<(bad?-1:clearHits);
        for(bool v:{cutOrder,cutCommon,pulse})cout<<','<<(bad||design!='A'?-1:int(v));
        for(double v:{norm,df,dg})cout<<','<<(bad?-1:v);
        audit.emit(cout,bad);
    }
};
void experiment(int seed,string name,string aa,string bb){
    array<Result,33> r;
    audit={};cutEdge=false;
    vector<Task> lib,mix,opposite;
    for(int d=0;d<=32;d++)lib.push_back(setup(seed,aa,bb,d));
    for(int k:{0,1,2,4}){mix.push_back(lib[k]);opposite.push_back(reversed(lib[k]));}
    try{
        audit.study=true;
        Run base=trainMixed(mix);
        audit.study=false;
        Run opp=trainMixed(opposite);
        const int g=mix[0].g[CHANGE];
        invariant(base.m,opp.m,mix[0].g[FORK]);
        array<Pair,33> p;
        for(int d=0;d<=32;d++){
            auto &t=lib[d];
            p[d]=observed(base.m,t);
            same(p[d],observed(opp.m,t));
            auto &a=p[d]; auto &v=r[d];
            v.common=a[0].ok&&a[1].ok;
            v.norm=distanceZ(a[0].z,a[1].z);
            for(int i:{0,1}){
                auto&m=i?opp.m:base.m;
                v.f&=Ftest(m,t,a,i);
                v.revF&=Ftest(m,t,a,1-i);
                v.swapF&=Ftest(m,t,a,1-i,'X');
                v.eraseF&=!Ftest(m,t,a,i,'Z');
                v.old&=test(m,t,a,CHANGE,t.out[2],t.out[2]);
                v.df=min(v.df,contrast(m,t,a,FORK,t.out[i],t.out[1-i]));
            }
        }
        Head empty{};
        array<int,640> delays;
        for(int j=0;j<640;j++)delays[j]=array<int,4>{0,1,2,4}[j%4];
        mt19937 schedule(seed+23123);
        shuffle(delays.begin(),delays.end(),schedule);
        for(int side:{0,1}){
            auto normal=base.m,ex=base.m,clear=base.m,one=base.m;
            mt19937 gen(seed+7901);
            for(int n=0;n<640;n++){
                auto&a=p[delays[n]];
                int first=gen()%2;
                for(int j:{0,1}){
                    bool fresh=j!=first;
                    int i=fresh?side:1-side,y=mix[0].out[2+fresh];
                    State z=a[i].z,w=a[1-i].z,q{};
                    audit.study=side==0;
                    normal.step(a[i].x,g,z,y);
                    audit.study=false;
                    ex.step(a[i].x,g,w,y);
                    clear.step(a[i].x,g,q,y);
                    if(fresh&&n<6){State s=a[i].z;one.step(a[i].x,g,s,y);}
                }
            }
            for(Model*m:{&normal,&ex,&clear,&one})invariant(*m,base.m,g);
            if(!side)empty=clear.h[g];
            else assert(empty.R==clear.h[g].R&&empty.b==clear.h[g].b);
            for(int d=0;d<=32;d++){
                auto&t=lib[d];
                auto&v=r[d];
                int y=t.out[3-side],w=t.out[2+side];
                auto a=observed(normal,t);same(a,p[d]);
                v.g&=test(normal,t,a,CHANGE,y,w);
                v.revG&=test(normal,t,a,CHANGE,w,y);
                v.swapG&=test(ex,t,a,CHANGE,w,y);
                v.clearHits+=test(clear,t,a,CHANGE,y,w);
                v.one&=test(one,t,a,CHANGE,y,w)&&Ftest(one,t,a,0);
                v.keep&=Ftest(normal,t,a,0);
                v.dg=min(v.dg,contrast(normal,t,a,CHANGE,y,w));
                if(design=='A'){
                    for(int k:{0,1,2}){
                        auto b=interrupted(normal,t,d,k);
                        bool good=Ftest(base.m,t,b,0)&&Ftest(opp.m,t,b,1)&&test(normal,t,b,CHANGE,y,w);
                        (k==0?v.cutOrder:k==1?v.cutCommon:v.pulse)&=good;
                    }
                    same(a,observed(normal,t));
                }
            }
        }
        for(int d=0;d<=32;d++){
            assert(r[d].clearHits<=1);
            r[d].emit(seed,name,d,false);
        }
    }catch(NonFinite&){
        cutEdge=false;
        for(int d=0;d<=32;d++)r[d].emit(seed,name,d,true);
    }
}
int main(int argc,char**argv){
    assert(argc==4);gate='K';setMode(-2);
    int q=0;
    while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
    assert(q==50);cout<<setprecision(13);
    design=argv[3][0];arm=design=='U'?'F':'L';
    for(int seed=atoi(argv[1]);seed<atoi(argv[2]);seed++){
        experiment(seed,"AB","AB","BA");
        experiment(seed,"tailA","AABA","ABAA");
        experiment(seed,"tailB","AABB","ABAB");
        vector<string> all={"AA","BA","AB","BB"};
        for(string omit:all){
            Words w;int j=0;
            for(auto s:all)if(s!=omit)w[j++]=s;
            for(int pos=0;pos<3;pos++)for(int pol:{0,1}){
                audit={};audit.study=true;
                try{triple(seed,"no"+omit,w,pos,pol);}
                catch(NonFinite&){
                    cout<<"tri,"<<design<<','<<seed<<",no"<<omit<<','<<w[pos]<<','<<pos<<','<<pol<<",0,0,0,0,0,0,0,-1";
                    audit.emit(cout,true);
                }
            }
        }
    }
}
