// No answer or path information enters the voltage update.
using DV=array<double,DIM>;
DV evolve(const DV &x){
    DV y{};
    for(int j=0;j<DIM;j++){
        y[j]=.5*x[j];
        if(design=='H')y[j]+=(j%2?-.25:.25)*x[j];
        if(design=='R')y[j]+=(j%2?-.75:.75)*x[j^1];
        if(design=='C')y[j]=double(rho)*x[j];
    }
    return y;
}
DV predicted(const Model&m,const Task&t,int d,bool tail){
    DV x{};
    for(int j=0;j<DIM;j++)
        x[j]=(design=='L')?double(m.base.u[t.sym[2]*DIM+j]-m.base.u[t.sym[1]*DIM+j]):(design=='C'?drive:1.)*(double(m.base.u[t.sym[2]*DIM+j])-m.base.u[t.sym[1]*DIM+j]);
    DV y=evolve(evolve(x));
    for(int j=0;j<DIM;j++)x[j]-=y[j];
    for(int k=0;k<d+1+2*tail;k++)x=evolve(x);
    return x;
}
// Distance from the original scalar-middle point to the LINE through the two others.
double height(const array<Arrived,3>&p){
    double aa=0,bb=0,ab=0;
    for(int j=0;j<DIM;j++){
        double a=double(p[1].z[j])-p[0].z[j],b=double(p[2].z[j])-p[0].z[j];
        aa+=a*a;bb+=b*b;ab+=a*b;
    }
    return sqrt(max(0.,aa-(bb?ab*ab/bb:0.)));
}
// Remove the extra reciprocal edges only for the final 1+d identical M calls.
Pair cutTrial(Model&m,const Task&t,int d){
    Pair p{};
    for(int i=0;i<2;i++){
        p[i]={t.target,{},true};
        for(int k=0;k<int(t.moves[i].size());k++){
            breakEdge=(k>=int(t.moves[i].size())-d-1);
            int op=t.moves[i][k];
            if(breakEdge){assert(op==MERGE);p[i].ok&=(p[i].x==t.target);}
            p[i].x=m.step(p[i].x,t.g[op],p[i].z);
            p[i].ok&=p[i].x==t.truth[i][k+1];
        }
        breakEdge=false;
    }
    return p;
}
struct TimeTest{
    array<bool,33> f,g,common;
    bool cutF=true,cutG=true,cutOK=true,back=true;
    TimeTest(){f.fill(true);g.fill(true);common.fill(true);}
    void eval(Model&base,Model&opp,Model&post,const Task&t,int d,int side,int y0,int y1){
        if(d==0){
            for(int j=0;j<=32;j++){
                Task u=setup(t.seed,"AB","BA",j);
                auto p=observed(post,u);
                common[j]&=p[0].ok&&p[1].ok;
                f[j]&=Ftest(base,u,p,0)&&Ftest(opp,u,p,1);
                g[j]&=test(post,u,p,CHANGE,y0,y1);
            }
        }
        if(d==8&&design=='R'){
            auto p=cutTrial(post,t,d);
            cutOK&=p[0].ok&&p[1].ok;
            cutF&=Ftest(base,t,p,0)&&Ftest(opp,t,p,1);
            cutG&=test(post,t,p,CHANGE,y0,y1);
            auto q=observed(post,t);
            same(q,observed(base,t));
            back&=Ftest(base,t,q,0)&&Ftest(opp,t,q,1)&&test(post,t,q,CHANGE,y0,y1);
        }
        (void)side;
    }
    void emit(int seed,int d,bool tail){
        if(d==0&&!tail)for(int j=0;j<=32;j++)
            cout<<"time,"<<design<<','<<seed<<','<<j<<','<<common[j]<<','<<f[j]<<','<<g[j]<<','<<(f[j]&&g[j]&&common[j])<<'\n';
    }
};
void auditColumns(ostream& os){
    os<<','<<audit.peak<<','<<audit.worst<<','<<audit.bad;
    if(audit.bad)throw runtime_error("non-finite trial: report and correct scoring before analysis");
}
