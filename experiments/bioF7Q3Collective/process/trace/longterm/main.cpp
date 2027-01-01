#define FOLLOW
#include "../forget/forget.cpp"
using Bits=bitset<3376>;
const int offset[]={0,576,1920,2004};
struct Path{
 int c,g;array<int,6> p;
 int at(int i)const{return p[i%6];}
 int a(int i)const{return 4*c+at(i);}
 bool in(int k,int i)const{
    if(k==0)return i/192==c;
    if(k==1)return i/192==g;
    if(k==2)return i/28==c&&i%7==g;
    return i/196==g;
 }
};
struct NetRun:Circuit{
 char mode; Limits cuts;
 int context=-1,symbol=-1; Bits locked,once,twice;
 void adjust(int j,float prev,float &x){
    if((mode=='1'||mode=='3')&&locked[j])x=prev+.25f*(x-prev);
 }
 void finish(){
    if(mode=='1'||mode=='2')locked|=once;
    if(mode=='3')locked|=twice;
    once.reset();twice.reset();
 }
 void replay(){
    if(mode!='4')return;
    int stage=seen.count()/4;
    for(int c=0;c<3;c++)for(int g=0;g<7;g++){
        if(!seen[c*28+g]||(c==context&&g==symbol))continue;
        State z{};int a=(stage+c*7+g)%4;
        for(int j=0;j<6;j++){
            auto copy=z;int y=m.step(4*c+a,g,copy);
            teach(4*c+a,g,y,z);a=y;
        }
    }
 }
 Bits trained,freeSlot,startFree,seen;
 long long writes=0,deleted=0;
 NetRun(Task&t,char rule,Limits cut):Circuit(t),mode(rule),cuts(cut){}
 void begin(){startFree=freeSlot;writes=deleted=0;}
 void mark(int k,int i){
    int j=offset[k]+i;
    trained[j]=1;freeSlot[j]=0;writes++;
 }
 void present(int a,int g,int y){
    auto &b=m.base;float *u=b.u.data()+a*48,*w=b.W.data()+g*192;
    int ix=a*7+g;float U[48],W[192],C[4];
    copy_n(u,48,U);copy_n(w,192,W);copy_n(b.m[ix].c,4,C);
    b.see(a,g,y);
    if(mode=='1'||mode=='3'){
        for(int i=0;i<48;i++)adjust(48*a+i,U[i],u[i]);
        for(int i=0;i<192;i++)adjust(576+192*g+i,W[i],w[i]);
    }
    for(int i=0;i<48;i++)if(U[i]!=u[i])mark(0,48*a+i);
    for(int i=0;i<192;i++)if(W[i]!=w[i])mark(1,192*g+i);
    if(!equal(C,C+4,b.m[ix].c))mark(2,ix);
    seen[ix]=1;
 }
 void night(){
    auto &b=m.base;auto u=b.u,w=b.W;auto c=b.m;b.rest();
    if(mode=='1'||mode=='3'){
        for(int i=0;i<N[0];i++)adjust(i,u[i],b.u[i]);
        for(int i=0;i<N[1];i++)adjust(576+i,w[i],b.W[i]);
    }
    for(int i=0;i<N[0];i++)if(u[i]!=b.u[i])mark(0,i);
    for(int i=0;i<N[1];i++)if(w[i]!=b.W[i])mark(1,i);
    for(int i=0;i<84;i++)if(!equal(c[i].c,c[i].c+4,b.m[i].c))mark(2,i);
 }
 void teach(int a,int g,int y,State &z){
    State past=z;auto h=m.h[g];int v=m.step(a,g,z,y);
    for(int j=0;j<4;j++){
        if(mode=='1'||mode=='3'){
            for(int d=0;d<48;d++)adjust(2004+(4*g+j)*49+d,h.R[j][d],m.h[g].R[j][d]);
            adjust(2004+(4*g+j)*49+48,h.b[j],m.h[g].b[j]);
        }
        for(int d=0;d<48;d++)if(h.R[j][d]!=m.h[g].R[j][d])mark(3,(4*g+j)*49+d);
        if(h.b[j]!=m.h[g].b[j])mark(3,(4*g+j)*49+48);
    }
    int i=a*7+g;
    if(m.base.m[i].best()==v)hit(2,i);
    hit(3,(4*g+v)*49+48);
    for(int d=0;d<48;d++){
        float u=m.base.u[a*48+d];
        if(u>.2f){hit(0,a*48+d);hit(1,(4*g+v)*48+d);}
        if(u+past[d]>.2f)hit(3,(4*g+v)*49+d);
    }
 }
 void sleepLocal(){
    bool a[12]={},g[7]={};
    for(int i=0;i<84;i++)if(seen[i])a[i/7]=g[i%7]=true;
    if(mode!='H')for(int k=0;k<4;k++)for(int i=0;i<N[k];i++){
        if(k==2&&(i%7!=symbol||(context>=0&&i/28!=context)))continue;
        if(mode=='D'&&!(k==0?a[i/48]:k==1?g[i/192]:k==2?bool(seen[i]):g[i/196]))continue;
        float v=size(k,i);
        int id=offset[k]+i;
        bool shield=(mode=='2'||mode=='3')&&locked[id];
        if(k!=2&&count[k][i]&&v>0){twice[id]=twice[id]||once[id];once[id]=true;}
        if(v>0&&v<=cuts[k]*((count[k][i]||shield)?.5f:1.f)){
            locked[id]=once[id]=twice[id]=false;
            int j=offset[k]+i;
            if(trained[j])freeSlot[j]=1;
            trained[j]=0;erase(k,i);deleted++;
        }
    }
    memset(count,0,sizeof(count));
 }
 void trainPath(const Path &p){
    begin();context=p.c;symbol=p.g;
    for(int j=0;j<96;j++)present(p.a(j),p.g,p.at(j+1));
    for(int i=0;i<5;i++)night();
    for(int i=1;i<=40;i++){
        State z{};for(int j=0;j<12;j++)teach(p.a(j),p.g,p.at(j+1),z);
        if(i%10==0)sleepLocal();
    }
 }
 bool walk(const Path &p,int start,int length){
    State z{};int b=p.at(start);
    for(int j=start;j<start+length;j++){
        b=m.step(4*p.c+b,p.g,z);
        if(b!=p.at(j+1))return false;
    }
    return true;
 }
};
void paths(int seed,Task&t,Limits cut,string modes){
    mt19937 rng(seed+4311);vector<int> codes(21);iota(codes.begin(),codes.end(),0);shuffle(codes.begin(),codes.end(),rng);
    array<int,4> a{0,1,2,3};vector<array<int,4>> perm;
    do{perm.push_back(a);}while(next_permutation(a.begin(),a.end()));
    shuffle(perm.begin(),perm.end(),rng);
    vector<Path> tasks;
    for(int i=0;i<21;i++){
        auto x=perm[i];tasks.push_back({codes[i]/7,codes[i]%7,{x[0],x[3],x[1],x[0],x[3],x[2]}});
    }
    for(char mode:modes){
        NetRun b(t,mode,cut);int acquired=0;
        for(int i=0;i<21;i++){
            auto &p=tasks[i];b.trainPath(p);b.finish();b.replay();
            int mask=0,pairs=0;
            for(int j=0;j<=i;j++){
                mask|=int(b.walk(tasks[j],0,120))<<j;
                pairs+=b.walk(tasks[j],2,3)&&b.walk(tasks[j],5,3);
            }
            bool hit=mask>>i;acquired|=hit<<i;
            cout<<seed<<','<<mode<<','<<i+1<<','<<codes[i]<<','<<hit<<','<<__builtin_popcount(mask)<<','<<pairs<<','<<mask<<','<<acquired;
            cout<<','<<b.writes<<','<<b.deleted<<','<<b.locked.count();cout<<'\n';
        }
    }
}
void mixture(int seed,Task&t,Limits cut,string modes){
    World w(seed);mt19937 rng(seed+1004);vector<int> order{0,1,2,3,4,5,6};shuffle(order.begin(),order.end(),rng);
    for(char mode:modes){
        NetRun b(t,mode,cut);int n=0;
        for(int s=0;s<7;s++){
            b.begin();int g=order[s];b.symbol=g;
            for(int i:w.events)if(i%7==g){b.present(i/7,g,w.T[i]);if(++n%77==0)b.night();}
            if(s==6)for(int j=0;j<20;j++)b.night();
            for(int e=0;e<4;e++){
                State z{};for(int i:w.events)if(i%7==g)b.teach(i/7,g,w.T[i],z);
                b.sleepLocal();
            }
            b.finish();int ev=0,rel=0,now=0,fin=0,rare=0,rhit=0,exact=0;
            for(int j=0;j<=s;j++)for(int a=0;a<4;a++){
                int votes=0;
                for(int c=0;c<3;c++){
                    int i=idx(c,a,order[j]);State z{};int pred=b.m.step(i/7,i%7,z);
                    ev+=pred==w.T[i];now+=j==s&&pred==w.T[i];votes+=pred==w.typ[i];
                }
                rel+=votes>=2;
            }
            if(s==6)for(int c=0;c<3;c++)for(int a=0;a<4;a++)for(int q=0;q<216;q++){
                State z{};int x=a,y=a;bool ok=true,r=false;
                for(int j=0,h=q;j<3;j++,h/=6){
                    int i=idx(c,y,h%6);r|=w.T[i]!=w.typ[i];y=w.T[i];
                    x=b.m.step(c*4+x,h%6,z);ok&=x==y;
                }
                exact+=ok;fin+=x==y;rare+=r;rhit+=r&&x==y;
            }
            cout<<seed<<','<<mode<<','<<s+1<<','<<g<<','<<ev<<','<<rel<<','<<now<<','<<fin<<','<<exact<<','<<rare<<','<<rhit<<','<<b.writes<<','<<b.deleted<<'\n';
        }
        assert(n==616);
    }
}
int main(int argc,char**argv){
 int q=0;Limits cut{};while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==5);
 bool mix=string(argv[3])=="mix";
 cout<<(mix?"seed,mode,step,g,event,relation,new,final,exact,rare,rhit,writes,deleted":"seed,mode,step,cue,hit,total,pairs,mask,acquired,writes,deleted,locked")<<'\n';
 for(int seed=atoi(argv[1]);seed<=atoi(argv[2]);seed++){
    Task t(seed,0);t.base=Analog(seed,settings(),3);
    (mix?mixture:paths)(seed,t,cut,argv[4]);
 }
}
