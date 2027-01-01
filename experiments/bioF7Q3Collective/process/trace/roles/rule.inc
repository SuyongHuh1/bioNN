char policy;
bool locked[48];
int nU[48],nZ[48],nBoth[48],vote[48],steps,flips;
long long bits(){
 long long x=0;for(int d=0;d<48;d++)x|=1LL*route[d]<<d;return x;
}
void start(int seed,int count,char p){
 policy=p;setMode(-2);
 if(p!='A'){
    mt19937 r(seed+827);
    if(count==24)shuffle(route,route+48,r);
    else fill_n(route,48,count==48);
 }
 mt19937 lock(seed+7489);
 for(int i=0;i<48;i++)locked[i]=i<24;
 shuffle(locked,locked+48,lock);
 steps=flips=0;
 for(int d=0;d<48;d++)nU[d]=nZ[d]=nBoth[d]=vote[d]=0;
}
void updateRoles(const Head&h){
 for(int d=0;d<48;d++){
    bool next=route[d];
    if(policy=='C'){
        int cov=steps*nBoth[d]-nU[d]*nZ[d];
        if(cov)next=cov>0;
    }else if(policy>='D'&&abs(vote[d])>=4){
        bool allowed=policy!='F'||!locked[d];
        if(policy=='E')for(int j=0;j<4;j++)if(abs(h.R[j][d])>=.1f)allowed=false;
        if(allowed)next=vote[d]<0;
    }
    flips+=next!=route[d];route[d]=next;
    nU[d]=nZ[d]=nBoth[d]=vote[d]=0;
 }
 steps=0;
}
void snapshot(){cout<<','<<bits()<<','<<flips;}
