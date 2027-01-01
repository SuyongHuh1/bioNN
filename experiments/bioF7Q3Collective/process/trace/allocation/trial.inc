    vector<int> index(21);iota(index.begin(),index.end(),0);shuffle(index.begin(),index.end(),rng);
    vector<int> lead;for(int i=0;i<21;i++)lead.push_back(i/2);
    shuffle(lead.begin(),lead.end(),rng);
    for(char mode:modes)for(int arm=0;arm<3;arm++){
        gate=mode=='O'?'O':'K';NetRun b(t,mode,cut);
        int first=0,last=0,final=0,pairs=0,freq=0,mid=arm==2?0:(1<<index[20]);
        long long writes=0,deleted=0,reused=0;
        int visits[21]={};
        auto present=[&](int i,bool end){
            auto &p=tasks[i];b.trainPath(p);b.finish();
            writes+=b.writes;deleted+=b.deleted;
            for(int j=p.g*196;j<(p.g+1)*196;j++)if(b.startFree[2004+j]&&b.aux(j)!=0)reused++;
            bool ok=b.walk(p,0,120);
            if(!visits[i]++)first|=int(ok)<<i;
            if(end)last|=int(ok)<<i;
        };
        if(arm!=2)for(int j:lead)present(index[j==10?20:10*arm+j],false);
        for(int i=0;i<21;i++)present(i,true);
        for(int i=0;i<21;i++){
            if(visits[i]==3)freq|=1<<i;
            final|=int(b.walk(tasks[i],0,120))<<i;
            pairs+=b.walk(tasks[i],2,3)&&b.walk(tasks[i],5,3);
        }
        int stable=0,active=0;
        for(int i=0;i<1372;i++)if(i%49!=48){stable+=b.q[i]>=2;active+=b.aux(i)!=0;}
        cout<<seed<<','<<mode<<','<<arm<<','<<freq<<','<<mid<<','<<first<<','<<last<<','<<final<<','<<pairs<<','<<stable<<','<<active<<','<<reused<<','<<writes<<','<<deleted<<'\n';
    }
}
