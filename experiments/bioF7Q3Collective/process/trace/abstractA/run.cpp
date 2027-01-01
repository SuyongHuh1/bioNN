#include "core.hpp"
using P=array<int,4>;
template<class F>void probe(NetRun&b,int seed,int kind,F score){
 for(int loss:{0,25,50,75,90})for(int rnd=0;rnd<=(loss>0);rnd++){
    auto h=b;int total=0;
    for(int k=0;k<4;k++){
        vector<int> v;
        for(int i=0;i<N[k];i++){
            if(kind<6 && (k==0?i>=192:k==1?i>=192:k==2?(i>=28||i%7):i>=196))continue;
            if(b.size(k,i)>0)v.push_back(i);
        }
        mt19937 r(seed+111*k);shuffle(v.begin(),v.end(),r);
        if(!rnd)stable_sort(v.begin(),v.end(),[&](int i,int j){return b.size(k,i)<b.size(k,j);});
        int n=lround(v.size()*loss/100.);total+=v.size()-n;
        for(int i=0;i<n;i++)h.erase(k,v[i]);
    }
    cout<<seed<<','<<kind<<','<<loss<<','<<rnd<<','<<total;
    score(h);cout<<'\n';
 }
}
int dig(int x,int i){return x>>(2*i)&3;}
void num(NetRun b,int seed,int kind){
 int enc[256],dec[256];iota(enc,enc+256,0);
 mt19937 code(seed+571);P p{0,1,2,3};shuffle(p.begin(),p.end(),code);
 if(kind%3==1)for(int i=0;i<256;i++){enc[i]=0;for(int j=0;j<4;j++)enc[i]+=p[dig(i,j)]<<(2*j);}
 if(kind%3==2)shuffle(enc,enc+256,code);
 for(int i=0;i<256;i++)dec[enc[i]]=i;
 vector<int> train,test;set<int> omit;
 for(int i:{9,11,13,15})for(int j=0;j<4;j++){omit.insert(i<<j);if(j<3)test.push_back(i<<j);}
 if(kind<3){for(int i:{2,3,5,7})for(int j=0;j<3;j++)train.push_back(i<<j);}
 else for(int i=0;i<128;i++)if(!omit.count(i))train.push_back(i);
 set<int> seen(train.begin(),train.end());assert(seen.size()==(kind<3?12:112));
 for(int i:train)assert(!omit.count(i)&&!omit.count(i*2));
 mt19937 r(seed+332);
 b.begin();b.context=0;b.symbol=0;b.prepare(0);
 for(int e=0;e<3;e++){
    shuffle(train.begin(),train.end(),r);
    for(int i:train)for(int j=0;j<4;j++)b.present(dig(enc[i],j),0,dig(enc[2*i],j));
 }
 for(int i=0;i<5;i++)b.night();
 for(int e=1;e<=40;e++){
    shuffle(train.begin(),train.end(),r);
    for(int i:train){State z{};for(int j=0;j<4;j++)b.teach(dig(enc[i],j),0,dig(enc[2*i],j),z);}
    if(e%10==0)b.sleepLocal();
 }
 b.finish();
 probe(b,seed,kind,[&](NetRun&h){
    auto predict=[&](int i,bool reset=false){
        State z{};int y=0;for(int j=0;j<4;j++){
            if(reset)z={};
            y+=h.m.step(dig(enc[i],j),0,z)<<(2*j);
        }
        return dec[y];
    };
    int ev=0,nov=0,fin=0,all=0,nine=0,reset=0,correct=0,pass=0,part[8]{},count[8]{};
    for(int i:seen)ev+=predict(i)==2*i;
    for(int i:test){
        int y=predict(i);nov+=y==2*i;reset+=predict(i,true)==2*i;
        for(int j=0;j<4;j++){
            int k=2*dig(i,j)+(j>0&&dig(i,j-1)>=2);
            count[k]++;part[k]+=dig(y,j)==dig(2*i,j);correct+=dig(y,j)==dig(2*i,j);
        }
    }
    double rel=0;for(int k=0;k<8;k++)if(count[k]){pass++;rel+=double(part[k])/count[k];}
    for(int i:{9,11,13,15}){
        int x=i;bool ok=true;
        for(int j=1;j<=3;j++){x=predict(x);ok&=x==(i<<j);}
        fin+=x==8*i;all+=ok;if(i==9)nine=ok;
    }
    cout<<','<<ev<<','<<round(10000*rel/pass)<<','<<nov<<','<<fin<<','<<all<<','<<nine<<','<<reset<<','<<correct;
 });
}
void context(NetRun b,int seed,int kind){
 mt19937 r(seed+123);P target[7][3];int hidden[7][4];
 for(int g=0;g<7;g++){
    for(int x=0;x<4;x++)hidden[g][x]=r()%3;
    for(int c=0;c<3;c++){
        P p{0,1,2,3};shuffle(p.begin(),p.end(),r);
        target[g][c]=kind==6&&c?target[g][0]:p;
    }
 }
 vector<int> order{0,1,2,3,4,5,6};shuffle(order.begin(),order.end(),r);
 for(int g:order){
    vector<int> a;for(int i=0;i<12;i++)if(i/4!=hidden[g][i%4])a.push_back(i);
    b.begin();b.context=-1;b.symbol=g;b.prepare(g);
    for(int e=0;e<12;e++){shuffle(a.begin(),a.end(),r);for(int i:a)b.present(i,g,target[g][i/4][i%4]);}
    for(int j=0;j<5;j++)b.night();
    for(int e=1;e<=40;e++){
        shuffle(a.begin(),a.end(),r);
        for(int i:a){State z{};b.teach(i,g,target[g][i/4][i%4],z);}
        if(e%10==0)b.sleepLocal();
    }
    b.finish();
 }
 probe(b,seed,kind,[&](NetRun&h){
    int ev=0,rel=0,nov=0,fin=0,all=0,tab=0;
    for(int g=0;g<7;g++)for(int x=0;x<4;x++){
        int n=0,c=hidden[g][x];
        for(int d=0;d<3;d++)if(c!=d){State z{};n+=h.m.step(d*4+x,g,z)==target[g][d][x];}
        ev+=n;rel+=n==2;tab+=target[g][(c+1)%3][x]==target[g][c][x];
        int a=x,y=x;State z{};bool ok=true;
        for(int j=0;j<3;j++){
            a=h.m.step(4*c+a,g,z);y=target[g][c][y];ok&=a==y;if(!j)nov+=ok;
        }
        all+=ok;fin+=a==y;
    }
    cout<<','<<ev<<','<<rel<<','<<nov<<','<<fin<<','<<all<<','<<tab<<",0,0";
 });
}
int main(int argc,char**argv){
 gate='K';Limits cut{};int q;while(cin>>q>>cut[0]>>cut[1]>>cut[2]>>cut[3])if(q==50)break;
 assert(q==50&&argc==3);
 for(int i=atoi(argv[1]);i<=atoi(argv[2]);i++){
    Task t(i,0);t.base=Analog(i,settings(),3);NetRun b(t,'K',cut);
    for(int k=0;k<8;k++)(k<6?num:context)(b,i,k);
 }
}
