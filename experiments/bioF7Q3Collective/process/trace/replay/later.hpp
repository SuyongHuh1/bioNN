void scorePath(int seed,int arm,NetRun&b,const Paths&t,int gen,int used){
 int e=0,r=0,f=0;
 for(auto&p:t){
    State z{};
    for(int j=0;j<6;j++)e+=b.m.step(p.a(j),p.g,z)==p.at(j+1);
    r+=b.walk(p,2,3)&&b.walk(p,5,3);
    z={};int x=p.at(0);for(int j=0;j<3;j++)x=b.m.step(4*p.c+x,p.g,z);
    f+=x==p.at(3);
 }
 cout<<seed<<','<<arm<<','<<e<<','<<r<<','<<f<<','<<mask(b,t)<<','<<gen<<','<<used<<'\n';
}
Path synth(NetRun&b,int c,int g,int k,const int*prefix){
 Path q{c,g,{}};State z{};int x=0;
 for(int j=0;j<6;j++){
    if(j<k)x=prefix[j];
    q.p[j]=x;
    x=b.m.step(4*c+x,g,z);
 }
 return q;
}
void readout(NetRun& h,const Path&p){
 h.begin();h.context=p.c;h.symbol=p.g;h.prepare(p.g);
 for(int i=1;i<=40;i++){
    State z{};for(int j=0;j<12;j++)h.teach(p.a(j),p.g,p.at(j+1),z);
    if(i%10==0)h.sleepLocal();
 }
 h.finish();
}
Path decode(int c,int g,int a,int d,bool rev){
 int v[2],i=0;for(int x=0;x<4;x++)if(x!=a&&x!=d)v[i++]=x;
 return Path{c,g,{a,d,v[rev],a,d,v[!rev]}};
}
void reduce(int seed,NetRun b,const Paths&t){
 lap(b,t);scorePath(seed,-1,b,t,0,0);
 for(int mode:{0,1})for(int k=6;k>=0;k--){
    auto h=b;int ok=0;
    for(auto&p:t){
        Path q=synth(h,p.c,p.g,k,p.p.data());
        assert(decode(p.c,p.g,p.at(0),p.at(1),p.at(2)>p.at(5)).p==p.p);
        ok+=q.p==p.p;if(mode)readout(h,q);else {h.trainPath(q);h.finish();}
    }
    scorePath(seed,k+mode*10,h,t,ok,21);
 }
}
void mix(int seed,NetRun a){
 World w(seed);mt19937 rng(seed+1004);vector<int> order{0,1,2,3,4,5,6};shuffle(order.begin(),order.end(),rng);
 array<int,84> rank;iota(rank.begin(),rank.end(),0);shuffle(rank.begin(),rank.end(),rng);
 auto pass=[&](NetRun&b,int k){
    int n=0;
    for(int s=0;s<7;s++){
        b.begin();int g=order[s];b.symbol=g;b.prepare(g);
        Map y{};
        for(int i=g;i<84;i+=7){
            State z{};y[i]=rank[i]<k?w.T[i]:b.m.step(i/7,g,z);
        }
        for(int i:w.events)if(i%7==g){b.present(i/7,g,y[i]);if(++n%77==0)b.night();}
        if(s==6)for(int j=0;j<20;j++)b.night();
        for(int e=0;e<4;e++){
            State z{};for(int i:w.events)if(i%7==g)b.teach(i/7,g,y[i],z);
            b.sleepLocal();
        }
        b.finish();
    }
    assert(n==616);
 };
 pass(a,84);
 for(int k:{-1,84,63,42,21,0}){
    auto b=a;if(k>=0)pass(b,k);
    int ev=0,rel=0,rareE=0,fin=0,exact=0,rare=0,rhit=0;
    for(int i=0;i<28;i++){
        int votes=0;
        for(int j=i;j<84;j+=28){
            State z{};int x=b.m.step(j/7,j%7,z);
            ev+=x==w.T[j];rareE+=x==w.T[j]&&w.T[j]!=w.typ[j];votes+=x==w.typ[j];
        }
        rel+=votes>=2;
    }
    for(int c=0;c<3;c++)for(int a=0;a<4;a++)for(int q=0;q<216;q++){
        State z{};int x=a,y=a;bool ok=true,r=false;
        for(int j=0,h=q;j<3;j++,h/=6){
            int i=idx(c,y,h%6);r|=w.T[i]!=w.typ[i];y=w.T[i];
            x=b.m.step(c*4+x,h%6,z);ok&=x==y;
        }
        exact+=ok;fin+=x==y;rare+=r;rhit+=r&&x==y;
    }
    cout<<seed<<','<<k<<','<<ev<<','<<rel<<','<<fin<<','<<exact<<','<<rareE<<','<<rhit<<','<<rare<<'\n';
 }
}
bool traceBit(NetRun&b,const Path&p){
 State z{};for(int j=0;j<3;j++)b.m.step(p.a(j),p.g,z);
 float s=0;for(int j=0;j<48;j++)s+=j%2?z[j]:-z[j];return s>0;
}
optional<Path> choose(NetRun&h,int id,int arm,int bit){
 int c=id/7,g=id%7;
 if(arm==0)return synth(h,c,g,0,nullptr);
 int best=-1,n=0;optional<Path> out;
 for(int a=0;a<4;a++)for(int d=0;d<4;d++)if(a!=d)for(int v=0;v<2;v++){
    auto q=decode(c,g,a,d,v);
    if((arm==8||arm==9)&&v!=bit)continue;
    if(arm!=8&&arm!=9&&bit>=0&&traceBit(h,q)!=bit)continue;
    State z{};int hits=0;
    for(int j=0;j<(arm==1?6:12);j++)hits+=h.m.step(q.a(j),g,z)==q.at(j+1);
    if(arm==1&&hits!=6)continue;
    if(hits>best){best=hits;out=q;n=1;}else if(hits==best)n++;
 }
 if((arm==1||arm==3)&&n!=1)return {};
 return out;
}
void internal(bool extra,int seed,NetRun b,const Paths&t){
 int phase[21],bits[21],index[21];
 for(int i=0;i<21;i++){
    auto&p=t[i];b.trainPath(p);b.finish();
    int id=7*p.c+p.g;index[id]=i;phase[id]=p.at(2)>p.at(5);bits[id]=traceBit(b,p);
 }
 scorePath(seed,-1,b,t,0,0);
 for(int arm:extra?vector<int>{2,8,9,10}:vector<int>{0,1,2,3,4,5,6}){
    auto h=b;int used=0,ok=0;
    for(int j=0;j<21;j++){
        int id=(arm==5||arm==6)?7*t[j].c+t[j].g:j;
        auto q=arm==4?optional<Path>(t[index[id]]):choose(h,id,arm,arm==8?phase[id]:arm==9?phase[(id+1)%21]:(arm==6||arm==10)?bits[id]:-1);
        if(!q)continue;
        used++;ok+=q->p==t[index[id]].p;readout(h,*q);
    }
    scorePath(seed,arm,h,t,ok,used);
 }
}
void later(char m,int seed,NetRun b,Paths t){
 if(m=='2')reduce(seed,b,t);else if(m=='M')mix(seed,b);else internal(m=='4',seed,b,t);
}
