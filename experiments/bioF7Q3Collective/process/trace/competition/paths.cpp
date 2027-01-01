#include "model.hpp"
int main(int argc,char**argv){
 cout<<"seed,kind,mode,mask,loss,pair,clear,normal,tail,late,wrong,switchOK,permanent,two,longRun,weakTail,weakLate\n";
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++)for(int kind:{0,1,2}){
    vector<int> p{0,1,2,3};mt19937 r(seed);shuffle(p.begin(),p.end(),r);
    if(kind==1)p={p[0],p[1],p[0],p[2]};
    if(kind==2)p={p[0],p[3],p[1],p[0],p[3],p[2]};
    int n=p.size();
    auto target=[&](int i){return p[i%n];};
    Analog base(seed,settings(),3);
    for(int i=0;i<16*n;i++)base.see(target(i),6,target(i+1));
    for(int i=0;i<5;i++)base.rest();
    for(char t:string(argv[3])){
        Model m(base,t,seed,atof(argv[4]),atof(argv[5]));
        for(int i=0;i<40;i++){
            State z{};
            for(int j=0;j<12;j++)m.train(target(j),6,z,target(j+1),!j);
        }
        for(int mask:{0,1,2})for(int loss:{0,10,25,50,75,90,100}){
            if(argc>6&&loss)continue; if(!loss&&mask)continue;
            Model d=m;d.prune(seed,loss,mask);
            auto both=[&](bool clear){
                for(int start:{n/2-1,n-1}){
                    State z{};int a=p[start];
                    for(int i=0;i<n/2;i++){
                        if(clear&&i==n/2-1)z.fill(0);
                        a=d.step(a,6,z);
                        if(a!=target(start+i+1))return false;
                    }
                }return true;
            };
            State z{};int a=p[0];bool normal=true;
            State before[12];
            for(int i=0;i<12;i++){
                before[i]=z;
                a=d.step(a,6,z);normal&=a==target(i+1);
            }
            int run=normal,wt=0,wl=0;
            for(int j=12;run&&j<120;j++){
                a=d.step(a,6,z);
                run=a==target(j+1);
            }
            int tail=0,late=0,wrong=0,sw=0,perm=0,two=0;
            if(normal)for(int at=kind==2?3:4;at<(kind==2?9:8);at++){
                for(int off=1;off<=3;off++){
                    int b=(target(at)+off)%4;
                    int shift=kind?0:(find(p.begin(),p.end(),b)-p.begin()+12-at)%4;
                    State x=before[at];bool ok=true,change=true,miss=false;
                    for(int j=at;j<12;j++){
                        b=d.step(b,6,x);
                        if(j==at)miss=b!=target(j+1);
                        if(j>=9){ok&=b==target(j+1);change&=b==target(j+1+shift);}
                    }
                    if(!kind){
                        State u=before[at];bool pass=true;
                        int c=target(at+shift);
                        for(int j=at;j<12;j++){
                            if(j==at+1)c=target(j+shift);
                            c=d.step(c,6,u);
                            if(j>=9)pass&=c==target(j+1+shift);
                        }
                        two+=pass;
                    }
                    State degraded=before[at];
                    int q=d.step((target(at)+off)%4,6,degraded,-1,.25f);
                    bool failed=q!=target(at+1), sustained=true;
                    for(int j=at+1;j<12;j++){
                        q=d.step(q,6,degraded);
                        if(j>=9)sustained&=q==target(j+1);
                    }
                    wt+=sustained;wl+=sustained&&failed;
                    tail+=ok;wrong+=miss;late+=miss&&ok;sw+=!kind&&change;
                }
                auto broken=d;int b=target(at);State x=before[at];
                fill_n(broken.base.u.begin()+48*b,48,0.f);
                fill_n(broken.base.m[7*b+6].c,4,0.f);
                bool ok=true;
                for(int j=at;j<12;j++){
                    b=broken.step(b,6,x);
                    if(j>=9)ok&=b==target(j+1);
                }
                perm+=ok;
            }
            cout<<seed<<','<<kind<<','<<t<<','<<mask<<','<<loss<<','<<both(false)<<','<<both(true)<<','<<normal<<','<<tail<<','<<late<<','<<wrong<<','<<sw<<','<<perm<<','<<two<<','<<run<<','<<wt<<','<<wl<<'\n';
        }
    }
 }
}
