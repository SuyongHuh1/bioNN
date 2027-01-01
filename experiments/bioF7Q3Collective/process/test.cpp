#define main previous_main
#include "../cells/analog/analog.cpp"
#undef main
using Map=array<int,84>;
int idx(int c,int a,int g){return (4*c+a)*7+g;}
Map read(Analog &m){
    Map out{};
    for(int i=0;i<84;i++)out[i]=m.ask(i/7,i%7);
    return out;
}
struct World{
    Map T,typ; vector<int> events;
    World(int seed){
        mt19937 r(seed*71);
        array<int,4> p{0,1,2,3},f=p;
        shuffle(p.begin(),p.end(),r);shuffle(f.begin(),f.end(),r);
        for(int x=0;x<4;x++)for(int g=0;g<7;g++){
            int out[]={p[(x+1)%4],p[(4-x)%4],p[x],p[(x+2)%4],p[(x+3)%4],p[(5-x)%4],f[(x+1)%4]};
            int rare=(g==4||g==5)?int(r()%3):-1;
            for(int c=0;c<3;c++){
                int i=idx(c,g==6?f[x]:p[x],g);
                typ[i]=out[g];T[i]=(c==rare?(out[g]+1+r()%3)%4:out[g]);
                events.insert(events.end(),c==rare?1:8,i);
            }
        }
        shuffle(events.begin(),events.end(),r);
    }
};
// Stateless lookup is memoized only for exhaustive scoring. Each step
// sees its own previous answer; truth is a separate scoring trajectory.
void score(const World&w,const Map&out,const Map&ref,int mode){
    int event=0,exception=0,rel=0,pairOK=0,dist=0,routes=0,auto6=0;
    int finalOK=0,path=0,agree=0,rareOK=0,rareN=0;
    for(int i=0;i<84;i++){
        event+=out[i]==w.T[i];
        exception+=(w.T[i]!=w.typ[i] && out[i]==w.T[i]);
    }
    for(int i=0;i<28;i++)rel+=((out[i]==w.typ[i])+(out[i+28]==w.typ[i])+(out[i+56]==w.typ[i]))>=2;
    for(int c=0;c<3;c++)for(int start=0;start<4;start++){
        auto wire=[&](int last){return mode==1?start:mode==2?(last+1)%4:last;};
        auto pass=[&](string s){
            int a=start,t=start;bool exact=true;
            for(int j=0;j<int(s.size());j++){
                int g=s[j]-'0';
                a=out[idx(c,j?wire(a):a,g)];
                t=w.T[idx(c,t,g)];exact&=a==t;
            }
            return array<int,3>{a,t,int(exact)};
        };
        auto ab=pass("012"),ba=pass("102"),aib=pass("0212"),aa=pass("002"),cc=pass("32");
        assert(ab[1]!=ba[1]&&ab[1]==aib[1]&&aa[1]==cc[1]);
        pairOK+=ab[0]==ab[1]&&ba[0]==ba[1];
        dist+=ab[0]==ab[1]&&aib[0]==aib[1];
        routes+=aa[0]==aa[1]&&cc[0]==cc[1];
        auto6+=pass("666666")[2];
        for(int q=0;q<216;q++){
            int a=start,t=start,z=start;bool exact=true,rare=false;
            for(int j=0,n=q;j<3;j++,n/=6){
                int g=n%6,i=idx(c,t,g);rare|=w.T[i]!=w.typ[i];
                a=out[idx(c,j?wire(a):a,g)];z=ref[idx(c,z,g)];t=w.T[i];exact&=a==t;
            }
            finalOK+=a==t;path+=exact;agree+=a==z;
            rareN+=rare;rareOK+=rare&&a==t;
        }
    }
    for(int x:{event,exception,rel,pairOK,dist,routes,auto6,finalOK,path,agree,rareOK,rareN})cout<<','<<x;
    cout<<'\n';
}
int main(){
        Knob k{}; k.D=48;k.lr=.1;k.ud=.1;k.wd=.3;k.co=.03;k.all=.01;k.act=1;k.shock=20;k.sure_=.5;k.gate=.2;k.beta=1;k.own=2;k.grain=.4;k.down=.25;k.theta=.2;k.free=1.2;k.age=1;k.fade=.1;

    cout<<"seed,method,loss,live,event,exc,rel,order,noise,route,loop,final,path,agree,rareOK,rareN\n";
    for(int seed=15501;seed<=16000;seed++){
        World w(seed);Analog m(seed,k,3);auto empty=read(m);
        int n=0;for(int i:w.events){
            m.see(i/7,i%7,w.T[i]);if(++n%77==0)m.rest();
        }
        assert(n==616);for(int j=0;j<20;j++)m.rest();
        auto ref=read(m);assert(ref==read(m));
        for(int mode:{0,1,2,3}){
            cout<<seed<<','<<array<string,4>{"full","static","shuffle","naive"}[mode]<<",0,-1";
            score(w,mode==3?empty:ref,ref,mode);
        }
        // Check actual serial reads, with the same wiring, against the cache.
        for(int c=0;c<3;c++)for(int a=0;a<4;a++)for(int g:{0,6}){
            int s=a;for(int j=0;j<6;j++){int y=m.ask(c*4+s,g);assert(y==ref[idx(c,s,g)]);s=y;}
        }
        for(int weak:{0,1}){
            mt19937 rng(seed*103);
            auto rank=[&](int size,auto val){
                vector<int> v(size);iota(v.begin(),v.end(),0);shuffle(v.begin(),v.end(),rng);
                if(weak)stable_sort(v.begin(),v.end(),[&](int a,int b){return val(a)<val(b);});
                return v;
            };
            auto C=rank(84,[&](int i){auto &q=m.m[i];return *max_element(q.c,q.c+4);});
            auto U=rank(m.u.size(),[&](int i){return abs(m.u[i]);});
            auto W=rank(m.W.size(),[&](int i){return abs(m.W[i]);});
            for(string cat:{"C","UW","all"})for(int loss:{0,10,25,50,75,90,100}){
                Analog d=m;
                if(cat!="UW")for(int i=0;i<int(C.size())*loss/100;i++)fill_n(d.m[C[i]].c,4,0.f);
                if(cat!="C"){
                    for(int i=0;i<int(U.size())*loss/100;i++)d.u[U[i]]=0;
                    for(int i=0;i<int(W.size())*loss/100;i++)d.W[W[i]]=0;
                }
                int live=0;for(auto&q:d.m){int b=q.best();live+=b>=0&&q.c[b]>k.theta;}
                cout<<seed<<','<<cat<<(weak?"weak":"rand")<<','<<loss<<','<<live;
                score(w,read(d),ref,0);
            }
        }
    }
 return 0;
}
