// Post hoc algebraic audit only. Same L trajectories and seeds as the first test.
#define EXTRA
#include "select.cpp"
using namespace bench;
int main(){
    setup();arm='L';
    cout<<"seed,d,mode,side,transferMargin,coeff,warmResidual,bound,m1,m6,certified,errFirst,errSix\n";
    for(int seed=72101;seed<=72356;seed++)for(int d:{0,1}){
        Task t(seed,d);Run init=initial(t);
        int g=t.g[CHANGE],old=t.out[2],y=t.out[0],newy=t.out[3];
        for(string name:{"B","E2","E4"})for(int i:{0,1}){
            auto r=init;auto&m=r.m;
            auto p=prefix(m,t,name);int j=1-i;
            assert(both(m,t,p,old));
            double u=inn(m,t,p,i,i),v=inn(m,t,p,i,j);
            double q=(1-pow(1-u/32,6))*v/u;
            train(r,t,p,i,y,6);
            double first=gap(m,t,CHANGE,y,old,p[j].z);
            for(int n=0;n<32;n++)for(int s:{i,j})train(r,t,p,s,y,1);
            double ei=1+gap(m,t,CHANGE,newy,y,p[i].z);
            double ej=1+gap(m,t,CHANGE,newy,y,p[j].z);
            double bound=abs(ej)+abs(q*ei);
            train(r,t,p,i,newy,1);
            double one=gap(m,t,CHANGE,newy,y,p[j].z);
            train(r,t,p,i,newy,5);
            double six=gap(m,t,CHANGE,newy,y,p[j].z);
            double err=abs(six-(2*q-1+ej-q*ei));
            bool cert=2*q-1>bound+1e-5;
            assert(err<1e-5 && abs(first-(2*q-1))<1e-5);
            assert(!cert || (first>0&&six>0));
            cout<<seed<<','<<d<<','<<name<<','<<i<<','<<first<<','<<q<<','<<ej-q*ei<<','<<bound
                <<','<<one<<','<<six<<','<<cert<<','<<abs(first-(2*q-1))<<','<<err<<'\n';
        }
    }
}
