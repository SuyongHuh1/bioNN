// Structural negative controls, run independently from the scored trials.
char arm='L';
#include "contacts_model.hpp"
void monitor(const Vec&){}
int main(){
    setMode(-2);gate='K';
    for(int seed=70001;seed<70005;seed++){
        Analog a(seed,settings(),3),b=a;
        // Perturb all feedback candidates and replace the complete observation stream.
        for(auto& w:b.W)w=-3*w;
        for(int n=0;n<138;n++){
            a.see(n%4,n%7,n%4); b.see(n%4,n%7,(n+1)%4);
            assert(a.u==b.u);
        }
        for(int n=0;n<5;n++){a.rest();b.rest();assert(a.u==b.u);}
        assert(a.W!=b.W);
        // Change the other three terminals only. W and c at v=0 must agree.
        b=a;
        for(int n=0;n<4;n++)for(int g=0;g<7;g++){
            a.see(n,g,1);b.see(n,g,2);
        }
        a.rest();b.rest();
        for(int g=0;g<7;g++){
            for(int n=0;n<4;n++)assert(a.m[7*n+g].c[0]==b.m[7*n+g].c[0]);
            for(int d=0;d<DIM;d++)assert(a.W[4*g*DIM+d]==b.W[4*g*DIM+d]);
        }
        // Same base response and feature, but another R output wins by a huge margin.
        Run r(a,seed),s=r;
        s.m.h[1].b[3]=100.f;
        for(int t=0;t<80;t++){
            State z{},q{};z[1]=q[1]=.25f;
            r.teach(t%4,1,t%3,z);s.teach(t%4,1,t%3,q);
            assert(r.m.h[1].R[0]==s.m.h[1].R[0]&&r.m.h[1].b[0]==s.m.h[1].b[0]);
        }
        // Change a different feature, keeping x_0 and the local pre-signal unchanged.
        Run v(a,seed),w=v;State z{},q{};q[1]=2.f;
        v.teach(0,1,0,z);w.teach(0,1,0,q);
        for(int k=0;k<4;k++)assert(v.m.h[1].R[k][0]==w.m.h[1].R[k][0]&&v.m.h[1].b[k]==w.m.h[1].b[k]);
    }
    cout<<"4 development seeds: U isolation, W/c terminal isolation, rival score and feature-norm controls OK\n";
}
