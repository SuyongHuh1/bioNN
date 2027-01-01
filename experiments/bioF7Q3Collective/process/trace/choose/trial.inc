 for(auto&p:tasks){b.trainPath(p);b.finish();}
 Model earlier=b.m;
 for(auto&p:tasks){b.trainPath(p);b.finish();}
 auto &m=b.m;
 for(int i=0;i<21;i++){
    auto&p=tasks[i];int c=4*p.c,g=p.g;
    for(int j:{2,shape==2?4:5}){
        int x=p.at(j);
        State z{},r=infer(m,c,g,x)[8].z;
        int old=earlier.step(c+x,g,z);z={};
        double ur=0,uu=0,rr=0;
        for(int t=0;t<48;t++){
            double u=m.base.u[48*(c+x)+t];
            ur+=u*r[t];uu+=u*u;rr+=r[t]*r[t];
        }
        float sim=ur/sqrt(max(1e-15,uu*rr));
        int vote=0;
        auto initial=r;
        float gap[2][3]{};int win[2][3]{};
        for(int branch=0;branch<2;branch++){
            int a=x;State q=branch?initial:State{};
            for(int l=0;l<3;l++){
                a=m.step(c+a,g,q);win[branch][l]=a;
                gap[branch][l]=margin(m.logitsSeen,a);
            }
        }
        static const int sign[3][4]={{1,1,-1,-1},{1,-1,1,-1},{1,-1,-1,1}};
        int base=m.base.ask(c+x,g);
        for(int block=0;block<6;block++){
            Scores v=m.h[g].b;v[base]+=1;
            for(int l=0;l<4;l++){
                v[l]/=6;
                for(int t=8*block;t<8*block+8;t++)
                    v[l]+=m.base.u[48*(c+x)+t]*sign[p.c][t%4]*m.h[g].R[l][t];
            }
            int t=max_element(v.begin(),v.end())-v.begin();
            vote+=t==win[0][0]&&count(v.begin(),v.end(),v[t])==1;
        }
        int len[5]={};
        // Evaluate exact prefix success. When a path remains correct, its state
        // equals the true prefix. Never use these labels for gate features.
        for(int l=1;l<=120;l++){
            int a=c+p.at(j+l-1),y=p.at(j+l);
            State empty{};
            bool u=m.step(a,g,empty)==y,t=m.step(a,g,z)==y,v=m.step(a,g,r)==y;
            bool ok[]={u,t,v,u||t,u||v};
            for(int b=0;b<5;b++)if(ok[b]&&len[b]==l-1)len[b]++;
            if(len[3]<l&&len[4]<l)break;
        }
        cout<<seed<<','<<role<<','<<shape<<','<<i<<','<<j;
        for(auto l:len)cout<<','<<l;
        cout<<','<<gap[0][0]<<','<<vote<<','<<sim<<','<<(old==win[0][0])<<','<<gap[1][0]-gap[0][0]
            <<','<<*min_element(gap[1],gap[1]+3)-*min_element(gap[0],gap[0]+3)<<'\n';
    }
 }
}
int main(
