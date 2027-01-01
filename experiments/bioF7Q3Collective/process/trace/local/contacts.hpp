// Replaces only the learning methods in Analog. The original Net arrays,
// constructor, direct-contact priority and forward operation are retained.
// o is the next observed pulse at *this* output. No cross-output comparison.
    void updateW(int a,int g,int v,float o){
        if(arm=='C')return;
        float *w=W.data()+(g*4+v)*DIM;
        const float *pre=u.data()+a*DIM;
        const float s=inner_product(pre,pre+DIM,w,0.f);
        const float pulse=(o-(arm=='H'?0.f:s))*.125f;
        for(int d=0;d<DIM;d++)w[d]+=pulse*pre[d];
    }
    void see(int a,int g,int y){
        if(arm!='F')for(int d=0;d<DIM;d++){
            auto& x=u[a*DIM+d];
            x=clamp(x+(x-.25f)/32.f,0.f,.5f);
        }
        auto& q=m[a*G+g]; q.lived=true;
        for(int v=0;v<V;v++){
            const float o=float(v==y);
            q.c[v]=clamp(q.c[v]+(o?.4f:-.25f),0.f,1.f);
            updateW(a,g,v,o);
        }
    }
    void rest(){
        for(int a=0;a<A;a++)for(int g=0;g<G;g++){
            const auto& q=m[a*G+g];if(!q.lived)continue;
            for(int v=0;v<V;v++)updateW(a,g,v,float(q.c[v]>.2f));
        }
    }
// READOUT
        if(teacher>=0 && arm!='Z'){
            for(int v=0;v<4;v++){
                const float o=float(teacher==v);
                const float pulse=(o-(arm=='H'?0.f:x[v]))/32.f;
                h[g].b[v]+=pulse;
                for(int d=0;d<DIM;d++)h[g].R[v][d]+=pulse*f[d];
            }
        }
// RUN
 void teach(int a,int g,int y,State&z){m.step(a,g,z,y);}
 void prune(int,int){
    auto clear=[](float&w,int k){if(abs(w)<=cut[k])w=0;};
    for(auto& w:m.base.u)clear(w,0);
    for(auto& w:m.base.W)clear(w,1);
    for(auto& q:m.base.m)for(auto& c:q.c)clear(c,2);
    for(auto& h:m.h)for(int v=0;v<4;v++){
        for(auto& w:h.R[v])clear(w,3);
        clear(h.b[v],3);
    }
 }
